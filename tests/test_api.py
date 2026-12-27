"""Integration tests: real local MySQL and audited Phase 4 artifacts."""

import csv
import io
import json
import math
from decimal import Decimal

import pymysql
import pytest

from acquisition.common import ROOT
from app import create_app
from backend.services import db, analytics
from database.connection import connection


@pytest.fixture(scope="module")
def flask_app():
    return create_app({"TESTING": True})


@pytest.fixture
def client(flask_app):
    return flask_app.test_client()


def sql(statement, params=()):
    with connection() as server, server.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute(statement, params)
        return list(cursor.fetchall())


def get(client, path, query=None):
    resp = client.get(path, query_string=query)
    assert resp.status_code == 200, (path, resp.status_code, resp.get_json())
    body = resp.get_json()
    assert set(body) == {"data", "meta", "error"}
    assert body["error"] is None and isinstance(body["meta"]["filters"], dict)
    assert resp.headers["Cache-Control"] == "no-store"
    return body


def error(client, path, status, code, query=None):
    resp = client.get(path, query_string=query)
    assert resp.status_code == status, (path, resp.status_code, resp.get_json())
    body = resp.get_json()
    assert body["data"] is None and body["error"]["code"] == code
    assert body["error"]["message"] and isinstance(body["meta"]["filters"], dict)
    return body


def test_index_and_health(client):
    home = client.get("/")
    assert home.status_code == 200 and b'id="app"' in home.data
    assert get(client, "/api/health")["data"] == {"backend": "ok", "database": "ok"}


def test_vercel_startup_does_not_open_log_files(monkeypatch):
    import logging

    monkeypatch.setenv("VERCEL", "1")
    def read_only(*args, **kwargs):
        raise OSError("Read-only file system")
    monkeypatch.setattr(logging, "FileHandler", read_only)
    with create_app({"TESTING": True}).test_client() as client:
        assert client.get("/").status_code == 200
        assert client.get("/static/js/app.js").status_code == 200
        assert client.get("/api/hypotheses").status_code == 200


def test_properties_and_detail(client):
    body = get(client, "/api/properties", {"page": 1, "limit": 5})
    expected = sql("SELECT record_id FROM properties ORDER BY record_id LIMIT 5")
    total = sql("SELECT COUNT(*) AS n FROM properties")[0]["n"]
    assert [row["record_id"] for row in body["data"]] == [row["record_id"] for row in expected]
    assert body["meta"]["pagination"] == {"page": 1, "limit": 5, "total": total, "pages": math.ceil(total / 5), "has_next": True, "has_previous": False}
    selected = body["data"][0]
    detail = get(client, selected["detail_url"])["data"]
    raw = sql("SELECT record_id, raw_price, price_dzd, source_code, source_url, publication_date FROM properties WHERE record_id=%s", (selected["record_id"],))[0]
    assert detail["record_id"] == raw["record_id"]
    assert Decimal(detail["raw_price"]) == raw["raw_price"]
    assert detail["price_dzd"] == (float(raw["price_dzd"]) if raw["price_dzd"] is not None else None)
    assert detail["source_code"] == raw["source_code"] and detail["source_url"] == raw["source_url"]
    assert detail["publication_date"] is None and detail["price_placeholder"] is False


def test_reference_catalogs(client):
    wilayas = get(client, "/api/wilayas")
    assert len(wilayas["data"]) == sql("SELECT COUNT(*) AS n FROM wilayas")[0]["n"]
    alger = next(row for row in wilayas["data"] if row["name_en"] == "Alger")
    communes = get(client, "/api/communes", {"wilaya": "Alger"})
    assert len(communes["data"]) == alger["commune_count"] == sql("SELECT COUNT(*) AS n FROM communes WHERE wilaya_id=%s", (alger["wilaya_id"],))[0]["n"]
    assert all(row["wilaya_id"] == alger["wilaya_id"] for row in communes["data"])
    all_communes = get(client, "/api/communes")
    assert len(all_communes["data"]) == sql("SELECT COUNT(*) AS n FROM communes")[0]["n"]
    types = get(client, "/api/property-types")
    assert len(types["data"]) == sql("SELECT COUNT(*) AS n FROM property_types")[0]["n"]
    assert types["meta"]["unknown_count"] == sql("SELECT COUNT(*) AS n FROM properties WHERE type_code IS NULL")[0]["n"]
    assert any(row["label_fr"] == "Appartement" for row in types["data"])


def test_sources(client):
    rows = get(client, "/api/sources")["data"]
    data = {row["source_code"]: row for row in rows}
    expected = sql("SELECT source_code, COUNT(*) AS n FROM properties GROUP BY source_code")
    assert len(data) == sql("SELECT COUNT(*) AS n FROM data_sources")[0]["n"]
    assert all(data[row["source_code"]]["properties"] == row["n"] for row in expected)
    assert data["house_prices"]["property_collection_from"] is None
    assert data["open_admin_data"]["wilayas"] == sql("SELECT COUNT(*) AS n FROM wilayas")[0]["n"]
    assert data["lkeria"]["property_collection_to"].endswith("Z")


def test_combined_filters_and_aliases(client):
    filters = {"wilaya": "Alger", "commune": "Ain Benian", "property_type": "Villa", "transaction_type": "vente",
               "price_basis": "total_sale", "source": "lkeria", "min_price": "100000000", "max_price": "130000000",
               "min_surface": "300", "max_surface": "400", "rooms": "7", "condition": "unknown"}
    body = get(client, "/api/properties", filters)
    expected = sql("""SELECT record_id FROM property_details WHERE wilaya_name='Alger' AND commune_name='Ain Benian'
                    AND type_code='villa' AND transaction_type='sale' AND price_basis='total_sale' AND source_code='lkeria'
                    AND price_dzd BETWEEN 100000000 AND 130000000 AND surface_m2 BETWEEN 300 AND 400 AND rooms=7 AND property_condition IS NULL""")
    assert expected and {row["record_id"] for row in body["data"]} == {row["record_id"] for row in expected}
    assert body["meta"]["filters"]["transaction_type"] == "sale" and body["meta"]["filters"]["property_type"] == "villa"
    row = body["data"][0]
    assert row["wilaya_name"] == "Alger" and row["commune_name"] == "Ain Benian" and row["rooms"] == 7
    kpis = get(client, "/api/statistics", filters)
    assert kpis["meta"]["filters"] == body["meta"]["filters"]
    assert kpis["data"]["counts"]["observations"] == len(expected) == body["meta"]["pagination"]["total"]
    for endpoint, dimension in [("/api/analysis/geographic", {"level": "commune"}), ("/api/analysis/property-types", {}),
                                ("/api/analysis/characteristics", {"characteristic": "rooms"}), ("/api/analysis/surface", {})]:
        result = get(client, endpoint, {**filters, **dimension})
        assert result["meta"]["filters"] == body["meta"]["filters"]
        assert sum(group["counts"]["observations"] for group in result["data"]["groups"]) == len(expected)
    map_body = get(client, "/api/map", {**filters, "level": "commune"})
    assert sum(group["counts"]["observations"] for group in map_body["data"]["locations"]) + map_body["data"]["unmapped_observations"] == len(expected)


def test_pagination_and_sorting(client):
    parameters = {"source": "house_prices", "limit": 7, "sort": "price", "order": "asc"}
    first = get(client, "/api/properties", {**parameters, "page": 1})
    second = get(client, "/api/properties", {**parameters, "page": 2})
    expected = sql("SELECT record_id FROM properties WHERE source_code='house_prices' ORDER BY price_dzd IS NULL, price_dzd ASC, record_id ASC LIMIT 14")
    actual = [row["record_id"] for row in first["data"] + second["data"]]
    assert actual == [row["record_id"] for row in expected] and len(set(actual)) == 14
    sales = get(client, "/api/properties", {"transaction_type": "sale", "sort": "price", "order": "desc", "limit": 100})["data"]
    prices = [row["price_dzd"] for row in sales]
    non_null = [value for value in prices if value is not None]
    assert non_null == sorted(non_null, reverse=True) and prices == non_null + [None] * (len(prices) - len(non_null))
    beyond = get(client, "/api/properties", {"transaction_type": "sale", "page": 999})
    assert beyond["data"] == [] and not beyond["meta"]["pagination"]["has_next"] and beyond["meta"]["pagination"]["total"] > 0


@pytest.mark.parametrize("path,query", [
    ("/api/properties", {"limit": 0}), ("/api/properties", {"limit": 101}), ("/api/properties", {"page": "abc"}),
    ("/api/properties", {"page": -1}), ("/api/properties", {"sort": "price_dzd; DROP TABLE properties"}),
    ("/api/properties", {"order": "random"}), ("/api/properties", {"min_price": "NaN"}),
    ("/api/properties", {"max_price": "Infinity"}), ("/api/properties", {"min_surface": "-1"}),
    ("/api/properties", {"min_price": "10", "max_price": "5"}), ("/api/statistics", {"min_surface": "90", "max_surface": "80"}),
    ("/api/properties", {"rooms": "3.4"}), ("/api/properties", {"publication_from": "2026-02-30"}),
    ("/api/properties", {"publication_from": "2026-12-31", "publication_to": "2026-01-01"}),
    ("/api/properties", {"transaction_type": "other"}), ("/api/properties", {"price_basis": "total_unknown"}),
    ("/api/properties", [("page", "1"), ("page", "2")]), ("/api/statistics", {"unexpected": "x"}),
    ("/api/analysis/geographic", {"level": "country"}), ("/api/map", {"level": "country"}),
    ("/api/analysis/surface", {"point_limit": "501"}), ("/api/analysis/characteristics", {"characteristic": "invalid"}),
    ("/api/analysis/correlations", {"population": "invalid"}), ("/api/hypotheses", {"wilaya": "Alger"}),
    ("/api/analysis/summary", {"transaction_type": "sale"}), ("/api/communes", {"min_price": "100"}),
    ("/api/properties", {"wilaya": " "}), ("/api/properties", {"min_price": "100.1234567"}),
])
def test_invalid_parameters(client, path, query):
    error(client, path, 400, "invalid_parameter", query)


def test_injection_missing_and_method(client):
    before = sql("SELECT COUNT(*) AS n FROM properties")[0]["n"]
    result = get(client, "/api/properties", {"wilaya": "Alger' OR 1=1 --"})
    assert result["data"] == [] and result["meta"]["pagination"]["total"] == 0
    error(client, "/api/properties/no/such/record", 404, "not_found")
    error(client, "/api/nonexistent", 404, "not_found")
    error(client, "/api/analysis/figures/secret.png", 404, "not_found")
    resp = client.post("/api/properties")
    assert resp.status_code == 405 and "GET" in resp.headers["Allow"]
    assert sql("SELECT COUNT(*) AS n FROM properties")[0]["n"] == before


def test_empty_results_and_publication_dates(client):
    filters = {"wilaya": "NoSuchWilaya"}
    listing = get(client, "/api/properties", filters)
    assert listing["data"] == [] and listing["meta"]["pagination"]["pages"] == 0
    assert get(client, "/api/statistics", filters)["data"]["counts"]["observations"] == 0
    for endpoint in ["/api/analysis/geographic", "/api/analysis/property-types", "/api/analysis/characteristics", "/api/analysis/surface"]:
        assert get(client, endpoint, filters)["data"]["groups"] == []
    result = get(client, "/api/map", filters)["data"]
    assert result["locations"] == [] and result["unmapped_observations"] == 0
    correlations = get(client, "/api/analysis/correlations", filters)
    assert correlations["meta"]["mode"] == "dynamic"
    assert all(value == {"spearman": {}, "pair_counts": {}} for value in correlations["data"]["correlations"].values())
    date_filters = {"publication_from": "2026-01-01", "publication_to": "2026-12-31"}
    expected = sql("SELECT COUNT(*) AS n FROM properties WHERE publication_date >= '2026-01-01' AND publication_date < '2027-01-01'")[0]["n"]
    assert get(client, "/api/properties", date_filters)["meta"]["pagination"]["total"] == expected


def test_statistics_match_audited_phase4(client):
    phase4 = json.loads((ROOT / "results" / "statistics.json").read_text(encoding="utf-8"))
    data = get(client, "/api/statistics")["data"]
    assert data["counts"]["observations"] == phase4["total_records"]
    assert data["counts"]["sales"] == phase4["transactions"]["sale"]
    assert data["counts"]["rentals"] == phase4["transactions"]["rental"]
    assert data["counts"]["supplied_dzd_count"] == 10000 and data["counts"]["raw_source_count"] == 9863
    matching = {("sale", "total_sale", "advertised_dzd"): "sale_total", ("sale", "per_m2", "advertised_dzd"): "sale_advertised_rate",
                ("rental", "per_month", "advertised_dzd"): "rent_monthly", ("sale", "per_m2", "sale_dzd_per_m2"): "sale_per_m2",
                ("rental", "per_m2_month", "rent_dzd_per_m2_month"): "rent_per_m2_month",
                ("unknown","unknown","supplied_dzd"): "supplied_unknown_basis", ("unknown","unknown","supplied_ratio"): "supplied_ratio",
                ("unknown","unknown","raw_source_amount"): "real_estate_raw"}
    assert len(data["prices"]) == len(matching)
    for row in data["prices"]:
        cohort = phase4["populations"][matching[(row["transaction_type"], row["basis"], row["metric"])]]
        actual = cohort["price"]
        assert row["observations"] == actual["n"]
        for api_field, metric in [("mean_dzd", "mean"), ("median_dzd", "median"), ("std_dzd", "std"), ("q1_dzd", "q1"), ("q3_dzd", "q3"), ("min_dzd", "min"), ("max_dzd", "max")]:
            assert row[api_field] == pytest.approx(actual[metric], rel=1e-10, abs=1e-6)
    unknown = get(client, "/api/statistics", {"transaction_type": "unknown"})["data"]
    assert unknown["counts"]["observations"] == phase4["transactions"]["unknown"]
    assert {row["metric"] for row in unknown["prices"]} == {"supplied_dzd","supplied_ratio","raw_source_amount"} and unknown["counts"]["known_prices"] == 10000


def test_dynamic_aggregates_and_map(client):
    filters = {"transaction_type": "sale"}
    total = get(client, "/api/properties", filters)["meta"]["pagination"]["total"]
    for path, extra in [("/api/analysis/geographic", {"level": "wilaya"}), ("/api/analysis/geographic", {"level": "commune"}),
                        ("/api/analysis/property-types", {}), ("/api/analysis/characteristics", {"characteristic": "condition"}),
                        ("/api/analysis/surface", {"point_limit": 2})]:
        result = get(client, path, {**filters, **extra})
        assert sum(row["counts"]["observations"] for row in result["data"]["groups"]) == total
    assert result["meta"]["points"]["truncated"] and len(result["data"]["points"]) == 2
    for level in ["wilaya", "commune"]:
        map_data = get(client, "/api/map", {**filters, "level": level})["data"]
        assert sum(row["counts"]["observations"] for row in map_data["locations"]) + map_data["unmapped_observations"] == total
        table, key = ("wilayas", "wilaya_id") if level == "wilaya" else ("communes", "commune_id")
        for row in map_data["locations"]:
            expected = sql(f"SELECT latitude, longitude FROM {table} WHERE {key}=%s", (row["id"],))[0]
            assert row["latitude"] == float(expected["latitude"]) and row["longitude"] == float(expected["longitude"])
    unfiltered = get(client, "/api/map")["data"]
    assert unfiltered["unmapped_observations"] == sql("SELECT COUNT(*) AS n FROM properties WHERE wilaya_id IS NULL")[0]["n"]


def test_precomputed_and_dynamic_analysis(client):
    stats = json.loads((ROOT / "results" / "statistics.json").read_text(encoding="utf-8"))
    hypotheses = json.loads((ROOT / "results" / "active_hypotheses.json").read_text(encoding="utf-8"))
    hyp = get(client, "/api/hypotheses")
    assert hyp["data"] == hypotheses and hyp["meta"]["mode"] == "precomputed"
    assert [test["id"] for test in hypotheses["tests"]] == ["H1", "H2", "H3"]
    assert [test["population"] for test in hypotheses["tests"]] == ["sale_total", "sale_land_rate", "sale_total"]
    summary = get(client, "/api/analysis/summary")
    assert summary["data"]["statistics"] == stats and summary["meta"]["mode"] == "precomputed"
    assert len(summary["data"]["figures"]) == 8
    png = client.get(summary["data"]["figures"][0]["url"])
    assert png.status_code == 200 and png.mimetype == "image/png" and png.data.startswith(b"\x89PNG")
    correlations = get(client, "/api/analysis/correlations")
    assert correlations["data"]["correlations"] == stats["correlations"] and correlations["meta"]["mode"] == "precomputed"
    dynamic = get(client, "/api/analysis/correlations", {"transaction_type": "rental", "population": "rent_monthly"})
    assert dynamic["meta"]["mode"] == "dynamic"
    assert dynamic["data"]["correlations"]["rent_monthly"] == stats["correlations"]["rent_monthly"]
    assert dynamic["data"]["population_counts"]["rent_monthly"]["rows"] == stats["populations"]["rent_monthly"]["quality"]["rows"]
    constrained = get(client, "/api/analysis/correlations", {"transaction_type": "sale", "population": "rent_monthly"})
    assert constrained["data"]["population_counts"]["rent_monthly"]["rows"] == 0
    assert constrained["data"]["correlations"]["rent_monthly"] == {"spearman": {}, "pair_counts": {}}
    singleton = get(client, "/api/analysis/correlations", {"transaction_type":"sale","source":"lkeria","commune":"Ain Benian","property_type":"villa","population":"sale_total"})
    assert singleton["data"]["population_counts"]["sale_total"]["rows"] == 1
    assert singleton["data"]["correlations"]["sale_total"] == {"spearman": {}, "pair_counts": {}}


def test_connection_and_internal_failure(client, monkeypatch):
    def unavailable():
        raise pymysql.OperationalError(2003, "Sensitive internal connection detail")
    monkeypatch.setattr(db, "connection", unavailable)
    for path in ["/api/health", "/api/properties", "/api/statistics"]:
        body = error(client, path, 503, "database_unavailable")
        assert "Sensitive" not in json.dumps(body)
    # Cached hypotheses remain available even while MySQL is unavailable.
    assert get(client, "/api/hypotheses")["meta"]["mode"] == "precomputed"
    def unexpected(_):
        raise RuntimeError("Private internal implementation detail")
    monkeypatch.setattr(analytics, "statistics", unexpected)
    body = error(client, "/api/statistics", 500, "internal_error")
    assert "Private" not in json.dumps(body)


def test_dynamic_correlation_limit(flask_app, client, monkeypatch):
    monkeypatch.setitem(flask_app.config, "API_CORRELATION_LIMIT", 2)
    error(client, "/api/analysis/correlations", 400, "correlation_limit", {"source": "house_prices"})
    monkeypatch.setitem(flask_app.config, "API_CORRELATION_LIMIT", 3)
    selected = get(client, "/api/analysis/correlations", {"source":"lkeria","commune":"Ain Benian","population":"sale_total"})
    assert selected["data"]["population_counts"]["sale_total"]["rows"] == 1


def test_missing_snapshot(flask_app, client, monkeypatch, tmp_path):
    monkeypatch.setitem(flask_app.config, "RESULTS_DIR", tmp_path)
    error(client, "/api/hypotheses", 503, "analysis_unavailable")


def test_dashboard_surface_and_histogram(client):
    data = get(client, "/api/statistics", {"source": "lkeria"})["data"]
    SQL = sql("SELECT COUNT(surface_m2) AS n, AVG(surface_m2) AS avg_area FROM properties WHERE source_code='lkeria'")[0]
    assert data["surface"]["observations"] == SQL["n"]
    assert data["surface"]["mean_m2"] == pytest.approx(float(SQL["avg_area"]))
    for metric in data["prices"]:
        bins = [row for row in data["histogram"] if all(row[key] == metric[key] for key in ("transaction_type", "basis", "metric"))]
        assert sum(row["observations"] for row in bins) == metric["observations"]
        assert all(row["lower_dzd"] < row["upper_dzd"] for row in bins)
    empty = get(client, "/api/statistics", {"wilaya": "NoSuchWilaya"})["data"]
    assert empty["surface"] == {"observations": 0, "mean_m2": None} and empty["histogram"] == []


def test_dashboard_search_and_csv_export(client):
    filters = {"source": "lkeria", "transaction_type": "sale", "q": "Ain Benian", "sort": "price", "order": "desc"}
    listings = get(client, "/api/properties", filters)
    expected = sql("SELECT record_id FROM property_details WHERE source_code='lkeria' AND transaction_type='sale' AND commune_name='Ain Benian'")
    assert expected and [row["record_id"] for row in listings["data"]] == [row["record_id"] for row in expected]
    exported = client.get("/api/properties/export.csv", query_string=filters)
    assert exported.status_code == 200 and exported.mimetype == "text/csv"
    rows = list(csv.DictReader(io.StringIO(exported.data.decode("utf-8-sig"))))
    assert [row["record_id"] for row in rows] == [row["record_id"] for row in expected]
    # Export the full filtered result, not just the five-row page shown in the explorer.
    full = client.get("/api/properties/export.csv", query_string={"source":"lkeria", "transaction_type":"sale"})
    assert len(list(csv.DictReader(io.StringIO(full.data.decode("utf-8-sig"))))) == sql("SELECT COUNT(*) AS n FROM properties WHERE source_code='lkeria' AND transaction_type='sale'")[0]["n"]
    no_match = client.get("/api/properties/export.csv", query_string={"q":"' OR 1=1 --"})
    assert no_match.status_code == 200 and list(csv.DictReader(io.StringIO(no_match.data.decode("utf-8-sig")))) == []


def test_expansion_context_and_lineage(client):
    context=get(client,"/api/context")["data"]
    assert len(context["population"])==48 and len(context["communes"])==115 and len(context["economy"])==48
    linked=get(client,"/api/properties",{"source":"annonces_kaggle"})
    assert linked["meta"]["pagination"]["total"]==6683
    row=linked["data"][0]
    assert row["transaction_type"]=="sale" and row["price_dzd"]>0
    detail=get(client,row["detail_url"])["data"]
    assert any(link["source_code"]=="annonces_kaggle" for link in detail["source_links"])

def test_active_hypotheses_against_mysql(client):
    from collections import defaultdict
    from scipy.stats import kruskal, spearmanr

    rows = sql("""SELECT wilaya_name, type_code, surface_m2, price_dzd
                  FROM property_details WHERE transaction_type='sale'
                  AND price_basis='total_sale' AND price_dzd>0""")
    tests = {test["id"]: test for test in get(client, "/api/hypotheses")["data"]["tests"]}
    for key, dimension in [("H1", "wilaya_name"), ("H3", "type_code")]:
        groups = defaultdict(list)
        for row in rows:
            if row[dimension]:
                groups[row[dimension]].append(float(row["price_dzd"]))
        eligible = {name: values for name, values in groups.items() if len(values) >= 10}
        statistic, p = kruskal(*eligible.values())
        assert tests[key]["groups"] == {name: len(values) for name, values in eligible.items()}
        assert tests[key]["statistic"] == pytest.approx(statistic)
        assert tests[key]["p_value"] == pytest.approx(p, abs=0)
        assert tests[key]["effect"] == pytest.approx(max(0, (statistic-len(eligible)+1)/(tests[key]["n"]-len(eligible))))
    land_rows = sql("""SELECT surface_m2, price_dzd FROM property_details
                       WHERE transaction_type='sale' AND price_basis='per_m2' AND type_code='land'
                       AND surface_m2 IS NOT NULL AND price_dzd IS NOT NULL""")
    pairs = [(float(row["surface_m2"]),float(row["price_dzd"])) for row in land_rows]
    rho, p = spearmanr(*zip(*pairs))
    assert tests["H2"]["n"] == len(pairs)
    assert tests["H2"]["rho"] == pytest.approx(rho)
    assert tests["H2"]["p_value"] == pytest.approx(p, abs=0)
    assert tests["H2"]["historical_id"] == "H1-alt"
    historical = next(test for test in json.loads((ROOT / "results/hypotheses.json").read_text(encoding="utf-8"))["tests"] if test["id"] == "H1-alt")
    assert tests["H2"]["p_value"] == pytest.approx(historical["p_value"])
    assert tests["H2"]["historical_p_holm"] == pytest.approx(historical["p_holm"])
    assert tests["H2"]["p_holm"] == pytest.approx(p)
    assert tests["H2"]["decision"] == "H0 non rejetée"
    assert tests["H1"]["decision"] == tests["H3"]["decision"] == "H0 rejetée"
    assert sql("SELECT COUNT(*) AS n FROM properties WHERE type_code='land'")[0]["n"] == 2105
