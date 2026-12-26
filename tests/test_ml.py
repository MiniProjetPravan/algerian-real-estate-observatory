"""Actual MySQL feasibility, plus explicitly artificial isolated plumbing checks."""
import json

import joblib
import numpy as np
import pandas as pd
import pytest

from app import create_app
from ml.prepare_data import BASE, TARGET, prepare, retrieve, related_groups
from ml.run_training import run
from ml.train import MODELS, split
from ml.predict import validate


@pytest.fixture(scope="module")
def actual():
    return retrieve()


def test_actual_mysql_eligibility_and_reproducibility(actual, tmp_path):
    eligible, audit = prepare(actual)
    assert audit["mysql_rows"] == 19885
    assert audit["eligible_rows"] == 2
    assert audit["independent_groups"] == 2
    assert set(eligible.type_code) == {"villa", "duplex"}
    assert set(eligible[TARGET]) == {85000000, 120000000}
    assert split(eligible) is None
    first = run(actual, tmp_path / "first", tmp_path / "models")
    second = run(actual, tmp_path / "second", tmp_path / "models")
    assert first["training_id"] == second["training_id"]
    assert first["audit"] == second["audit"]
    assert first["status"] == "insufficient_data"
    assert all(value is None for value in first["models"].values())
    assert first["training_rows"] == first["testing_rows"] == 0
    assert not (tmp_path / "models" / "price_model.joblib").exists()
    assert (tmp_path / "first" / "figures" / "ml_eligibility.png").is_file()


def test_actual_api_validation_and_unavailable():
    with create_app({"TESTING": True}).test_client() as client:
        metrics = client.get("/api/model/metrics").json["data"]
        features = client.get("/api/model/features").json["data"]
        importance = client.get("/api/model/importance").json["data"]
        assert metrics["status"] == features["status"] == importance["status"] == "insufficient_data"
        assert importance["features"] == []
        payload = {"wilaya_id":"DZ016", "commune_id":"DZ016_cheraga_ain-benian",
                   "type_code":"villa", "surface_m2":340, "rooms":7}
        response = client.post("/api/predict", json=payload)
        assert response.status_code == 503 and response.json["error"]["code"] == "model_unavailable"
        for patch, code in [
            ({"surface_m2": 0}, "invalid_input"), ({"surface_m2": 1000}, "outside_distribution"),
            ({"surface_m2": True}, "invalid_input"), ({"type_code":"land"}, "unsupported_category"),
            ({"commune_id":"unknown"}, "outside_distribution"), ({"type_code":"duplex"}, "outside_distribution"),
            ({"price_dzd":100}, "invalid_input"), ({"rooms":5.5}, "invalid_input"),
            ({"surface_m2":10**400}, "invalid_input"), ({"wilaya_id":None}, "invalid_input"),
        ]:
            response = client.post("/api/predict", json={**payload, **patch})
            assert response.status_code == 400 and response.json["error"]["code"] == code
        assert client.post("/api/predict", json={}).status_code == 400
        assert client.post("/api/predict", data="bad").status_code == 400


def test_near_duplicate_grouping(actual):
    rows, _ = prepare(actual)
    example = pd.concat([rows.iloc[[0]]] * 3, ignore_index=True)
    example["surface_m2"] = [100, 104, 108]
    assert related_groups(example).nunique() == 1


@pytest.fixture(scope="module")
def mechanical_data(actual):
    """Toy records only for testing code execution, never project model/results."""
    base, _ = prepare(actual)
    template = base.iloc[0].to_dict()
    rows = []
    for i in range(60):
        row = dict(template)
        row.update(record_id=f"fixture-{i}", listing_id=f"fixture-{i}",
                   commune_id=f"fixture-commune-{i}", commune_name=f"Fixture {i}",
                   surface_m2=100+i*3, rooms=2+i%6, price_dzd=1000000+i*300000)
        rows.append(row)
    return pd.DataFrame(rows)


def test_training_serialization_and_api_on_isolated_fixture(mechanical_data, tmp_path):
    eligible, _ = prepare(mechanical_data)
    training, testing = split(eligible)
    assert set(training.group).isdisjoint(testing.group)
    assert len(training) + len(testing) == len(eligible)
    results, models = tmp_path / "results", tmp_path / "models"
    metadata = run(mechanical_data, results, models)
    assert metadata["status"] == "ready"
    assert set(metadata["features"]) <= set(BASE + ["rooms"])
    assert TARGET not in metadata["features"] and "price_per_m2_dzd" not in metadata["features"]
    assert set(metadata["models"]) == set(MODELS)
    assert all(np.isfinite(row["test"]["mae"]) for row in metadata["models"].values())
    repeated = run(mechanical_data, tmp_path / "repeat", tmp_path / "repeat_models")
    assert metadata["selected_model"] == repeated["selected_model"]
    for name in MODELS:
        assert metadata["models"][name]["test"] == repeated["models"][name]["test"]
        assert metadata["models"][name]["cv_mae"] == repeated["models"][name]["cv_mae"]
    fitted = joblib.load(models / "price_model.joblib")["model"]
    payload = {key: training.iloc[0][key] for key in metadata["features"]}
    payload = {key: value.item() if isinstance(value, np.generic) else value for key, value in payload.items()}
    expected = fitted.predict(validate(payload, metadata))[0]
    with create_app({"TESTING": True, "RESULTS_DIR":results, "MODELS_DIR":models}).test_client() as client:
        data = client.post("/api/predict", json=payload)
        assert data.status_code == 200
        output = data.json["data"]
        assert output["estimated_price_dzd"] == pytest.approx(expected)
        assert output["estimated_price_per_m2_dzd"] == pytest.approx(expected / payload["surface_m2"])
        missing = {key: value for key, value in payload.items() if key in BASE}
        assert client.post("/api/predict", json=missing).status_code == 200
    assert len(json.loads((results / "feature_importance.json").read_text())["features"]) == len(metadata["features"])
