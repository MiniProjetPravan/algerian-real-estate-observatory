"""Retrieve the MySQL snapshot and summarize comparable price populations."""

import pandas as pd
import pymysql

from database.connection import connection


def retrieve():
    columns = "source_code, raw_price, raw_area, transaction_type, price_basis, price_dzd, price_per_m2_dzd, monthly_rent_per_m2_dzd, surface_m2, rooms, bathrooms, floor, building_age_years, condition_score, location_tier, has_legal_deed, price_type, proximity_to_public_facilities, has_elevator, has_parking, has_garden_or_terrace, distance_to_center_km, type_code, wilaya_name, commune_name, geo_match_status, price_placeholder, extreme_price_screen, price_outlier, area_outlier"
    with connection() as client, client.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute(f"SELECT {columns} FROM property_details ORDER BY record_id")
        frame = pd.DataFrame(cursor.fetchall())
    for name in ["raw_price", "raw_area", "price_dzd", "price_per_m2_dzd", "monthly_rent_per_m2_dzd", "surface_m2", "rooms", "bathrooms", "floor", "building_age_years", "condition_score", "location_tier", "has_legal_deed", "has_elevator", "has_parking", "has_garden_or_terrace", "distance_to_center_km"]:
        frame[name] = pd.to_numeric(frame[name], errors="coerce")
    frame["supplied_ratio"] = (frame.price_dzd / frame.surface_m2).where(frame.source_code.eq("house_prices") & frame.surface_m2.gt(0))
    return frame


def populations(frame):
    sales = frame[frame.transaction_type.eq("sale")]
    rentals = frame[frame.transaction_type.eq("rental")]
    return {
        "supplied_unknown_basis": (frame[frame.source_code.eq("house_prices")], "price_dzd"),
        "supplied_ratio": (frame[frame.source_code.eq("house_prices")], "supplied_ratio"),
        "real_estate_raw": (frame[frame.source_code.eq("real_estate")], "raw_price"),
        "sale_total": (sales[sales.price_basis.eq("total_sale")], "price_dzd"),
        "sale_per_m2": (sales, "price_per_m2_dzd"),
        "sale_advertised_rate": (sales[sales.price_basis.eq("per_m2")], "price_dzd"),
        "sale_land_rate": (sales[sales.type_code.eq("land") & sales.price_basis.eq("per_m2")], "price_dzd"),
        "rent_monthly": (rentals[rentals.price_basis.eq("per_month")], "price_dzd"),
        "rent_per_m2_month": (rentals, "monthly_rent_per_m2_dzd"),
    }


def summary(series):
    valid = series.dropna()
    values = {"n": len(valid), "missing": int(series.isna().sum())}
    if len(valid):
        values.update(mean=valid.mean(), median=valid.median(), std=valid.std(), min=valid.min(), q1=valid.quantile(.25), q3=valid.quantile(.75), max=valid.max())
    return values


def describe(frame, groups):
    output = {"total_records": len(frame), "sources": frame.source_code.value_counts().to_dict(),
              "transactions": frame.transaction_type.value_counts().to_dict(),
              "geo_status": frame.geo_match_status.value_counts().to_dict(),
              "missing_group_label": "non renseigné", "populations": {}}
    for name, (subset, metric) in groups.items():
        priced = subset[subset[metric].notna()]
        entry = {"metric": metric, "price": summary(subset[metric]), "surface": summary(subset.surface_m2), "raw_area": summary(subset.raw_area) if name == "real_estate_raw" else None,
                 "quality": {"rows": len(subset), "placeholders": int(subset.price_placeholder.eq(1).sum()),
                             "extreme_price_screen": int(priced.extreme_price_screen.eq(1).sum()),
                             "price_outlier_unassessed": int(subset.price_outlier.isna().sum()),
                             "area_outlier_unassessed": int(subset.area_outlier.isna().sum())},
                 "coverage": {"wilayas": subset.wilaya_name.nunique(), "communes": subset.commune_name.nunique(),
                              "wilaya_counts": subset.wilaya_name.fillna("non identifié").value_counts().to_dict(),
                              "priced_wilayas": priced.wilaya_name.nunique(), "priced_communes": priced.commune_name.nunique(),
                              "priced_wilaya_counts": priced.wilaya_name.fillna("non identifié").value_counts().to_dict()},
                 "group_summaries": {}}
        for dimension in ["wilaya_name", "commune_name", "type_code", "rooms", "condition_score", "location_tier", "has_legal_deed", "has_parking", "has_elevator", "price_type", "proximity_to_public_facilities"]:
            entry["group_summaries"][dimension] = {"non renseigné" if pd.isna(label) else str(label): summary(group[metric]) for label, group in subset.groupby(dimension, dropna=False)}
        output["populations"][name] = entry
    return output
