"""Integrate supplied sale observations while preserving existing record IDs."""
from collections import defaultdict

import pandas as pd

from .transformation import normalize


def key(row):
    return (normalize(row.property_type_raw), normalize(row.commune_raw),
            float(row.raw_price), normalize(row.proximity_to_public_facilities))


def merge_supplied_sales(existing, incoming):
    """Match Kaggle derivatives by business attributes and Lkeria by listing ID.

    Preserve previous raw rows. Standardized units, sale status and location
    evidence are enriched from the user-confirmed export with source links.
    Ambiguous signature matches are retained in the exclusion audit for review.
    """
    base = existing.copy().reset_index(drop=True)
    by_signature = defaultdict(list)
    for i, row in base[base.source.eq("real_estate")].iterrows():
        by_signature[key(row)].append(i)
    live_ids = {str(row.listing_id): i for i, row in base[base.source.eq("lkeria")].iterrows()
                if pd.notna(row.listing_id)}
    added, removed, links = [], [], []
    for _, row in incoming.iterrows():
        candidates = []
        relation = None
        if row.source == "annonces_kaggle":
            candidates = [i for i in by_signature.get(key(row), [])
                          if abs(float(base.at[i, "raw_area"])-float(row.raw_area)) <= 1]
            exact = [i for i in candidates if base.at[i,"raw_area"] == row.raw_area]
            if exact:
                candidates = exact
            relation = "matching_source_signature"
        elif row.source == "annonces_lkeria" and str(row.listing_id) in live_ids:
            candidates = [live_ids[str(row.listing_id)]]
            relation = "matching_lkeria_listing_id"
        if not candidates:
            added.append(row)
            continue
        excluded = row.to_dict()
        excluded["removal_reason"] = relation if len(candidates) == 1 else "ambiguous_source_signature"
        excluded["matched_record_id"] = None
        if len(candidates) == 1:
            i = candidates[0]
            excluded["matched_record_id"] = base.at[i,"record_id"]
            links.append({"link_id": row.record_id, "record_id": base.at[i,"record_id"],
                          "source_code": row.source, "source_file": row.source_file,
                          "source_row": row.source_row, "listing_id": row.listing_id,
                          "relation": relation})
            if row.source == "annonces_kaggle":
                for column in ["price_dzd","surface_m2","price_basis","transaction_type","wilaya_code_raw","wilaya_raw"]:
                    base.at[i,column] = row[column]
            elif base.at[i,"transaction_type"] == "sale":
                # Existing collected sale values remain authoritative; fill only missing fields.
                for column in ["rooms","surface_m2","price_dzd"]:
                    if pd.isna(base.at[i,column]) and not (column=="price_dzd" and base.at[i,"price_placeholder"]):
                        base.at[i,column] = row[column]
        removed.append(excluded)
    kept = pd.concat([base, pd.DataFrame(added, columns=base.columns)], ignore_index=True)
    return kept, pd.DataFrame(removed), pd.DataFrame(links, columns=[
        "link_id","record_id","source_code","source_file","source_row","listing_id","relation"])


def context_snapshot(folder, wilayas, communes, out):
    """Join supplied contextual data to administrative IDs, without guessing missing values."""
    if not folder.is_dir():
        return
    pop = pd.read_csv(folder/"population.csv")
    context = pd.read_csv(folder/"communes.csv")
    economy = pd.read_csv(folder/"economie.csv")
    code_map = wilayas.set_index("wilaya_code_candidate").id.to_dict()
    pop["wilaya_id"] = pop.wilaya.map(code_map)
    if pop.wilaya_id.isna().any() or pop.wilaya_id.duplicated().any() or not pop.population_2008.gt(0).all():
        raise ValueError("Invalid supplied population reference")
    keys = communes.assign(key=communes.name_en.map(normalize))
    by_key = keys.groupby(["wilaya_id","key"]).id.agg(list).to_dict()
    context["wilaya_id"] = context.wilaya.map(code_map)
    context["commune_id"] = [ids[0] if len(ids)==1 else None for ids in (
        by_key.get((row.wilaya_id, normalize(row.commune)), []) for row in context.itertuples())]
    matched = context.dropna(subset=["commune_id"]).copy()
    if (matched.distance_centre_km<0).any():
        raise ValueError("Invalid supplied commune context")
    matched["_completeness"] = matched[["ecoles","arrets"]].notna().sum(axis=1)
    matched = matched.sort_values("_completeness",ascending=False,kind="stable")
    repeated = matched[matched.commune_id.duplicated()].drop(columns="_completeness")
    repeated.to_csv(out/"commune_context_duplicates.csv",index=False,encoding="utf-8-sig")
    matched = matched.drop_duplicates("commune_id").drop(columns="_completeness")
    if economy.duplicated(["indicateur","annee"]).any():
        raise ValueError("Duplicate national indicator year")
    economy["indicator_id"] = economy.indicateur + ":" + economy.annee.astype(str)
    pop.to_csv(out/"wilaya_population.csv",index=False,encoding="utf-8-sig")
    matched.to_csv(out/"commune_context.csv",index=False,encoding="utf-8-sig")
    context[context.commune_id.isna()].to_csv(out/"commune_context_unmatched.csv",index=False,encoding="utf-8-sig")
    economy.to_csv(out/"economic_indicators.csv",index=False,encoding="utf-8-sig")
