"""Validate request fields against the observed/training domain and predict."""
import math
from functools import lru_cache

import joblib
import numpy as np
import pandas as pd

from ml.prepare_data import BASE, CATEGORICAL, NUMERIC, OPTIONAL


class PredictionError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def validate(payload, metadata):
    if not isinstance(payload, dict):
        raise PredictionError("invalid_input", "Le corps JSON doit être un objet.")
    features = metadata["features"]
    if set(payload) - set(features):
        raise PredictionError("invalid_input", "Une caractéristique transmise n’est pas prise en charge.")
    for name in BASE:
        if name not in payload or payload[name] is None:
            raise PredictionError("invalid_input", f"Champ obligatoire : {name}.")
    if not isinstance(payload["type_code"], str) or payload["type_code"] not in metadata["domain"]["categories"].get("type_code",[]):
        raise PredictionError("unsupported_category", "Choisissez un type de bien pris en charge par le modèle sélectionné.")
    row = {}
    domain = metadata["domain"]
    for name in features:
        value = payload.get(name)
        if value is None and name in OPTIONAL:
            row[name] = np.nan
            continue
        if name in CATEGORICAL:
            if not isinstance(value, str) or value not in domain["categories"].get(name, []):
                raise PredictionError("outside_distribution", f"Valeur non observée pour {name}.")
        elif name in NUMERIC:
            if (isinstance(value, bool) or not isinstance(value, (int, float)) or abs(value) > 1e30 or not math.isfinite(value)
                    or (name == "surface_m2" and value <= 0)):
                raise PredictionError("invalid_input", f"Valeur numérique invalide : {name}.")
            if name not in {"surface_m2", "distance_to_center_km"} and int(value) != value:
                raise PredictionError("invalid_input", f"Une valeur entière est requise : {name}.")
            bounds = domain["ranges"].get(name)
            if bounds and not bounds["min"] <= value <= bounds["max"]:
                raise PredictionError("outside_distribution", f"{name} hors de la plage observée.")
        row[name] = value
    if not any(all(row[name] == location[name] for name in ("wilaya_id", "type_code", *(["commune_id"] if pd.notna(row.get("commune_id")) else [])))
               for location in domain["locations"]):
        raise PredictionError("outside_distribution", "Cette combinaison de commune et de type de bien est inconnue.")
    return pd.DataFrame([row], columns=features)


@lru_cache(maxsize=2)
def load_model(path, training_id):
    # Only load artifacts generated locally by this project's training command.
    bundle = joblib.load(path)
    if bundle["training_id"] != training_id:
        raise ValueError("Model and evaluation metadata differ")
    return bundle["model"]


def predict(payload, metadata, path):
    row = validate(payload, metadata)
    if metadata["status"] != "ready":
        raise PredictionError("model_unavailable", "Données insuffisantes pour entraîner et valider un modèle.")
    model = load_model(str(path), metadata["training_id"])
    total = float(model.predict(row)[0])
    if not math.isfinite(total) or total <= 0:
        raise PredictionError("outside_distribution", "Le modèle ne fournit pas une estimation positive pour cette entrée.")
    return {"estimated_price_dzd": total, "estimated_price_per_m2_dzd": total / float(row.surface_m2.iloc[0]),
            "model": metadata["selected_model"], "target_scope": metadata["audit"]["target_scope"], "warnings": metadata["limitations"]}
