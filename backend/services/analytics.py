"""Live descriptive aggregation with the Phase 3 price-basis conventions."""

from backend.utils.filters import where
from .db import cursor

COMPARABLE = "transaction_type IN ('sale','rental') AND price_basis IS NOT NULL AND price_dzd IS NOT NULL AND price_placeholder=0"
AMOUNTS = f"""amounts AS (
    SELECT group_id, transaction_type, price_basis AS basis, 'advertised_dzd' AS metric, price_dzd AS amount
    FROM filtered WHERE {COMPARABLE}
    UNION ALL SELECT group_id, 'sale', 'per_m2', 'sale_dzd_per_m2', price_per_m2_dzd
    FROM filtered WHERE transaction_type='sale' AND price_per_m2_dzd IS NOT NULL AND price_placeholder=0
    UNION ALL SELECT group_id, 'rental', 'per_m2_month', 'rent_dzd_per_m2_month', monthly_rent_per_m2_dzd
    FROM filtered WHERE transaction_type='rental' AND monthly_rent_per_m2_dzd IS NOT NULL AND price_placeholder=0
    UNION ALL SELECT group_id, 'unknown', 'unknown', 'supplied_dzd', price_dzd
    FROM filtered WHERE source_code='house_prices' AND price_dzd IS NOT NULL
    UNION ALL SELECT group_id, 'unknown', 'unknown', 'supplied_ratio', price_dzd/surface_m2
    FROM filtered WHERE source_code='house_prices' AND price_dzd IS NOT NULL AND surface_m2>0
    UNION ALL SELECT group_id, 'unknown', 'unknown', 'raw_source_amount', raw_price
    FROM filtered WHERE source_code='real_estate' AND raw_price>0
)"""
SURFACE_BAND = "CASE WHEN p.surface_m2 IS NULL THEN 'unknown' WHEN p.surface_m2<80 THEN 'under_80' WHEN p.surface_m2<150 THEN '80_to_149' WHEN p.surface_m2<300 THEN '150_to_299' ELSE '300_and_above' END"
GROUPS = {"all": ("'all'", "'All observations'"), "wilaya": ("p.wilaya_id", "p.wilaya_name"),
          "commune": ("p.commune_id", "p.commune_name"), "property_type": ("p.type_code", "p.type_code"),
          "surface": (SURFACE_BAND, SURFACE_BAND)}
CHARACTERISTICS = {"rooms": "rooms", "bathrooms": "bathrooms", "condition": "property_condition", "condition_score": "condition_score",
                   "floor": "floor", "building_age_years": "building_age_years", "has_elevator": "has_elevator",
                   "has_parking": "has_parking", "has_garden_or_terrace": "has_garden_or_terrace", "has_legal_deed": "has_legal_deed",
                   "distance_to_center_km": "distance_to_center_km", "location_tier": "location_tier",
                   "price_type": "price_type", "proximity_to_public_facilities": "proximity_to_public_facilities",
                   "population_2008": "population_2008", "schools": "schools", "stops": "stops", "commune_distance_km": "commune_distance_km"}
COUNT_COLUMNS = {
    "observations": "COUNT(*)", "sales": "COUNT(CASE WHEN transaction_type='sale' THEN 1 END)",
    "rentals": "COUNT(CASE WHEN transaction_type='rental' THEN 1 END)", "unknown_transactions": "COUNT(CASE WHEN transaction_type='unknown' THEN 1 END)",
    "known_prices": "COUNT(price_dzd)", "known_surfaces": "COUNT(surface_m2)",
    "comparable_prices": f"COUNT(CASE WHEN {COMPARABLE} THEN 1 END)",
    "supplied_dzd_count": "COUNT(CASE WHEN source_code='house_prices' AND price_dzd IS NOT NULL THEN 1 END)",
    "raw_source_count": "COUNT(CASE WHEN source_code='real_estate' AND raw_price>0 THEN 1 END)",
    "sale_rates": "COUNT(price_per_m2_dzd)", "rental_rates": "COUNT(monthly_rent_per_m2_dzd)",
    "price_placeholders": "COUNT(CASE WHEN price_placeholder=1 THEN 1 END)",
    "extreme_prices": "COUNT(CASE WHEN extreme_price_screen=1 THEN 1 END)",
    "candidate_geography": "COUNT(CASE WHEN geo_match_status='candidate_code' THEN 1 END)",
    "without_wilaya": "COUNT(CASE WHEN wilaya_id IS NULL THEN 1 END)", "without_commune": "COUNT(CASE WHEN commune_id IS NULL THEN 1 END)",
    "distinct_wilayas": "COUNT(DISTINCT wilaya_id)", "distinct_communes": "COUNT(DISTINCT commune_id)",
}


def percentile(fraction):
    """Linear interpolation of sorted values, matching Phase 4 quartiles."""
    rank = f"(1+(n-1)*{fraction})"
    low = f"MAX(CASE WHEN rn=FLOOR({rank}) THEN amount END)"
    high = f"MAX(CASE WHEN rn=CEIL({rank}) THEN amount END)"
    return f"({low}+({high}-{low})*MAX({rank}-FLOOR({rank})))"


def grouped(filters, dimension="all", characteristic=None):
    with cursor() as db:
        return _grouped(db, filters, dimension, characteristic)


def _grouped(db, filters, dimension="all", characteristic=None):
    predicate, params = where(filters)
    if characteristic is not None:
        expression = f"p.{CHARACTERISTICS[characteristic]}"
        group_id, label = expression, expression
    else:
        group_id, label = GROUPS[dimension]
    # A single filtered relation is reused for the grouping and price summaries.
    base = f"""WITH filtered AS (SELECT {group_id} AS group_id, {label} AS group_label,
        p.transaction_type, p.price_basis, p.price_dzd, p.price_per_m2_dzd, p.monthly_rent_per_m2_dzd,
        p.source_code, p.raw_price, p.surface_m2, p.wilaya_id, p.commune_id, p.geo_match_status, p.price_placeholder, p.extreme_price_screen
        FROM property_details p WHERE {predicate})"""
    counts_sql = ", ".join(f"{expression} AS {name}" for name, expression in COUNT_COLUMNS.items())
    db.execute(base + f" SELECT group_id, MAX(group_label) AS label, {counts_sql} FROM filtered GROUP BY group_id ORDER BY observations DESC, group_id", params)
    groups = {}
    for row in db.fetchall():
        key = row["group_id"]
        groups[key] = {"id": key, "label": row["label"], "counts": {name: row[name] for name in COUNT_COLUMNS}, "prices": []}
    if groups:
        partition = "group_id, transaction_type, basis, metric"
        db.execute(base + f""", {AMOUNTS}, ranked AS (
                    SELECT amounts.*, ROW_NUMBER() OVER(PARTITION BY {partition} ORDER BY amount) AS rn,
                           COUNT(*) OVER(PARTITION BY {partition}) AS n FROM amounts
                ) SELECT {partition}, COUNT(*) AS observations, AVG(amount) AS mean_dzd,
                    AVG(CASE WHEN rn IN (FLOOR((n+1)/2), FLOOR((n+2)/2)) THEN amount END) AS median_dzd,
                    STDDEV_SAMP(amount) AS std_dzd, MIN(amount) AS min_dzd, MAX(amount) AS max_dzd,
                    {percentile('0.25')} AS q1_dzd, {percentile('0.75')} AS q3_dzd
                FROM ranked GROUP BY {partition} ORDER BY {partition}""", params)
        for row in db.fetchall():
            key = row.pop("group_id")
            groups[key]["prices"].append(row)
    return list(groups.values())


def statistics(filters):
    predicate, params = where(filters)
    with cursor() as db:
        groups = _grouped(db, filters)
        db.execute(f"SELECT COUNT(p.surface_m2) AS observations, AVG(p.surface_m2) AS mean_m2 FROM properties p WHERE {predicate}", params)
        surface = db.fetchone()
        db.execute(f"SELECT COUNT(p.raw_area) AS observations, AVG(p.raw_area) AS mean_raw FROM properties p WHERE ({predicate}) AND p.source_code='real_estate'", params)
        raw_surface = db.fetchone()
        db.execute(f"""WITH filtered AS (
                    SELECT 'all' AS group_id, p.transaction_type, p.price_basis, p.price_dzd, p.price_placeholder,
                           p.price_per_m2_dzd, p.monthly_rent_per_m2_dzd, p.source_code, p.raw_price, p.surface_m2 FROM properties p WHERE {predicate}
                ), {AMOUNTS}, binned AS (
                    SELECT transaction_type, basis, metric, FLOOR(4*LOG10(amount)) AS bin FROM amounts
                ) SELECT transaction_type, basis, metric, bin, COUNT(*) AS observations FROM binned
                  GROUP BY transaction_type, basis, metric, bin ORDER BY transaction_type, basis, metric, bin""", params)
        histogram = [{**row, "bin": int(row["bin"]), "lower_dzd": 10 ** (int(row["bin"]) / 4),
                      "upper_dzd": 10 ** ((int(row["bin"]) + 1) / 4)} for row in db.fetchall()]
    return {"counts": groups[0]["counts"] if groups else dict.fromkeys(COUNT_COLUMNS, 0),
            "prices": groups[0]["prices"] if groups else [], "surface": surface, "raw_surface": raw_surface, "histogram": histogram}


def surface_analysis(filters, limit, population=None):
    predicate, params = where(filters)
    metrics = {
        "supplied_unknown_basis": ("p.source_code='house_prices'", "p.surface_m2", "p.price_dzd"),
        "supplied_ratio": ("p.source_code='house_prices'", "p.surface_m2", "p.price_dzd/p.surface_m2"),
        "real_estate_raw": ("p.source_code='real_estate'", "p.raw_area", "p.raw_price"),
        "sale_total": ("p.transaction_type='sale' AND p.price_basis='total_sale'", "p.surface_m2", "p.price_dzd"),
        "sale_per_m2": ("p.transaction_type='sale'", "p.surface_m2", "p.price_per_m2_dzd"),
        "sale_advertised_rate": ("p.transaction_type='sale' AND p.price_basis='per_m2'", "p.surface_m2", "p.price_dzd"),
        "sale_land_rate": ("p.transaction_type='sale' AND p.type_code='land' AND p.price_basis='per_m2'", "p.surface_m2", "p.price_dzd"),
        "rent_monthly": ("p.transaction_type='rental' AND p.price_basis='per_month'", "p.surface_m2", "p.price_dzd"),
        "rent_per_m2_month": ("p.transaction_type='rental'", "p.surface_m2", "p.monthly_rent_per_m2_dzd"),
    }
    x = y = None
    if population:
        scope, x, y = metrics[population]
        predicate += f" AND ({scope}) AND {x}>0 AND {y}>0"
    else:
        predicate += f" AND ((p.surface_m2 IS NOT NULL AND {COMPARABLE}) OR p.source_code IN ('house_prices','real_estate'))"
    fit = None
    with cursor() as db:
        groups = _grouped(db, filters, "surface")
        db.execute(f"SELECT COUNT(*) AS total FROM properties p WHERE {predicate}", params)
        total = db.fetchone()["total"]
        if population and total >= 3:
            db.execute(f"""SELECT AVG(LN({x})) AS mx, AVG(LN({y})) AS my,
                VAR_POP(LN({x})) AS vx, VAR_POP(LN({y})) AS vy,
                AVG(LN({x})*LN({y})) AS cross_xy FROM properties p WHERE {predicate}""", params)
            row = db.fetchone()
            if row["vx"] and row["vy"]:
                mx,my,vx,vy,cross = [float(row[k]) for k in ("mx","my","vx","vy","cross_xy")]
                covariance = cross-mx*my
                slope = covariance/vx
                fit = {"slope":slope,"intercept":my-slope*mx,"rSquared":min(1,covariance**2/(vx*vy)),"n":total}
        order = "CRC32(p.record_id), p.record_id" if population and total > limit else "p.record_id"
        db.execute(f"""SELECT p.record_id, p.source_code, p.transaction_type, p.price_basis, p.type_code, p.wilaya_id,
                       p.surface_m2, p.price_dzd, p.price_per_m2_dzd, p.monthly_rent_per_m2_dzd, p.raw_price, p.raw_area,
                       CASE WHEN p.source_code='house_prices' THEN p.price_dzd/p.surface_m2 END AS supplied_ratio,
                       p.extreme_price_screen FROM properties p WHERE {predicate}
                       ORDER BY {order} LIMIT %s""", (*params, limit))
        points = list(db.fetchall())
    for point in points:
        point["extreme_price_screen"] = bool(point["extreme_price_screen"])
    return groups, points, total, fit


def map_locations(filters, level):
    table, key = ("wilayas", "wilaya_id") if level == "wilaya" else ("communes", "commune_id")
    with cursor() as db:
        groups = _grouped(db, filters, level)
        db.execute(f"SELECT {key} AS id, name_en, name_local, latitude, longitude, wilaya_id FROM {table}")
        geography = {row["id"]: row for row in db.fetchall()}
    locations, unmapped = [], 0
    for group in groups:
        reference = geography.get(group["id"])
        if reference is None:
            unmapped += group["counts"]["observations"]
        else:
            locations.append({**reference, "counts": group["counts"], "prices": group["prices"]})
    return locations, unmapped


def context():
    with cursor() as db:
        db.execute("SELECT * FROM wilaya_population ORDER BY wilaya_id")
        population=list(db.fetchall())
        db.execute("SELECT * FROM commune_context ORDER BY commune_id")
        communes=list(db.fetchall())
        db.execute("SELECT * FROM economic_indicators ORDER BY indicator,year")
        economy=list(db.fetchall())
    return {"population":population,"communes":communes,"economy":economy,
            "scope":"Supplied CSV context; provenance unverified; population is historical 2008, not current."}
