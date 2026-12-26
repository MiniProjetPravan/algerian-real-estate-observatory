"""Profile the supplied CSV files without changing their contents."""

import argparse
import csv
import hashlib
import json
import logging
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATASETS = ("algeria_house_prices.csv", "algeria_realEstate_dataset.csv")
MISSING = {"", "nan", "null", "none", "n/a", "na"}


def number(value):
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (ValueError, TypeError):
        return None


def is_missing(value):
    return value is None or value.strip().lower() in MISSING


def summarize_column(values):
    present = [value for value in values if not is_missing(value)]
    converted = [number(value) for value in present]
    numeric = bool(present) and all(value is not None for value in converted)
    result = {
        "inferred_type": (
            "empty" if not present else
            "integer" if numeric and all(value.is_integer() for value in converted) else
            "decimal" if numeric else "text"
        ),
        "missing": len(values) - len(present),
        "distinct_nonmissing": len(set(present)),
    }
    if numeric:
        result.update(min=min(converted), max=max(converted))
    if len(set(present)) <= 15:
        result["value_counts"] = dict(Counter(present))
    return result


def profile(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        fields = next(reader)
        fields = [field or "__unnamed_index" for field in fields]
        source_rows = list(reader)
    rows = [row for row in source_rows if len(row) == len(fields)]
    records = [dict(zip(fields, row)) for row in rows]
    columns = {field: summarize_column([row[field] for row in records]) for field in fields}
    data_columns = [i for i, field in enumerate(fields) if field != "__unnamed_index"]
    business_rows = [tuple(row[i] for i in data_columns) for row in rows]
    duplicate_groups = Counter(business_rows)

    invalid = {}
    for field in ("price", "price_dzd", "area", "surface_m2"):
        if field in fields:
            invalid[f"{field}_nonpositive"] = sum(
                value is not None and value <= 0 for value in (number(row[field]) for row in records)
            )
            invalid[f"{field}_unparseable_nonmissing"] = sum(
                not is_missing(row[field]) and number(row[field]) is None for row in records
            )
    for field in ("rooms", "bathrooms", "building_age_years", "floor", "distance_to_center_km"):
        if field in fields:
            invalid[f"{field}_negative"] = sum(
                value is not None and value < 0 for value in (number(row[field]) for row in records)
            )
    for field in fields:
        if field.startswith("has_"):
            invalid[f"{field}_outside_0_1"] = sum(
                not is_missing(row[field]) and number(row[field]) not in (0, 1) for row in records
            )
    if "wilaya_code" in fields:
        invalid["wilaya_code_outside_1_58"] = sum(
            not is_missing(row["wilaya_code"]) and number(row["wilaya_code"]) not in range(1, 59)
            for row in records
        )

    # These cutoffs are screening thresholds for unit mistakes and extreme values,
    # not grounds for deleting valid high-value or extensive properties.
    for field, thresholds in {"price": (10**9, 10**10, 10**12), "area": (10_000, 100_000)}.items():
        if field in fields:
            for threshold in thresholds:
                invalid[f"{field}_above_{threshold}"] = sum(
                    value is not None and value > threshold for value in (number(row[field]) for row in records)
                )

    geography = {}
    for field in ("wilaya_code", "location", "location_tier"):
        if field in fields:
            values = Counter(row[field] for row in records if not is_missing(row[field]))
            geography[field] = {"distinct": len(values), "counts": dict(values.most_common())}

    return {
        "file": path.name,
        "size_bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "rows": len(source_rows),
        "columns_count": len(fields),
        "malformed_rows": len(source_rows) - len(rows),
        "columns": columns,
        "exact_duplicate_rows_after_first": len(rows) - len(set(map(tuple, rows))),
        "duplicate_rows_after_first_excluding_index": len(rows) - len(duplicate_groups),
        "duplicate_groups_excluding_index": sum(count > 1 for count in duplicate_groups.values()),
        "rows_with_any_missing": sum(any(is_missing(value) for value in row) for row in rows),
        "potential_invalid_records_by_rule": invalid,
        "geographic_coverage": geography,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "reports" / "dataset_profile.json")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    result = [profile(path) for path in (args.paths or [ROOT / name for name in DATASETS])]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for item in result:
        logging.info("%s: %d rows, %d columns", item["file"], item["rows"], item["columns_count"])
    logging.info("Profile saved to %s", args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
