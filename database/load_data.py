"""Transactional and repeatable loading of the Phase 2 snapshot into MySQL."""

import argparse
import csv
import json
import logging
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from acquisition.common import ROOT, configure_logging
from .connection import connection

SOURCES = [
    ("house_prices", "Supplied house prices CSV (provenance unverified)", None),
    ("real_estate", "Supplied real estate CSV (provenance unverified)", None),
    ("lkeria", "Lkeria public asking-price listings", "https://www.lkeria.com/"),
    ("annonces_kaggle", "CSV annonces_final - Kaggle label, provenance unverified", None),
    ("annonces_lkeria", "CSV annonces_final - Lkeria label", "https://www.lkeria.com/"),
    ("annonces_darrna", "CSV annonces_final - Darrna label", "https://www.darrna.com/"),
    ("open_admin_data", "Open Admin Data administrative reference", "https://openadmindata.org/api/dz/"),
]

PROPERTY_FIELDS = {
    "record_id": "record_id", "source_code": "source", "source_file": "source_file",
    "source_row": "source_row", "listing_id": "listing_id", "source_url": "source_url",
    "raw_price": "raw_price", "raw_currency": "raw_currency", "raw_price_unit": "raw_price_unit",
    "price_text": "price_text", "price_dzd": "price_dzd", "price_basis": "price_basis", "raw_area": "raw_area",
    "raw_area_unit": "raw_area_unit", "surface_m2": "surface_m2", "wilaya_code_raw": "wilaya_code_raw",
    "wilaya_raw": "wilaya_raw", "commune_raw": "commune_raw", "property_type_raw": "property_type_raw",
    "type_code": "property_type", "transaction_type": "transaction_type", "condition_raw": "condition_raw",
    "property_condition": "condition", "price_type": "price_type", "proximity_to_public_facilities": "proximity_to_public_facilities",
    "publication_date": "publication_date", "last_updated_date": "last_updated_date", "collection_date": "collection_date",
    "rooms": "rooms", "bathrooms": "bathrooms", "floor": "floor", "building_age_years": "building_age_years",
    "condition_score": "condition_score", "location_tier": "location_tier", "has_elevator": "has_elevator",
    "has_parking": "has_parking", "has_garden_or_terrace": "has_garden_or_terrace", "has_legal_deed": "has_legal_deed",
    "distance_to_center_km": "distance_to_center_km", "price_placeholder": "price_placeholder",
    "inconsistent_land_rooms": "inconsistent_land_rooms", "invalid_characteristics": "invalid_characteristics",
    "price_outlier": "price_outlier", "area_outlier": "area_outlier", "extreme_price_screen": "extreme_price_screen",
    "wilaya_id": "wilaya_id", "commune_id": "commune_id", "geo_match_status": "geo_match_status",
    "price_per_m2_dzd": "price_per_m2_dzd", "monthly_rent_per_m2_dzd": "monthly_rent_per_m2_dzd",
    "cross_source_duplicate_candidate": "cross_source_duplicate_candidate",
}
INTEGERS = {"source_row", "wilaya_code_raw", "rooms", "bathrooms", "floor", "building_age_years", "condition_score", "location_tier", "has_elevator", "has_parking", "has_garden_or_terrace", "has_legal_deed", "code_candidate", "population_2008", "schools", "stops", "year"}
DECIMALS = {"raw_price", "price_dzd", "raw_area", "surface_m2", "distance_to_center_km", "price_per_m2_dzd", "monthly_rent_per_m2_dzd", "latitude", "longitude", "distance_centre_km", "value"}
FLAGS = {"price_placeholder", "inconsistent_land_rooms", "invalid_characteristics", "price_outlier", "area_outlier", "extreme_price_screen", "cross_source_duplicate_candidate"}
DATES = {"publication_date", "last_updated_date", "collection_date"}


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def reference_directory(path=None):
    if path is not None:
        return path
    candidates = [manifest.parent for manifest in sorted((ROOT / "data" / "external").glob("open_admin_data_*/manifest.json"))
                  if json.loads(manifest.read_text(encoding="utf-8")).get("status") == "complete"]
    if not candidates:
        raise FileNotFoundError("No complete geographic API snapshot")
    return candidates[-1]


def convert(column, value):
    if value is None or value == "":
        return None
    if column in INTEGERS:
        number = Decimal(value)
        if number != number.to_integral_value():
            raise ValueError(f"Nonintegral value in {column}")
        return int(number)
    if column in DECIMALS:
        number = Decimal(value)
        if not number.is_finite():
            raise ValueError(f"Nonfinite decimal in {column}")
        return number
    if column in FLAGS:
        if value.lower() not in {"true", "false", "1", "0"}:
            raise ValueError(f"Invalid boolean in {column}")
        return value.lower() in {"true", "1"}
    if column in DATES:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.astimezone(timezone.utc).replace(tzinfo=None) if parsed.tzinfo else parsed
    return value


def batch_upsert(cursor, table, columns, rows, batch_size):
    if not rows:
        return
    names = ", ".join(f"`{column}`" for column in columns)
    placeholders = ", ".join(["%s"] * len(columns))
    # Keep the primary key stable and update current snapshot values on exact reimports.
    updates = ", ".join(f"`{column}`=VALUES(`{column}`)" for column in columns[1:]) or f"`{columns[0]}`=`{columns[0]}`"
    sql = f"INSERT INTO `{table}` ({names}) VALUES ({placeholders}) ON DUPLICATE KEY UPDATE {updates}"
    for offset in range(0, len(rows), batch_size):
        cursor.executemany(sql, rows[offset:offset + batch_size])
    logging.info("Loaded %d input rows into %s", len(rows), table)


def mapped_rows(rows, mapping):
    result = []
    for row in rows:
        result.append(tuple(convert(column, row[source]) for column, source in mapping.items()))
    return result


def snapshot(properties, reference):
    records = read_csv(properties)
    if not records:
        raise ValueError("The property snapshot is empty")
    wilayas, communes = [read_csv(reference / f"{table}.csv") for table in ("wilaya", "commune")]
    for row in wilayas + communes:
        row["source_code"] = "open_admin_data"
    wilaya_fields = {"wilaya_id": "id", "name_en": "name_en", "name_local": "name_local", "code_candidate": "wilaya_code_candidate", "latitude": "lat", "longitude": "lon", "source_code": "source_code", "collection_date": "collection_date"}
    commune_fields = {"commune_id": "id", "wilaya_id": "wilaya_id", "name_en": "name_en", "name_local": "name_local", "daira_reference_id": "parent_id", "postal_code": "postal_code", "latitude": "lat", "longitude": "lon", "source_code": "source_code", "collection_date": "collection_date"}
    types = sorted({row["property_type"] for row in records if row["property_type"]})
    tables = {
        "data_sources": (("source_code", "label", "homepage"), SOURCES),
        "property_types": (("type_code",), [(value,) for value in types]),
        "wilayas": (tuple(wilaya_fields), mapped_rows(wilayas, wilaya_fields)),
        "communes": (tuple(commune_fields), mapped_rows(communes, commune_fields)),
        "properties": (tuple(PROPERTY_FIELDS), mapped_rows(records, PROPERTY_FIELDS)),
    }
    supplements = {
        "property_source_links": ("property_source_links.csv", {name:name for name in
             ("link_id","record_id","source_code","source_file","source_row","listing_id","relation")}),
        "wilaya_population": ("wilaya_population.csv", {"wilaya_id":"wilaya_id","population_2008":"population_2008","original_name":"nom"}),
        "commune_context": ("commune_context.csv", {"commune_id":"commune_id","original_name":"commune",
               "latitude":"latitude","longitude":"longitude","distance_centre_km":"distance_centre_km","schools":"ecoles","stops":"arrets"}),
        "economic_indicators": ("economic_indicators.csv", {"indicator_id":"indicator_id","indicator":"indicateur","year":"annee","value":"valeur"}),
    }
    for table,(filename,mapping) in supplements.items():
        file = properties.parent / filename
        tables[table] = (tuple(mapping), mapped_rows(read_csv(file),mapping) if file.is_file() else [])
    for name, (_, rows) in tables.items():
        keys = [row[0] for row in rows]
        if len(keys) != len(set(keys)) or None in keys:
            raise ValueError(f"Missing or duplicate input primary keys in {name}")
    return tables


def load(tables, batch_size=500):
    if batch_size < 1:
        raise ValueError("Batch size must be positive")
    try:
        with connection() as client, client.cursor() as cursor:
            for table, (columns, rows) in tables.items():
                batch_upsert(cursor, table, columns, rows, batch_size)
                cursor.execute(f"SELECT `{columns[0]}` FROM `{table}`")
                actual = {row[0] for row in cursor.fetchall()}
                expected = {row[0] for row in rows}
                if actual != expected:
                    raise ValueError(f"{table} snapshot mismatch: {len(expected - actual)} missing, {len(actual - expected)} existing extra keys")
            client.commit()
        return {table: len(rows) for table, (_, rows) in tables.items()}
    except Exception:
        logging.error("Import failed; transaction rolled back")
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--properties", type=Path, default=ROOT / "data" / "processed" / "properties_cleaned.csv")
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--batch-size", type=int, default=500)
    args = parser.parse_args()
    configure_logging("database_load")
    load(snapshot(args.properties, reference_directory(args.reference)), args.batch_size)


if __name__ == "__main__":
    main()
