"""Translate source schemas without assuming undocumented units or categories."""

import re
import unicodedata

import numpy as np
import pandas as pd


def normalize(value):
    if pd.isna(value):
        return ""
    plain = unicodedata.normalize("NFKD", str(value))
    return re.sub(r"[^a-z0-9]", "", plain.encode("ascii", "ignore").decode().lower())


TYPES = {normalize(x): y for x, y in {
    "appartement": "apartment", "villa": "villa", "terrain": "land", "local": "commercial",
    "carcasse": "unfinished_building", "immeuble": "building", "duplex": "duplex",
    "studio": "studio", "hangar": "warehouse", "bungalow": "bungalow", "usine": "factory",
    "niveau de villa": "villa_floor", "bureau": "office", "maison": "house",
}.items()}
CONDITIONS = {normalize(x): y for x, y in {
    "neuf": "new", "très bon état": "very_good", "bon état": "good", "à rénover": "needs_renovation",
    "fini": "finished", "semi fini": "partially_finished",
}.items()}
FEATURES = ["rooms", "bathrooms", "floor", "building_age_years", "condition_score", "location_tier",
            "has_elevator", "has_parking", "has_garden_or_terrace", "has_legal_deed", "distance_to_center_km"]
FIELDS = ["record_id", "source", "source_file", "source_row", "listing_id", "source_url",
          "raw_price", "raw_currency", "raw_price_unit", "price_text", "price_dzd", "price_basis",
          "raw_area", "raw_area_unit", "surface_m2", "wilaya_code_raw", "wilaya_raw", "commune_raw",
          "property_type_raw", "property_type", "transaction_type", "condition_raw", "condition",
          "price_type", "proximity_to_public_facilities", "publication_date", "last_updated_date", "collection_date", *FEATURES]


def transform(frame, source, filename):
    output = pd.DataFrame(index=frame.index, columns=FIELDS)
    output["source"] = source
    output["source_file"] = filename
    output["source_row"] = np.arange(2, len(frame) + 2)
    output["record_id"] = output.source_file + ":" + output.source_row.astype(str)
    if source == "house_prices":
        mapping = {"price_dzd": "raw_price", "surface_m2": "raw_area", "wilaya_code": "wilaya_code_raw", "property_type": "property_type_raw"}
        output["raw_currency"] = "DZD"
        output["raw_area_unit"] = "m2"
    elif source == "real_estate":
        mapping = {"price": "raw_price", "area": "raw_area", "location": "commune_raw", "asset_type": "property_type_raw", "price_type": "price_type", "proximity_to_public_facilities": "proximity_to_public_facilities"}
    elif source == "annonces":
        mapping = {"prix_total":"raw_price","surface":"raw_area","wilaya":"wilaya_code_raw",
                   "nom_wilaya":"wilaya_raw","commune":"commune_raw","type":"property_type_raw",
                   "id":"listing_id","url":"source_url","pieces":"rooms",
                   "proximite":"proximity_to_public_facilities"}
        output["source"] = frame.source.map({"kaggle":"annonces_kaggle","lkeria":"annonces_lkeria","darrna":"annonces_darrna"})
        if output.source.isna().any():
            raise ValueError("Unrecognized supplied sale provenance")
        output["raw_currency"] = "DZD"
        output["raw_area_unit"] = "m2"
        output["transaction_type"] = "sale"
    else:
        mapping = {"price": "raw_price", "currency": "raw_currency", "price_unit": "raw_price_unit", "surface_m2": "raw_area", "wilaya": "wilaya_raw", "commune": "commune_raw", "property_type": "property_type_raw", "condition": "condition_raw"}
        mapping.update({col: col for col in ["listing_id", "source_url", "price_text", "transaction_type", "publication_date", "last_updated_date", "collection_date"]})
        output["raw_area_unit"] = "m2"
    mapping.update({field: field for field in FEATURES if field in frame})
    for original, target in mapping.items():
        output[target] = frame[original]
    if source == "annonces":
        ids = frame.url.str.extract(r"-(\d+)-\d+\.html$")[0]
        mask = output.source.eq("annonces_lkeria") & ids.notna()
        output.loc[mask,"listing_id"] = ids[mask]
    for column in ["raw_price", "raw_area", "wilaya_code_raw", *FEATURES]:
        output[column] = pd.to_numeric(output[column], errors="coerce").replace([np.inf, -np.inf], np.nan)
    currency = output.raw_currency.astype("string").str.upper().str.strip()
    output.loc[currency.isin(["DA", "DZD"]), "price_dzd"] = output.raw_price
    output.loc[currency.isin(["CENTIME", "CENTIMES"]), "price_dzd"] = output.raw_price / 100
    output["surface_m2"] = output.raw_area.where(output.raw_area_unit.eq("m2"))
    output["property_type"] = output.property_type_raw.map(normalize).map(TYPES)
    # Preserve the original code as a source-specific category; meanings are undocumented.
    if source == "house_prices":
        output["property_type"] = output.property_type_raw.map({"0": "house_code_0", "1": "house_code_1", "2": "house_code_2"})
    output["condition"] = output.condition_raw.map(normalize).map(CONDITIONS)
    output["transaction_type"] = output.transaction_type.map(normalize).map({"sale": "sale", "vente": "sale", "rental": "rental", "location": "rental"}).fillna("unknown")
    output["price_basis"] = output.raw_price_unit.map(normalize).map({"m2": "per_m2", "mois": "per_month", "jour": "per_day", "nuit": "per_night", "an": "per_year", "semaine": "per_week"})
    # A sale card without a unit suffix is interpreted as a total asking price.
    output.loc[output.transaction_type.eq("sale") & output.raw_price_unit.isna(), "price_basis"] = "total_sale"
    for col in ["publication_date", "last_updated_date", "collection_date"]:
        output[col] = pd.to_datetime(output[col], errors="coerce", utc=True, format="mixed")
    numeric = ["raw_price", "raw_area", "price_dzd", "surface_m2", "wilaya_code_raw", *FEATURES]
    for col in numeric:
        output[col] = pd.to_numeric(output[col], errors="coerce").astype("Float64")
    for col in set(FIELDS) - set(numeric) - {"source_row", "publication_date", "last_updated_date", "collection_date"}:
        output[col] = output[col].astype("string")
    return output
