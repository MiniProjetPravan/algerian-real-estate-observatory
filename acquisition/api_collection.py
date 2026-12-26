"""Download the documented Algeria administrative dataset and export geographic tables."""

import argparse
import logging
import re
from collections import Counter
from pathlib import Path

import requests

from .common import ROOT, configure_logging, run_id, session, timestamp, write_csv, write_json

URL = "https://api.openadmindata.org/api/v1/countries/dz.json"
DOCS = "https://openadmindata.org/api/dz/"
LEVELS = ("wilaya", "daira", "commune")
FIELDS = ("id", "name_local", "name_en", "slug", "lat", "lon", "parent_id", "parent_name_local", "parent_name_en", "postal_code", "wilaya_id", "wilaya_code_candidate", "collection_date", "source_url")


def validate(payload):
    if payload.get("meta", {}).get("country") != "dz":
        raise ValueError("API response is not for Algeria")
    data = payload["data"]
    for level in LEVELS:
        rows = data[level]
        if not isinstance(rows, list) or not rows or any(not row.get("id") for row in rows):
            raise ValueError(f"Missing or malformed records: {level}")
        expected = payload["meta"].get("stats", {}).get(level)
        if expected is not None and len(rows) != expected:
            raise ValueError(f"Count mismatch for {level}: {len(rows)} versus {expected}")
    return data


def export_tables(payload, folder, collected_at):
    data = validate(payload)
    wilaya_ids = {row["id"] for row in data["wilaya"]}
    daira_to_wilaya = {row["id"]: row.get("parent_id") for row in data["daira"]}
    summary = {}
    for level in LEVELS:
        rows = []
        for original in data[level]:
            row = {key: original.get(key) for key in FIELDS}
            if level == "wilaya":
                wilaya_id = row["id"]
            elif level == "daira":
                wilaya_id = row["parent_id"]
            else:
                wilaya_id = daira_to_wilaya.get(row["parent_id"])
            row["wilaya_id"] = wilaya_id if wilaya_id in wilaya_ids else None
            # The observed provider ID embeds a number; confirm with an official crosswalk in Phase 2.
            match = re.fullmatch(r"DZ(\d{3})", row["wilaya_id"] or "")
            row["wilaya_code_candidate"] = int(match.group(1)) if match else None
            row.update(collection_date=collected_at, source_url=URL)
            rows.append(row)
        write_csv(folder / f"{level}.csv", rows, FIELDS)
        ids = Counter(row["id"] for row in rows)
        summary[level] = {
            "records": len(rows), "duplicate_ids_after_first": len(rows) - len(ids),
            "missing_by_field": {field: sum(row[field] in (None, "") for row in rows) for field in FIELDS},
            "invalid_coordinate_pairs": sum(
                (row["lat"] is not None and not -90 <= row["lat"] <= 90) or
                (row["lon"] is not None and not -180 <= row["lon"] <= 180) for row in rows
            ),
            "unresolved_wilaya_ids": sum(not row["wilaya_id"] for row in rows),
        }
    return summary


def collect(output_dir):
    folder = output_dir / f"open_admin_data_{run_id()}"
    manifest = {"source": URL, "documentation": DOCS, "collection_date": timestamp(), "status": "failed"}
    try:
        with session("AlgeriaRealEstateUniversityProject/1.0 (academic research)") as client:
            logging.info("GET %s", URL)
            response = client.get(URL, timeout=45, allow_redirects=False)
            response.raise_for_status()
            if response.status_code != 200:
                raise ValueError(f"Unexpected HTTP status {response.status_code}")
        payload = response.json()
        folder.mkdir(parents=True, exist_ok=True)
        # Keep the exact response bytes alongside the derived exports.
        (folder / "algeria_response.json").write_bytes(response.content)
        manifest["http_status"] = response.status_code
        manifest["metadata"] = payload.get("meta")
        manifest["levels"] = export_tables(payload, folder, manifest["collection_date"])
        manifest["status"] = "complete"
        logging.info("Exported %s", {key: value["records"] for key, value in manifest["levels"].items()})
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        logging.error("API collection failed: %s", exc)
        manifest["error"] = str(exc)
    write_json(folder / "manifest.json", manifest)
    logging.info("API output: %s", folder)
    return manifest["status"] == "complete"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data" / "external")
    args = parser.parse_args(argv)
    configure_logging("api_collection")
    return 0 if collect(args.output_dir) else 1


if __name__ == "__main__":
    raise SystemExit(main())
