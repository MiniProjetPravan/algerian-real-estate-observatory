"""Pairwise Spearman correlations with explicit pair counts."""

def correlations(frame, price):
    columns = list(dict.fromkeys([price, "surface_m2", "rooms", "bathrooms", "floor", "building_age_years", "condition_score", "location_tier", "has_legal_deed", "distance_to_center_km", "has_parking", "has_elevator"]))
    if price == "raw_price":
        columns.append("raw_area")
    values = frame[columns].dropna(axis=1, how="all")
    values = values.loc[:, values.nunique() > 1]
    # Filtered backend cohorts can be empty or contain only constant variables.
    if values.shape[1] == 0:
        return {"spearman": {}, "pair_counts": {}}
    counts = values.notna().astype(int).T @ values.notna().astype(int)
    return {"spearman": values.corr(method="spearman", min_periods=3).to_dict(), "pair_counts": counts.to_dict()}
