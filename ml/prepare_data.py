"""Prepare the original CSV DZD target, whose transaction and price basis are unverified."""
import numpy as np
import pandas as pd
import pymysql

from database.connection import connection

TARGET = "price_dzd"
RESIDENTIAL = {"apartment", "villa", "duplex", "studio", "villa_floor", "bungalow", "house"}
BASE = ["wilaya_id", "type_code", "surface_m2"]
OPTIONAL = ["commune_id", "location_tier", "condition_score", "has_legal_deed", "rooms", "property_condition", "floor", "bathrooms", "building_age_years",
            "has_elevator", "has_parking", "has_garden_or_terrace", "distance_to_center_km"]
CATEGORICAL = {"wilaya_id", "commune_id", "type_code", "property_condition"}
NUMERIC = [name for name in BASE + OPTIONAL if name not in CATEGORICAL]
MIN_ROWS, MIN_GROUPS = 50, 25


def retrieve():
    columns = ["record_id", "source_code", "listing_id", "transaction_type", "price_basis",
               TARGET, "wilaya_name", "commune_name", "geo_match_status", "price_placeholder",
               "invalid_characteristics", "cross_source_duplicate_candidate", "extreme_price_screen",
               *BASE, *OPTIONAL]
    with connection() as client, client.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute(f"SELECT {', '.join(columns)} FROM property_details ORDER BY record_id")
        return pd.DataFrame(cursor.fetchall(), columns=columns)


def related_groups(frame, scope='original'):
    """Conservative transitive grouping by location/type and surface within 5%.

    No price-based matching. A group can contain distinct properties, intentionally
    preventing superficially similar listings from crossing the split.
    """
    parents = list(range(len(frame)))

    def root(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    # Source-specific characteristics identify related rows more conservatively than
    # chaining thousands of houses solely by similar surface.
    identity = ["wilaya_id", "commune_id", "type_code", "rooms", "bathrooms", "floor",
                "building_age_years", "condition_score", "location_tier", "has_elevator",
                "has_parking", "has_garden_or_terrace", "has_legal_deed"]
    if scope == "sale":
        identity = ["wilaya_id","commune_id","type_code"]
    for _, group in frame.groupby(identity, dropna=False):
        ordered = group.sort_values("surface_m2")
        previous = None
        for i, row in ordered.iterrows():
            if previous is not None and row.surface_m2 <= previous[1] * 1.05:
                parents[root(i)] = root(previous[0])
            previous = (i, row.surface_m2)
    return pd.Series([root(i) for i in range(len(frame))], index=frame.index, name="group")


def prepare(raw, scope='original'):
    frame = raw.copy()
    for name in [TARGET, *NUMERIC]:
        frame[name] = pd.to_numeric(frame[name], errors="coerce").replace([np.inf, -np.inf], np.nan)
    for name in CATEGORICAL:
        frame[name] = frame[name].astype(object).where(frame[name].notna(), np.nan)
    for name in ["rooms", "bathrooms", "building_age_years", "distance_to_center_km"]:
        frame.loc[frame[name] < 0, name] = np.nan
    exclusions = {}
    checks = [
        ("source_cible_incompatible", frame.source_code.eq("house_prices")),
        ("type_code_inconnu", frame.type_code.isin(["house_code_0", "house_code_1", "house_code_2"])),
        ("prix_ou_surface_invalide", frame[TARGET].gt(0) & frame.surface_m2.gt(0) & frame.price_placeholder.eq(0)),
        ("wilaya_absente", frame.wilaya_id.notna()),
        ("caracteristiques_invalides", frame.invalid_characteristics.eq(0)),
        ("doublon_inter_source_signale", frame.cross_source_duplicate_candidate.eq(0)),
    ]
    if scope == "sale":
        checks[:2] = [
            ("transaction_ou_base_incompatible",frame.transaction_type.eq("sale") & frame.price_basis.eq("total_sale")),
            ("type_non_residentiel",frame.type_code.isin(RESIDENTIAL)),
        ]
    keep = pd.Series(True, index=frame.index)
    for label, valid in checks:
        exclusions[label] = int((keep & ~valid).sum())
        keep &= valid
    eligible = frame.loc[keep].reset_index(drop=True)
    # Collapse exact same-source repetitions when an identifier exists; retain
    # potential near duplicates as grouped observations for the held-out split.
    identified = eligible.listing_id.notna()
    duplicate = identified & eligible.duplicated(["source_code", "listing_id"])
    exclusions["identifiant_repeté"] = int(duplicate.sum())
    eligible = eligible.loc[~duplicate].reset_index(drop=True)
    eligible["group"] = related_groups(eligible, scope)
    verified_sales = (
        frame.transaction_type.eq("sale") & frame.price_basis.eq("total_sale") &
        frame.type_code.isin(RESIDENTIAL) & frame[TARGET].gt(0) & frame.surface_m2.gt(0) &
        frame.price_placeholder.eq(0)
    )
    audit = {
        "mysql_rows": len(raw),
        "transactions": raw.transaction_type.value_counts().to_dict(),
        "eligible_by_source": eligible.source_code.value_counts().to_dict(),
        "separate_verified_sale_candidates": int(verified_sales.sum()),
        "target_scope": "residential total listed sale price DZD (user-confirmed export and Lkeria)" if scope=="sale" else "house_prices: price_dzd, transaction and basis unverified",
        "excluded_sequentially": exclusions,
        "eligible_rows": len(eligible),
        "independent_groups": int(eligible.group.nunique()),
        "missing_features": eligible[BASE + OPTIONAL].isna().sum().to_dict(),
        "price_min": None if eligible.empty else float(eligible[TARGET].min()),
        "price_max": None if eligible.empty else float(eligible[TARGET].max()),
        "price_skew": float(eligible[TARGET].skew()) if len(eligible) >= 3 and eligible[TARGET].nunique() > 1 else None,
        "extreme_flags_retained": int(eligible.extreme_price_screen.eq(1).sum()),
        "minimum_rows": MIN_ROWS, "minimum_groups": MIN_GROUPS,
    }
    return eligible, audit


def select_features(training):
    # Optional features must vary and be present in at least half of training rows.
    return BASE + [name for name in OPTIONAL
                   if training[name].notna().mean() >= .5 and training[name].nunique() > 1]


def domain(frame, features):
    locations = frame[["wilaya_id", "wilaya_name", "commune_id", "commune_name", "type_code"]].drop_duplicates().astype(object)
    locations = locations.where(locations.notna(), None)
    ranges = {name: {"min": float(frame[name].min()), "max": float(frame[name].max())}
              for name in features if name in NUMERIC and frame[name].notna().any()}
    categories = {name: sorted(frame[name].dropna().unique().tolist())
                  for name in features if name in CATEGORICAL}
    return {"locations": locations.to_dict("records"), "ranges": ranges, "categories": categories}
