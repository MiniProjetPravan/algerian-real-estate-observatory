"""Actual MySQL model validation and source-specific API tests."""
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest

from app import create_app
from acquisition.common import ROOT
from ml.prepare_data import BASE, TARGET, prepare, retrieve, related_groups
from ml.run_training import run
from ml.train import MODELS, split
from ml.evaluate import metrics
from ml.predict import validate


@pytest.fixture(scope="module")
def actual():
    return retrieve()


@pytest.fixture(scope="module")
def prepared(actual):
    return prepare(actual)


def test_actual_mysql_eligibility_and_reproducibility(prepared):
    eligible, audit = prepared
    assert audit["mysql_rows"] >= 20393
    assert audit["eligible_rows"] == 10000
    assert audit["eligible_by_source"] == {"house_prices": 10000}
    assert audit["separate_verified_sale_candidates"] > 5000
    assert set(eligible.type_code) == {"house_code_0","house_code_1","house_code_2"}
    assert eligible.commune_id.isna().all()
    metadata = json.loads((ROOT/"results/ml_metrics.json").read_text(encoding="utf-8"))
    assert metadata["audit"] == audit
    assert metadata["training_id"] == hashlib.sha256(eligible.to_csv(index=False).encode("utf-8")).hexdigest()
    a,b = split(eligible)
    c,d = split(eligible)
    assert a.index.equals(c.index) and b.index.equals(d.index)
    assert set(a.group).isdisjoint(b.group)
    assert len(a)==metadata["training_rows"] and len(b)==metadata["testing_rows"]
    assert metadata["status"] == "ready"


def test_actual_api_validation_and_predictions(prepared):
    training, testing = split(prepared[0])
    meta = json.loads((ROOT/"results/ml_metrics.json").read_text(encoding="utf-8"))
    pipeline = joblib.load(ROOT/"models/price_model.joblib")["model"]
    selected = meta["selected_model"]
    test_metrics = metrics(testing[TARGET], pipeline.predict(testing[meta["features"]]))
    assert test_metrics == pytest.approx(meta["models"][selected]["test"])
    row = training.iloc[0]
    payload = {key: row[key].item() if isinstance(row[key],np.generic) else row[key] for key in meta["features"]}
    expected = pipeline.predict(validate(payload, meta))[0]
    with create_app({"TESTING": True}).test_client() as client:
        for url in ["/api/model/metrics","/api/model/features","/api/model/importance"]:
            assert client.get(url+"?scope=original").json["data"]["status"] == "ready"
        response = client.post("/api/predict?scope=original", json=payload)
        assert response.status_code == 200
        assert response.json["data"]["estimated_price_dzd"] == pytest.approx(expected)
        assert response.json["data"]["estimated_price_per_m2_dzd"] == pytest.approx(expected/payload["surface_m2"])
        assert client.post("/api/predict?scope=original", json={key:payload[key] for key in BASE}).status_code == 200
        for patch, code in [
            ({"surface_m2":0},"invalid_input"), ({"surface_m2":1000},"outside_distribution"),
            ({"surface_m2":True},"invalid_input"), ({"type_code":"land"},"unsupported_category"),
            ({"wilaya_id":"unknown"},"outside_distribution"), ({"price_dzd":100},"invalid_input"),
            ({"rooms":5.5},"invalid_input"), ({"surface_m2":10**400},"invalid_input"), ({"wilaya_id":None},"invalid_input"),
        ]:
            reply = client.post("/api/predict?scope=original", json={**payload,**patch})
            assert reply.status_code == 400 and reply.json["error"]["code"] == code
        assert client.post("/api/predict?scope=original",json={}).status_code == 400
        assert client.post("/api/predict?scope=original",data="bad").status_code == 400


def test_near_duplicate_grouping(prepared):
    rows = prepared[0]
    example = pd.concat([rows.iloc[[0]]]*3,ignore_index=True)
    example["surface_m2"] = [100,104,108]
    assert related_groups(example).nunique() == 1


def test_four_model_reproduction_small_actual_subset(actual,tmp_path):
    # Real data only; isolated reduced sample for a quick deterministic training check.
    source = actual[actual.source_code.eq("house_prices")].sample(100, random_state=42)
    first=run(source,tmp_path/"first",tmp_path/"models")
    second=run(source,tmp_path/"second",tmp_path/"models2")
    assert first["status"]==second["status"]=="ready"
    assert first["selected_model"]==second["selected_model"]
    assert TARGET not in first["features"] and "price_per_m2_dzd" not in first["features"]
    for name in MODELS:
        assert first["models"][name]["test"]==second["models"][name]["test"]
        assert first["models"][name]["cv_mae"]==second["models"][name]["cv_mae"]


def test_expanded_sale_model_actual_test_and_api(actual):
    eligible,audit=prepare(actual,"sale")
    metadata=json.loads((ROOT/"results/ml_metrics_sale.json").read_text(encoding="utf-8"))
    assert audit==metadata["audit"] and audit["eligible_rows"]>5000
    training,testing=split(eligible)
    assert set(training.group).isdisjoint(testing.group)
    pipeline=joblib.load(ROOT/"models/price_model_sale.joblib")["model"]
    assert metrics(testing[TARGET],pipeline.predict(testing[metadata["features"]]))==pytest.approx(metadata["models"][metadata["selected_model"]]["test"])
    row=training.iloc[0]
    payload={key:row[key].item() if isinstance(row[key],np.generic) else row[key] for key in metadata["features"] if pd.notna(row[key])}
    expected=pipeline.predict(validate(payload,metadata))[0]
    with create_app({"TESTING":True}).test_client() as client:
        assert client.get("/api/model/metrics").json["data"]["scope"]=="sale"
        result=client.post("/api/predict",json=payload)
        assert result.status_code==200
        assert result.json["data"]["estimated_price_dzd"]==pytest.approx(expected)
