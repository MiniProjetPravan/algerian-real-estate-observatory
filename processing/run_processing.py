"""Run the complete Phase 2 pipeline using local Phase 1 snapshots."""

import argparse
import hashlib
import json
import logging
from pathlib import Path

import pandas as pd

from acquisition.common import ROOT, configure_logging
from .cleaning import clean, deduplicate, flag_outliers
from .integration import enrich, engineer
from .transformation import transform
from .validation import report, validate
from .expansion import merge_supplied_sales, context_snapshot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, help="API snapshot directory; default is latest complete snapshot")
    args = parser.parse_args()
    configure_logging("processing")
    raw = ROOT / "data" / "raw"
    inputs = [(raw / "open_data" / name, source) for name, source in [("algeria_house_prices.csv", "house_prices"), ("algeria_realEstate_dataset.csv", "real_estate")]]
    inputs += [(path, "lkeria") for path in sorted(raw.glob("lkeria_*/listings.csv"))]
    if len(inputs) == 2:
        raise FileNotFoundError("No Lkeria acquisition snapshots")
    extra = raw/"open_data"/"annonces_final.csv"
    if extra.is_file():
        inputs.append((extra,"annonces"))
    complete = [path.parent for path in sorted((ROOT / "data" / "external").glob("open_admin_data_*/manifest.json"))
                if json.loads(path.read_text(encoding="utf-8")).get("status") == "complete"]
    reference = args.reference or (complete[-1] if complete else None)
    if reference is None:
        raise FileNotFoundError("No complete geographic API snapshot")
    ref_paths = [reference / f"{name}.csv" for name in ["wilaya", "commune", "daira"]]
    hashes = {path: hashlib.sha256(path.read_bytes()).hexdigest() for path in [*(p for p, _ in inputs), *ref_paths]}
    natives, aligned = [], []
    for path, source in inputs:
        name = path.relative_to(ROOT).as_posix()
        frame = pd.read_csv(path, encoding="utf-8-sig", dtype="string")
        natives.append((name, frame))
        aligned.append(transform(frame, source, name))
    before = pd.concat(aligned, ignore_index=True)
    wilayas, communes, dairas = [pd.read_csv(path, encoding="utf-8-sig") for path in ref_paths]
    if dairas.id.duplicated().any() or not communes.parent_id.isin(dairas.id).all() or not dairas.wilaya_id.isin(wilayas.id).all():
        raise ValueError("Invalid administrative hierarchy")
    deduped, duplicate_rows = deduplicate(before)
    cleaned, rejected = clean(deduped)
    links = pd.DataFrame(columns=["link_id","record_id","source_code","source_file","source_row","listing_id","relation"])
    additional = cleaned.source.str.startswith("annonces_")
    cleaned, overlaps, links = merge_supplied_sales(cleaned.loc[~additional], cleaned.loc[additional])
    final = engineer(enrich(flag_outliers(cleaned), wilayas, communes))
    removed = pd.concat([duplicate_rows, rejected, overlaps], ignore_index=True)
    validate(before, final, removed, wilayas, communes, links)
    assert all(hashlib.sha256(path.read_bytes()).hexdigest() == digest for path, digest in hashes.items()), "Raw input changed"
    out = ROOT / "data" / "processed"
    out.mkdir(exist_ok=True)
    links.to_csv(out/"property_source_links.csv",index=False,encoding="utf-8-sig")
    context_snapshot(ROOT/"data/external/supplied_context",wilayas,communes,out)
    final.to_csv(out / "properties_cleaned.csv", index=False, encoding="utf-8-sig")
    removed.to_csv(out / "removed_records.csv", index=False, encoding="utf-8-sig")
    for transaction in ["sale", "rental", "unknown"]:
        final.loc[final.transaction_type.eq(transaction)].to_csv(out / f"properties_{transaction}.csv", index=False, encoding="utf-8-sig")
    final.loc[~final.geo_match_status.isin(["commune_with_wilaya", "unique_commune_name"])].to_csv(out / "geographic_review.csv", index=False, encoding="utf-8-sig")
    report(before, final, removed, natives, reference.name, ROOT / "reports" / "processing_report.md")
    logging.info("Processed %s observations into %s records; %s excluded; validation passed", len(before), len(final), len(removed))


if __name__ == "__main__":
    main()
