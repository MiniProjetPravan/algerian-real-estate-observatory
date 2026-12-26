"""Compare the database against the source snapshot and execute analytical SQL."""

import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import median

import pymysql

from acquisition.common import ROOT, configure_logging
from .connection import connection
from .load_data import snapshot, reference_directory, PROPERTY_FIELDS


def queries():
    result = {}
    name = None
    for line in (ROOT / "database" / "queries.sql").read_text(encoding="utf-8").splitlines():
        if line.startswith("-- name: "):
            name = line.removeprefix("-- name: ").strip()
            result[name] = []
        elif name:
            result[name].append(line)
    return {name: "\n".join(lines).strip() for name, lines in result.items()}


def require(value, message):
    if not value:
        raise ValueError(message)


def validate(tables):
    expected = {name: len(rows) for name, (_, rows) in tables.items()}
    records = [dict(zip(PROPERTY_FIELDS, row)) for row in tables["properties"][1]]
    metrics = {"counts": {}, "queries": {}, "nulls": {}, "checks": {}}
    with connection() as client, client.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute("SELECT VERSION() AS version")
        metrics["mysql_version"] = cursor.fetchone()["version"]
        for table, (columns, rows) in tables.items():
            # Compare each persisted cell, including NULLs, exact decimals at schema precision and UTC dates.
            cols = ", ".join(f"`{name}`" for name in columns)
            cursor.execute(f"SELECT {cols} FROM `{table}`")
            actual = {row[columns[0]]: row for row in cursor.fetchall()}
            metrics["counts"][table] = len(actual)
            require(len(actual) == expected[table], f"Count mismatch in {table}")
            for values in rows:
                key = values[0]
                require(key in actual, f"Missing key in {table}: {key}")
                for col, value in zip(columns, values):
                    stored = actual[key][col]
                    if isinstance(stored, Decimal) and isinstance(value, Decimal):
                        require(abs(stored - value) <= Decimal("0.0000005"), f"Decimal mismatch: {table}.{col}")
                    else:
                        require(stored == value, f"Value mismatch: {table}.{col}")
            if table == "properties":
                metrics["nulls"] = {col: sum(row[col] is None for row in actual.values()) for col in columns}
        cursor.execute("SELECT COUNT(*) AS n FROM properties p LEFT JOIN data_sources s ON p.source_code=s.source_code LEFT JOIN property_types t ON p.type_code=t.type_code LEFT JOIN wilayas w ON p.wilaya_id=w.wilaya_id LEFT JOIN communes c ON p.commune_id=c.commune_id AND p.wilaya_id=c.wilaya_id WHERE s.source_code IS NULL OR (p.type_code IS NOT NULL AND t.type_code IS NULL) OR (p.wilaya_id IS NOT NULL AND w.wilaya_id IS NULL) OR (p.commune_id IS NOT NULL AND c.commune_id IS NULL)")
        metrics["checks"]["orphan_properties"] = cursor.fetchone()["n"]
        require(metrics["checks"]["orphan_properties"] == 0, "Orphan foreign keys")
        cursor.execute("SELECT COUNT(*) AS n FROM (SELECT source_code, listing_id FROM properties WHERE listing_id IS NOT NULL GROUP BY source_code, listing_id HAVING COUNT(*) > 1) duplicates")
        metrics["checks"]["duplicate_listing_groups"] = cursor.fetchone()["n"]
        require(metrics["checks"]["duplicate_listing_groups"] == 0, "Duplicate source listing IDs")
        sample = next((r for r in records if r["transaction_type"] == "sale" and r["price_basis"] == "total_sale" and r["price_dzd"] is not None and r["wilaya_id"] and r["type_code"]), None)
        require(sample is not None, "No suitable real sale for filter test")
        params = {key: sample[key] for key in ["wilaya_id", "type_code", "transaction_type", "price_basis"]}
        params.update(min_price=sample["price_dzd"] * Decimal("0.9"), max_price=sample["price_dzd"] * Decimal("1.1"))
        metrics["filter_parameters"] = params
        for name, sql in queries().items():
            cursor.execute(sql, params if name == "filter_properties" else None)
            metrics["queries"][name] = cursor.fetchall()
    result = metrics["queries"]
    require(result["total_properties"][0]["total"] == len(records), "Total query mismatch")
    for name, key in [("by_wilaya", "wilaya_id"), ("by_commune", "commune_id"), ("by_type", "type_code")]:
        observed = Counter()
        for row in result[name]:
            observed[row[key]] += row["observations"]
        require(observed == Counter(row[key] for row in records), f"Distribution mismatch: {name}")
    grouped = defaultdict(list)
    rates = defaultdict(list)
    for row in records:
        if row["price_dzd"] is not None and row["price_basis"] and row["transaction_type"] in ("sale", "rental"):
            grouped[(row["transaction_type"], row["price_basis"])].append(row["price_dzd"])
        for col, label in [("price_per_m2_dzd", "sale_DZD_per_m2"), ("monthly_rent_per_m2_dzd", "rent_DZD_per_m2_month")]:
            if row[col] is not None:
                rates[label].append(row[col])
    for name, groups, keys in [("price_summary", grouped, ["transaction_type", "price_basis"]), ("price_per_m2_summary", rates, ["basis"])]:
        require(len(result[name]) == len(groups), f"Missing aggregate groups: {name}")
        for row in result[name]:
            group = tuple(row[key] for key in keys) if len(keys) > 1 else row[keys[0]]
            values = groups[group]
            require(row["observations"] == len(values), f"Aggregate count mismatch: {name}")
            require(abs(row["average_dzd"] - sum(values) / len(values)) < Decimal("0.00001"), f"Average mismatch: {name}")
            require(abs(row["median_dzd"] - median(values)) < Decimal("0.00001"), f"Median mismatch: {name}")
    eligible = sum(map(len, grouped.values()))
    require(sum(r["observations"] for r in result["by_characteristics"]) == eligible, "Characteristics coverage mismatch")
    require(sum(r["observations"] for r in result["by_surface"]) == sum(1 for r in records if r["price_dzd"] is not None and r["price_basis"] and r["transaction_type"] in ("sale", "rental") and r["surface_m2"] is not None), "Surface coverage mismatch")
    filter_ids = {row["record_id"] for row in result["filter_properties"]}
    expected_ids = {row["record_id"] for row in records if all(row[key] == params[key] for key in ["wilaya_id", "type_code", "transaction_type", "price_basis"]) and row["price_dzd"] is not None and params["min_price"] <= row["price_dzd"] <= params["max_price"]}
    require(filter_ids == expected_ids and sample["record_id"] in filter_ids, "Filter query mismatch")
    return metrics


def test_constraints():
    results = {}
    with connection() as client, client.cursor() as cursor:
        cursor.execute("SELECT record_id FROM properties LIMIT 1")
        key = cursor.fetchone()[0]
        columns = ", ".join(f"`{column}`" for column in PROPERTY_FIELDS)
        trials = [
            ("unique_key", f"INSERT INTO properties ({columns}) SELECT {columns} FROM properties WHERE record_id=%s", 1062),
            ("foreign_key", "UPDATE properties SET source_code='missing_test_source' WHERE record_id=%s", 1452),
            ("positive_price_check", "UPDATE properties SET price_dzd=-1 WHERE record_id=%s", 3819),
        ]
        for label, sql, error_code in trials:
            try:
                cursor.execute(sql, (key,))
            except pymysql.MySQLError as exc:
                require(exc.args[0] == error_code, f"Unexpected constraint result: {label}")
                results[label] = "rejected as expected"
            else:
                raise ValueError(f"Constraint failed to reject invalid operation: {label}")
            finally:
                client.rollback()
    # Use a benign update plus a failing statement in the same transaction.
    with connection() as client, client.cursor() as cursor:
        cursor.execute("SELECT label FROM data_sources WHERE source_code='lkeria'")
        original = cursor.fetchone()[0]
    try:
        with connection() as client, client.cursor() as cursor:
            cursor.execute("UPDATE data_sources SET label='temporary validation marker' WHERE source_code='lkeria'")
            cursor.execute("UPDATE properties SET price_dzd=-1 WHERE record_id=%s", (key,))
    except pymysql.MySQLError as exc:
        require(exc.args[0] == 3819, "Unexpected rollback-test error")
    else:
        raise ValueError("Rollback test failed to trigger a constraint")
    with connection() as client, client.cursor() as cursor:
        cursor.execute("SELECT label FROM data_sources WHERE source_code='lkeria'")
        require(cursor.fetchone()[0] == original, "Rollback failed to restore previous value")
    results["transaction_rollback"] = "previous value restored"
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--properties", type=Path, default=ROOT / "data" / "processed" / "properties_cleaned.csv")
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    configure_logging("database_validate")
    metrics = validate(snapshot(args.properties, reference_directory(args.reference)))
    print("Validation passed:", metrics["counts"])


if __name__ == "__main__":
    main()
