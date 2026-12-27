"""Paginated property observations, detail lookups and reference catalogs."""

import csv
import io
import tempfile
from datetime import datetime

from .db import cursor
from backend.utils.filters import TYPE_LABELS, where
from backend.utils.responses import json_value

LIST_COLUMNS = """p.record_id, p.listing_id, p.source_code, p.source_url, p.transaction_type,
    p.type_code, p.wilaya_id, p.wilaya_name, p.commune_id, p.commune_name, p.geo_match_status,
    p.latitude, p.longitude, p.coordinate_level, p.price_dzd, p.price_basis, p.price_per_m2_dzd,
    p.monthly_rent_per_m2_dzd, p.surface_m2, p.rooms, p.property_condition,
    CAST(p.raw_price AS CHAR) AS raw_price, p.raw_area, p.publication_date, p.collection_date, p.price_placeholder, p.extreme_price_screen, p.price_outlier"""
DETAIL_COLUMNS = LIST_COLUMNS + """, p.raw_currency,
    p.raw_price_unit, p.price_text, p.raw_area_unit, p.property_type_raw,
    p.wilaya_code_raw, p.wilaya_raw, p.commune_raw, p.condition_raw, p.price_type,
    p.proximity_to_public_facilities, p.last_updated_date, p.bathrooms, p.floor, p.building_age_years,
    p.condition_score, p.location_tier, p.has_elevator, p.has_parking, p.has_garden_or_terrace,
    p.has_legal_deed, p.distance_to_center_km, p.inconsistent_land_rooms, p.invalid_characteristics,
    p.area_outlier, p.cross_source_duplicate_candidate, p.population_2008, p.commune_distance_km, p.schools, p.stops"""
BOOLEAN_FIELDS = ("price_placeholder", "extreme_price_screen", "price_outlier", "has_elevator", "has_parking",
                  "has_garden_or_terrace", "has_legal_deed", "inconsistent_land_rooms", "invalid_characteristics",
                  "area_outlier", "cross_source_duplicate_candidate")


def property_row(row):
    if row is None:
        return None
    for field in BOOLEAN_FIELDS:
        if field in row and row[field] is not None:
            row[field] = bool(row[field])
    return row


def sort_clause(sort, order):
    ordering = f"p.{sort} IS NULL, p.{sort} {order.upper()}"
    if sort != "record_id":
        ordering += ", p.record_id ASC"
    return ordering


def listings(filters, page, limit, sort, order):
    predicate, params = where(filters)
    ordering = sort_clause(sort, order)
    with cursor() as db:
        db.execute(f"SELECT COUNT(*) AS total FROM properties p WHERE {predicate}", params)
        total = db.fetchone()["total"]
        offset = (page - 1) * limit
        records = []
        if offset < total:
            db.execute(f"SELECT {LIST_COLUMNS} FROM property_details p WHERE {predicate} ORDER BY {ordering} LIMIT %s OFFSET %s", (*params, limit, offset))
            records = [property_row(row) for row in db.fetchall()]
    pages = (total + limit - 1) // limit
    return records, {"page": page, "limit": limit, "total": total, "pages": pages, "has_next": page < pages,
                     "has_previous": 1 < page <= pages + 1}


def csv_value(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value  # Prevent spreadsheet formula injection in source text.
    return json_value(value) if isinstance(value, datetime) else value


def export_csv(filters, sort, order):
    """Materialize a CSV in a bounded spool using an unbuffered MySQL cursor."""
    predicate, params = where(filters)
    ordering = sort_clause(sort, order)
    stream = tempfile.SpooledTemporaryFile(max_size=1024 * 1024, mode="w+b")
    text = io.TextIOWrapper(stream, encoding="utf-8-sig", newline="")
    try:
        with cursor(server_side=True) as db:
            db.execute(f"SELECT {LIST_COLUMNS} FROM property_details p WHERE {predicate} ORDER BY {ordering}", params)
            headers = [column[0] for column in db.description]
            writer = csv.writer(text)
            writer.writerow(headers)
            for row in db:
                writer.writerow([csv_value(row[field]) for field in headers])
        text.flush()
        text.detach()
        stream.seek(0)
        return stream
    except Exception:
        text.close()
        raise


def detail(record_id):
    with cursor() as db:
        db.execute(f"SELECT {DETAIL_COLUMNS} FROM property_details p WHERE p.record_id=%s", (record_id,))
        row=property_row(db.fetchone())
        if row is not None:
            db.execute("SELECT source_code,relation FROM property_source_links WHERE record_id=%s ORDER BY source_code",(record_id,))
            row["source_links"]=list(db.fetchall())
        return row


def wilayas():
    with cursor() as db:
        db.execute("""SELECT w.wilaya_id, w.name_en, w.name_local, w.code_candidate, w.latitude, w.longitude,
                      (SELECT COUNT(*) FROM communes c WHERE c.wilaya_id=w.wilaya_id) AS commune_count
                      FROM wilayas w ORDER BY w.code_candidate, w.wilaya_id""")
        return list(db.fetchall())


def communes(wilaya=None):
    with cursor() as db:
        sql = """SELECT c.commune_id, c.wilaya_id, c.name_en, c.name_local, c.postal_code,
                        c.latitude, c.longitude, w.name_en AS wilaya_name
                 FROM communes c JOIN wilayas w ON c.wilaya_id=w.wilaya_id"""
        params = ()
        if wilaya is not None:
            sql += " WHERE w.wilaya_id=%s OR w.name_en=%s OR w.name_local=%s"
            params = (wilaya, wilaya, wilaya)
        db.execute(sql + " ORDER BY w.code_candidate, c.name_en, c.commune_id", params)
        return list(db.fetchall())


def property_types():
    with cursor() as db:
        db.execute("""SELECT t.type_code, COUNT(p.record_id) AS observations FROM property_types t
                   LEFT JOIN properties p ON p.type_code=t.type_code GROUP BY t.type_code ORDER BY t.type_code""")
        rows = list(db.fetchall())
        db.execute("SELECT COUNT(*) AS unknown_count FROM properties WHERE type_code IS NULL")
        unknown = db.fetchone()["unknown_count"]
    for row in rows:
        row["label_fr"] = TYPE_LABELS.get(row["type_code"], row["type_code"])
    return rows, unknown


def sources():
    with cursor() as db:
        db.execute("""SELECT s.source_code, s.label, s.homepage, COALESCE(p.observations,0) AS properties,
                       COALESCE(w.observations,0) AS wilayas, COALESCE(c.observations,0) AS communes, COALESCE(l.observations,0) AS linked_properties,
                       p.first_collection AS property_collection_from, p.last_collection AS property_collection_to,
                       w.first_collection AS wilaya_collection_from, w.last_collection AS wilaya_collection_to,
                       c.first_collection AS commune_collection_from, c.last_collection AS commune_collection_to
                FROM data_sources s
                LEFT JOIN (SELECT source_code, COUNT(*) AS observations, MIN(collection_date) AS first_collection,
                           MAX(collection_date) AS last_collection FROM properties GROUP BY source_code) p USING(source_code)
                LEFT JOIN (SELECT source_code, COUNT(*) AS observations, MIN(collection_date) AS first_collection,
                           MAX(collection_date) AS last_collection FROM wilayas GROUP BY source_code) w USING(source_code)
                LEFT JOIN (SELECT source_code, COUNT(*) AS observations, MIN(collection_date) AS first_collection,
                           MAX(collection_date) AS last_collection FROM communes GROUP BY source_code) c USING(source_code)
                LEFT JOIN (SELECT source_code,COUNT(*) AS observations FROM property_source_links GROUP BY source_code) l USING(source_code)
                ORDER BY s.source_code""")
        return list(db.fetchall())
