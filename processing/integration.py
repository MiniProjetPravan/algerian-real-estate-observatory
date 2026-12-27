"""Join to the saved administrative reference using explicit match confidence."""

import pandas as pd

from .transformation import normalize


def enrich(frame, wilayas, communes):
    wilayas = wilayas.copy()
    communes = communes.copy()
    for table in [wilayas, communes]:
        if table.id.duplicated().any():
            raise ValueError("Duplicate administrative IDs")
        table["key"] = table.name_en.map(normalize)
    by_id = wilayas.set_index("id")
    by_code = wilayas.groupby("wilaya_code_candidate").id.agg(list).to_dict()
    by_name = wilayas.groupby("key").id.agg(list).to_dict()
    by_commune = {key: group for key, group in communes.groupby("key")}
    # Explicit spelling variants in the collected Lkeria data, within verified Alger only.
    aliases = {"haraoua": "herraoua", "douera": "douira"}
    matches = []
    for row in frame.itertuples():
        match = dict.fromkeys(["wilaya_id", "wilaya_name", "wilaya_code_candidate", "commune_id", "commune_name", "latitude", "longitude", "coordinate_level", "geo_source_url"])
        wid, commune, status = None, None, "unmatched"
        if row.source == "house_prices":
            candidates = by_code.get(row.wilaya_code_raw, [])
            if len(candidates) == 1:
                wid, status = candidates[0], "candidate_code"
        else:
            name = normalize(row.wilaya_raw)
            candidates = by_name.get(name, [])
            code_fallback = False
            if len(candidates) == 1:
                wid = candidates[0]
            elif pd.notna(row.wilaya_code_raw):
                candidates = by_code.get(row.wilaya_code_raw, [])
                if len(candidates) == 1:
                    wid = candidates[0]
                    code_fallback = True
            key = normalize(row.commune_raw)
            if wid == "DZ016":
                key = aliases.get(key, key)
            candidates = by_commune.get(key, communes.iloc[:0])
            if wid:
                candidates = candidates[candidates.wilaya_id.eq(wid)]
            if len(candidates) == 1 and (wid or not name):
                commune = candidates.iloc[0]
                wid = commune.wilaya_id
                status = "candidate_code" if code_fallback else "commune_with_wilaya" if name else "unique_commune_name"
            elif wid:
                status = "wilaya_only_commune_unmatched"
            elif len(candidates) > 1:
                status = "ambiguous_commune"
        if wid:
            ref = by_id.loc[wid]
            match.update(wilaya_id=wid, wilaya_name=ref.name_en, wilaya_code_candidate=ref.wilaya_code_candidate,
                         latitude=ref.lat, longitude=ref.lon, coordinate_level="wilaya", geo_source_url=ref.source_url)
        if commune is not None:
            match.update(commune_id=commune.id, commune_name=commune.name_en, latitude=commune.lat,
                         longitude=commune.lon, coordinate_level="commune")
        match["geo_match_status"] = status
        matches.append(match)
    return pd.concat([frame.reset_index(drop=True), pd.DataFrame(matches)], axis=1)


def engineer(frame):
    frame["price_per_m2_dzd"] = frame.price_dzd.where(frame.price_basis.eq("per_m2") & frame.transaction_type.eq("sale"))
    totals = frame.price_basis.eq("total_sale") & frame.surface_m2.gt(0)
    frame.loc[totals, "price_per_m2_dzd"] = frame.loc[totals, "price_dzd"] / frame.loc[totals, "surface_m2"]
    frame["monthly_rent_per_m2_dzd"] = (frame.price_dzd / frame.surface_m2).where(frame.price_basis.eq("per_month") & frame.surface_m2.gt(0))
    # Cross-source matches require stronger identity evidence than similar prices and areas.
    key = ["commune_id", "property_type", "raw_price", "raw_area"]
    comparable = frame.dropna(subset=key)
    potential = comparable.groupby(key).source.transform("nunique").gt(1)
    frame["cross_source_duplicate_candidate"] = False
    frame.loc[potential[potential].index, "cross_source_duplicate_candidate"] = True
    return frame
