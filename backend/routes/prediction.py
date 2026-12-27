"""Phase 7 REST interfaces; metadata remains available when training is blocked."""
import json
from pathlib import Path

from flask import Blueprint, current_app, request

from backend.utils.responses import ApiError, response
from ml.predict import PredictionError, predict

bp = Blueprint("prediction", __name__, url_prefix="/api")


def scope_suffix():
    scope = request.args.get("scope","sale")
    if scope not in {"sale","original"} or set(request.args)-{"scope"}:
        raise ApiError(400,"invalid_input","Choisissez sale ou original.")
    return "_sale" if scope=="sale" else ""


def snapshot(name):
    try:
        return json.loads((current_app.config["RESULTS_DIR"] / name.replace(".json",scope_suffix()+".json")).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ApiError(503, "model_unavailable", "Résultats indisponibles. Exécutez python -m ml.run_training.") from exc


@bp.get("/model/metrics")
def metrics():
    return response(snapshot("ml_metrics.json"))


@bp.get("/model/features")
def features():
    meta = snapshot("ml_metrics.json")
    return response({key: meta[key] for key in ("status", "features", "domain", "limitations", "scope")})


@bp.get("/model/importance")
def importance():
    return response(snapshot("feature_importance.json"))


@bp.post("/predict")
def estimate():
    if not request.is_json:
        raise ApiError(400, "invalid_input", "Le corps doit être au format JSON.")
    try:
        result = predict(request.get_json(silent=True), snapshot("ml_metrics.json"),
                         Path(current_app.config["MODELS_DIR"]) / f"price_model{scope_suffix()}.joblib")
    except PredictionError as exc:
        raise ApiError(503 if exc.code == "model_unavailable" else 400, exc.code, str(exc)) from exc
    except (OSError, ValueError, KeyError) as exc:
        raise ApiError(503, "model_unavailable", "Le modèle local est indisponible. Relancez l’entraînement.") from exc
    return response(result)
