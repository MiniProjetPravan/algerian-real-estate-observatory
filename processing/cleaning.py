"""Conservative duplicate decisions, invalid values and statistical flags."""

import numpy as np
import pandas as pd


def deduplicate(frame):
    provenance = ["record_id", "source_file", "source_row"]
    removed = []
    kept = []
    for source, group in frame.groupby("source", sort=False):
        if source == "lkeria":
            legacy = group.source_file.str.contains("lkeria_20261226T133", regex=False)
            group = pd.concat([group[legacy].sort_values("collection_date",ascending=False,na_position="last",kind="stable"),
                               group[~legacy].sort_values(["source_file","collection_date"],ascending=True,na_position="last",kind="stable")])
            identity = group.listing_id.fillna(group.source_url).fillna(group.record_id)
            duplicate = identity.duplicated()
            reason = "repeated_listing_identity"
        else:
            duplicate = group.drop(columns=provenance).duplicated()
            reason = "identical_source_attributes_candidate"
        removed.append(group.loc[duplicate].assign(removal_reason=reason))
        kept.append(group.loc[~duplicate])
    return pd.concat(kept, ignore_index=True), pd.concat(removed, ignore_index=True)


def clean(frame):
    # Reject observed nonpositive values; retain missing values and unresolved units.
    invalid = (frame.raw_price.le(0) | frame.raw_area.le(0)).fillna(False)
    rejected = frame.loc[invalid].assign(removal_reason="nonpositive_price_or_area")
    result = frame.loc[~invalid].copy()
    result["price_placeholder"] = (result.source.eq("lkeria") & result.price_dzd.eq(1)).fillna(False)
    result.loc[result.price_placeholder, "price_dzd"] = np.nan
    result["inconsistent_land_rooms"] = result.property_type.eq("land") & result.rooms.gt(0)
    result.loc[result.inconsistent_land_rooms, "rooms"] = np.nan
    result["invalid_characteristics"] = False
    for col in ["rooms", "bathrooms", "building_age_years", "distance_to_center_km"]:
        bad = result[col].lt(0)
        result.loc[bad, "invalid_characteristics"] = True
        result.loc[bad, col] = np.nan
    for col in ["has_elevator", "has_parking", "has_garden_or_terrace", "has_legal_deed"]:
        bad = result[col].notna() & ~result[col].isin([0, 1])
        result.loc[bad, "invalid_characteristics"] = True
        result.loc[bad, col] = np.nan
    return result, rejected


def flag_outliers(frame):
    # Log-IQR within comparable source/type/transaction/basis groups; sparse groups remain unassessed.
    for value, flag in [("raw_price", "price_outlier"), ("raw_area", "area_outlier")]:
        frame[flag] = pd.Series(pd.NA, index=frame.index, dtype="boolean")
        keys = ["source", "property_type_raw", "transaction_type", "price_basis", "raw_currency", "raw_area_unit"]
        for _, group in frame.groupby(keys, dropna=False):
            values = group.loc[~group.price_placeholder, value].dropna()
            values = values[values.gt(0)]
            if len(values) < 10:
                continue
            logs = np.log(values.astype(float))
            q1, q3 = logs.quantile([0.25, 0.75])
            if q3 == q1:
                continue
            spread = 1.5 * (q3 - q1)
            frame.loc[values.index, flag] = (logs.lt(q1 - spread) | logs.gt(q3 + spread)).astype("boolean")
    frame["extreme_price_screen"] = (frame.raw_price.gt(1_000_000_000) & ~frame.price_placeholder).fillna(False)
    return frame
