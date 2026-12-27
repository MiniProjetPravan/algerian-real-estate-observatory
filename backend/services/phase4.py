"""Precomputed Phase 4 artifacts and bounded, filtered descriptive correlations."""

import json

import pandas as pd
from flask import current_app

from analysis.correlation import correlations
from analysis.descriptive_statistics import populations
from backend.utils.filters import where
from backend.utils.responses import ApiError
from .db import cursor

ARTIFACTS = {"statistics.json", "hypotheses.json", "verification.json", "active_hypotheses.json"}
FIGURES = ("histogrammes.png", "comparaisons.png", "couverture.png", "regressions.png", "correlations.png", "hypothesis_H1.png", "hypothesis_H2.png", "hypothesis_H3.png")
POPULATIONS = {"sale_total", "sale_per_m2", "sale_advertised_rate", "sale_land_rate", "rent_monthly", "rent_per_m2_month", "supplied_unknown_basis", "supplied_ratio", "real_estate_raw"}
POPULATION_PREDICATES = {
    "sale_total": "p.transaction_type='sale' AND p.price_basis='total_sale'",
    "sale_per_m2": "p.transaction_type='sale'",
    "sale_advertised_rate": "p.transaction_type='sale' AND p.price_basis='per_m2'",
    "sale_land_rate": "p.transaction_type='sale' AND p.type_code='land' AND p.price_basis='per_m2'",
    "rent_monthly": "p.transaction_type='rental' AND p.price_basis='per_month'",
    "rent_per_m2_month": "p.transaction_type='rental'",
    "supplied_unknown_basis": "p.source_code='house_prices'",
    "supplied_ratio": "p.source_code='house_prices'",
    "real_estate_raw": "p.source_code='real_estate'",
}
NUMERIC_COLUMNS = ["raw_price", "raw_area", "price_dzd", "price_per_m2_dzd", "monthly_rent_per_m2_dzd", "surface_m2", "rooms", "bathrooms",
                   "floor", "building_age_years", "condition_score", "location_tier", "has_legal_deed", "distance_to_center_km", "has_parking", "has_elevator"]
CORRELATION_COLUMNS = ["source_code", "transaction_type", "price_basis", "type_code", *NUMERIC_COLUMNS]


def artifact(name):
    if name not in ARTIFACTS:
        raise ValueError("Unrecognized analysis artifact")
    try:
        with (current_app.config["RESULTS_DIR"] / name).open(encoding="utf-8") as stream:
            return json.load(stream)
    except (OSError, ValueError) as exc:
        current_app.logger.warning("Phase 4 artifact unavailable: %s", name)
        raise ApiError(503, "analysis_unavailable", "The Phase 4 analysis snapshot is unavailable.") from exc


def correlation_results(filters, population=None):
    if not filters:
        statistics = artifact("statistics.json")
        results = statistics["correlations"]
        names = [population] if population is not None else sorted(POPULATIONS)
        return {"correlations": {name: results[name] for name in names},
                "population_counts": {name: {"rows": statistics["populations"][name]["quality"]["rows"],
                                             "valid_prices": statistics["populations"][name]["price"]["n"]} for name in names}}, "precomputed"

    predicate, params = where(filters)
    # Limit the selected sources and columns before using the Phase 4 population/correlation functions.
    source_predicate = POPULATION_PREDICATES.get(population, "1=1")
    maximum = current_app.config["API_CORRELATION_LIMIT"]
    columns = ", ".join(f"p.{column}" for column in CORRELATION_COLUMNS)
    with cursor() as db:
        db.execute(f"SELECT {columns} FROM properties p WHERE ({predicate}) AND {source_predicate} ORDER BY p.record_id LIMIT %s", (*params, maximum + 1))
        records = db.fetchall()
    if len(records) > maximum:
        raise ApiError(400, "correlation_limit", f"The filtered correlation sample exceeds {maximum} records; narrow the filters.")
    frame = pd.DataFrame.from_records(records, columns=CORRELATION_COLUMNS)
    for name in NUMERIC_COLUMNS:
        frame[name] = pd.to_numeric(frame[name], errors="coerce")
    frame["supplied_ratio"] = (frame.price_dzd / frame.surface_m2).where(frame.source_code.eq("house_prices") & frame.surface_m2.gt(0))
    cohorts = populations(frame)
    names = [population] if population is not None else sorted(cohorts)
    return {"correlations": {name: correlations(*cohorts[name]) for name in names},
            "population_counts": {name: {"rows": len(cohorts[name][0]), "valid_prices": int(cohorts[name][0][cohorts[name][1]].notna().sum())} for name in names}}, "dynamic"
