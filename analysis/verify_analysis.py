"""Independently verify Phase 4 aggregate exports against the live MySQL snapshot."""

import argparse
import hashlib
import json
import math
import subprocess
import sys
from collections import Counter
from importlib.metadata import version

import numpy as np
import pandas as pd
import pymysql
from matplotlib.image import imread
from scipy.linalg import lstsq
from scipy.stats import permutation_test, rankdata, spearmanr, kruskal

from acquisition.common import ROOT
from database.connection import connection

# Independent SQL cohort definitions. No Phase 4 retrieval, test or regression helpers are imported.
COHORTS = {
    "sale_total": ("price_dzd", "transaction_type='sale' AND price_basis='total_sale'"),
    "sale_per_m2": ("price_per_m2_dzd", "transaction_type='sale'"),
    "sale_advertised_rate": ("price_dzd", "transaction_type='sale' AND price_basis='per_m2'"),
    "sale_land_rate": ("price_dzd", "transaction_type='sale' AND type_code='land' AND price_basis='per_m2'"),
    "rent_monthly": ("price_dzd", "transaction_type='rental' AND price_basis='per_month'"),
    "rent_per_m2_month": ("monthly_rent_per_m2_dzd", "transaction_type='rental'"),
    "supplied_unknown_basis": ("price_dzd", "source_code='house_prices'"),
    "supplied_ratio": ("supplied_ratio", "source_code='house_prices'"),
    "real_estate_raw": ("raw_price", "source_code='real_estate'"),
}
DIMENSIONS = ("wilaya_name", "commune_name", "type_code", "rooms", "condition_score", "location_tier", "has_legal_deed", "has_parking", "has_elevator", "price_type", "proximity_to_public_facilities")
NUMERIC_DIMENSIONS = {"rooms", "condition_score", "location_tier", "has_legal_deed", "has_parking", "has_elevator"}
FIGURES = ("comparaisons.png", "correlations.png", "couverture.png", "histogrammes.png", "regressions.png")
TEST_DESIGN = {
    "H1-alt": ("sale_land_rate", "surface_m2", "price_dzd", "two-sided"),
    "H2-vente": ("sale_total", "surface_m2", "price_dzd", "greater"),
    "H2-location": ("rent_monthly", "surface_m2", "price_dzd", "greater"),
    "H3-alt": ("rent_monthly", "rooms", "price_dzd", "two-sided"),
}


def fail_unless(condition, message):
    if not condition:
        raise AssertionError(message)


def close(actual, expected, label):
    if actual is None or expected is None:
        fail_unless(actual is None and expected is None, f"{label}: NULL mismatch")
    else:
        fail_unless(math.isclose(float(actual), float(expected), rel_tol=1e-10, abs_tol=1e-8), f"{label}: {actual} != {expected}")


def sample_summary(values):
    values = [float(value) for value in values if pd.notna(value)]
    if not values:
        return {"n": 0}
    sorted_values = sorted(values)
    mean = math.fsum(values) / len(values)
    def quantile(probability):
        position = (len(values) - 1) * probability
        lower, upper = math.floor(position), math.ceil(position)
        return sorted_values[lower] + (position - lower) * (sorted_values[upper] - sorted_values[lower])
    return {"n": len(values), "mean": mean,
            "std": math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (len(values) - 1)) if len(values) > 1 else None,
            "min": sorted_values[0], "q1": quantile(.25), "median": quantile(.5), "q3": quantile(.75), "max": sorted_values[-1]}


def verify_summary(actual, values, label):
    values = list(values)
    expected = sample_summary(values)
    expected["missing"] = len(values) - expected["n"]
    fail_unless(set(actual) == set(expected), f"{label}: summary fields differ")
    for key, value in expected.items():
        close(actual[key], value, f"{label}.{key}")


def verify_cohort(cursor, name, exported):
    metric, where = COHORTS[name]
    cursor.execute(f"SELECT *, price_dzd/surface_m2 AS supplied_ratio FROM property_details WHERE {where} ORDER BY record_id")
    rows = cursor.fetchall()
    frame = pd.DataFrame(rows)
    if metric == "supplied_ratio":
        frame[metric] = frame.price_dzd.astype(float)/frame.surface_m2.astype(float)
    verify_summary(exported["price"], (row[metric] for row in rows), f"{name}.price")
    verify_summary(exported["surface"], (row["surface_m2"] for row in rows), f"{name}.surface")
    expr = "price_dzd/surface_m2" if metric == "supplied_ratio" else metric
    cursor.execute(f"SELECT COUNT(*) AS total, COUNT({expr}) AS n, AVG({expr}) AS mean, STDDEV_SAMP({expr}) AS std, MIN({expr}) AS minimum, MAX({expr}) AS maximum FROM properties WHERE {where}")
    sql = cursor.fetchone()
    for field, key in [("n", "n"), ("mean", "mean"), ("std", "std"), ("minimum", "min"), ("maximum", "max")]:
        close(exported["price"].get(key), sql[field], f"{name}.SQL.{key}")
    fail_unless(sql["total"] == len(rows), f"{name}: source row count mismatch")
    expected_quality = {"rows": len(rows), "placeholders": sum(row["price_placeholder"] == 1 for row in rows),
                        "extreme_price_screen": sum(row[metric] is not None and row["extreme_price_screen"] == 1 for row in rows),
                        "price_outlier_unassessed": sum(row["price_outlier"] is None for row in rows),
                        "area_outlier_unassessed": sum(row["area_outlier"] is None for row in rows)}
    fail_unless(exported["quality"] == expected_quality, f"{name}: quality counts mismatch")
    for subset, prefix in [(rows, ""), ([row for row in rows if row[metric] is not None], "priced_")]:
        wilayas = {row["wilaya_name"] for row in subset if row["wilaya_name"] is not None}
        communes = {row["commune_name"] for row in subset if row["commune_name"] is not None}
        counts = Counter(row["wilaya_name"] if row["wilaya_name"] is not None else "non identifié" for row in subset)
        fail_unless(exported["coverage"][prefix + "wilayas"] == len(wilayas) and exported["coverage"][prefix + "communes"] == len(communes), f"{name}: coverage mismatch")
        fail_unless(exported["coverage"][prefix + "wilaya_counts"] == counts, f"{name}: wilaya distribution mismatch")
    for dimension in DIMENSIONS:
        groups = {}
        for row in rows:
            label = row[dimension]
            key = "non renseigné" if label is None else str(float(label)) if dimension in NUMERIC_DIMENSIONS else str(label)
            groups.setdefault(key, []).append(row[metric])
        actual = exported["group_summaries"][dimension]
        fail_unless(set(actual) == set(groups), f"{name}: {dimension} label mismatch")
        for label, values in groups.items():
            verify_summary(actual[label], values, f"{name}.{dimension}.{label}")
    return frame


def verify_correlations(frame, exported, name):
    metric = COHORTS[name][0]
    numerical = list(dict.fromkeys([metric, "surface_m2", "rooms", "bathrooms", "floor", "building_age_years", "condition_score", "location_tier", "has_legal_deed", "distance_to_center_km", "has_parking", "has_elevator"]))
    if name == "real_estate_raw":
        numerical.append("raw_area")
    expected_columns = {column for column in numerical if frame[column].nunique() > 1}
    fail_unless(set(exported["spearman"]) == set(exported["pair_counts"]) == expected_columns, f"{name}: missing or extra correlation variables")
    count = 0
    for x, columns in exported["spearman"].items():
        fail_unless(set(columns) == set(exported["pair_counts"][x]) == expected_columns, f"{name}: incomplete correlation matrix")
        for y, value in columns.items():
            pairs = frame[[x, y]].dropna() if x != y else frame[[x]].dropna()
            fail_unless(exported["pair_counts"][x][y] == len(pairs), f"{name}: pair counts mismatch")
            expected = None
            if len(pairs) >= 3 and pairs[x].nunique() > 1 and pairs[y].nunique() > 1:
                expected = 1.0 if x == y else float(spearmanr(pairs[x].astype(float), pairs[y].astype(float)).statistic)
            close(value, expected, f"{name}.rho.{x}.{y}")
            count += 1
    return count


def verify_permutation(frame, test, primary):
    pairs = frame[[test["x"], test["y"]]].dropna()
    fail_unless(primary["n"] == len(pairs), f"{test['id']}: n mismatch")
    if primary["status"] != "testé":
        fail_unless(len(pairs) < 3 or pairs.nunique().min() < 2, "Unexpected untestable population")
        return None
    x = pairs.iloc[:, 0].astype(float).to_numpy()
    y = pairs.iloc[:, 1].astype(float).to_numpy()
    effect = float(spearmanr(x, y).statistic)
    if len(pairs)>9:
        result=spearmanr(x,y,alternative=test["alternative"])
        close(primary["rho"],result.statistic,test["id"]+".rho")
        close(primary["p_value"],result.pvalue,test["id"]+".p")
        return {"n":len(pairs),"rho":float(result.statistic),"p_exact_scipy":float(result.pvalue),"method":"asymptotic"}
    # SciPy's exact pairings engine permutes one sample. Use absolute rank covariance for two-sided tests,
    # because the production method uses the absolute statistic rather than double the smaller tail.
    x_ranks, y_ranks = rankdata(x), rankdata(y)
    x_centered = x_ranks - np.mean(x_ranks)
    y_centered = y_ranks - np.mean(y_ranks)

    def statistic(permuted, axis=-1):
        covariance = np.sum(x_centered * permuted, axis=axis)
        return np.abs(covariance) if test["alternative"] == "two-sided" else covariance

    independent = permutation_test((y_centered,), statistic, permutation_type="pairings", vectorized=True,
                                   n_resamples=np.inf, alternative="greater", axis=-1)
    close(primary["rho"], effect, f"{test['id']}.rho")
    close(primary["p_value"], independent.pvalue, f"{test['id']}.p")
    fail_unless(primary["permutations"] == math.factorial(len(pairs)) == len(independent.null_distribution), "Permutation space mismatch")
    fail_unless(primary["extreme_permutations"] == int(np.count_nonzero(independent.null_distribution >= independent.statistic - 1e-12)), "Extreme permutation count mismatch")
    fail_unless(primary["ties_x"] == len(pairs) - len(set(x)) and primary["ties_y"] == len(pairs) - len(set(y)), "Tie count mismatch")
    return {"n": len(pairs), "rho": effect, "p_exact_scipy": float(independent.pvalue), "permutations": len(independent.null_distribution)}


def verify_regression(frame, metric, model, name):
    pairs = frame[["surface_m2", metric]].dropna().astype(float)
    pairs = pairs[(pairs > 0).all(axis=1)]
    if model is None:
        fail_unless(len(pairs) < 3 or pairs.surface_m2.nunique() < 2, f"{name}: missing fit")
        return None
    x, y = np.log(pairs.surface_m2.to_numpy()), np.log(pairs[metric].to_numpy())
    design = np.column_stack((np.ones(len(x)), x))
    coefficients = np.linalg.lstsq(design, y, rcond=None)[0]
    residual = y - design @ coefficients
    residual_sum = residual @ residual
    centered = y - y.mean()
    leverage = np.einsum("ij,ji->i", design, np.linalg.pinv(design))
    slopes = []
    for i in range(len(x)):
        if 1-leverage[i] > 1e-12:
            slopes.append(coefficients[1]-residual[i]*(x[i]-x.mean())/(np.sum((x-x.mean())**2)*(1-leverage[i])))
    expected = {"n": len(x), "log_intercept": coefficients[0], "log_slope": coefficients[1],
                "r_squared": 1 - residual_sum / (centered @ centered), "residual_df": len(x) - 2,
                "residual_std_error_log": np.sqrt(residual_sum / (len(x) - 2)), "max_leverage": max(leverage),
                "leave_one_out_n": len(slopes), "leave_one_out_slope_min": min(slopes), "leave_one_out_slope_max": max(slopes),
                "slope_confidence_interval_95": None}
    for key, value in expected.items():
        close(model[key], value, f"{name}.{key}")
    return {key: None if value is None else int(value) if key in {"n", "residual_df", "leave_one_out_n"} else float(value) for key, value in expected.items()}


def artifact_hashes():
    paths = [ROOT / "results" / name for name in ("statistics.json", "hypotheses.json")]
    paths += [ROOT / "results" / "figures" / name for name in FIGURES]
    paths += [ROOT / "reports" / "analysis_report.md"]
    return {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reproduce", action="store_true", help="Rerun the analysis and require byte-identical exports")
    args = parser.parse_args()
    baseline = artifact_hashes()
    if args.reproduce:
        subprocess.run([sys.executable, "-m", "analysis.run_analysis"], cwd=ROOT, check=True)
        fail_unless(artifact_hashes() == baseline, "Pipeline outputs changed upon re-execution")
    stats = json.loads((ROOT / "results" / "statistics.json").read_text(encoding="utf-8"))
    hypotheses = json.loads((ROOT / "results" / "hypotheses.json").read_text(encoding="utf-8"))
    checked = {"status": "passed", "versions": {name: version(name) for name in ("pandas", "numpy", "scipy", "matplotlib")},
               "reproduction_byte_identical": True if args.reproduce else None, "sha256": baseline,
               "cohorts": {}, "tests": {}, "regression": {}, "figures": {}}
    frames = {}
    with connection() as client, client.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute("SELECT VERSION() AS version")
        checked["mysql_version"] = cursor.fetchone()["version"]
        cursor.execute("SELECT COUNT(*) AS n, COUNT(DISTINCT record_id) AS distinct_records FROM property_details")
        total = cursor.fetchone()
        fail_unless(total["n"] == total["distinct_records"] == stats["total_records"], "Database count or identity mismatch")
        checked["database_rows"] = total["n"]
        for field, key in [("source_code", "sources"), ("transaction_type", "transactions"), ("geo_match_status", "geo_status")]:
            cursor.execute(f"SELECT {field} AS label, COUNT(*) AS n FROM properties GROUP BY {field}")
            fail_unless(stats[key] == {r["label"]: r["n"] for r in cursor.fetchall()}, f"Database {key} discrepancy")
        cursor.execute("SELECT COUNT(*) AS n FROM properties WHERE source_code='lkeria' AND price_placeholder=1 AND (price_dzd IS NOT NULL OR price_per_m2_dzd IS NOT NULL OR monthly_rent_per_m2_dzd IS NOT NULL)")
        fail_unless(cursor.fetchone()["n"] == 0, "A flagged placeholder has a usable price")
        cursor.execute("SELECT COUNT(*) AS n FROM properties WHERE source_code='lkeria' AND ((transaction_type='sale' AND price_basis='per_m2' AND NOT (price_dzd <=> price_per_m2_dzd)) OR (transaction_type='sale' AND price_basis='total_sale' AND price_dzd IS NOT NULL AND ((surface_m2 IS NULL AND price_per_m2_dzd IS NOT NULL) OR (surface_m2 IS NOT NULL AND (price_per_m2_dzd IS NULL OR ABS(price_per_m2_dzd-price_dzd/surface_m2)>0.000001)))) OR (transaction_type='rental' AND price_basis='per_month' AND price_dzd IS NOT NULL AND ((surface_m2 IS NULL AND monthly_rent_per_m2_dzd IS NOT NULL) OR (surface_m2 IS NOT NULL AND (monthly_rent_per_m2_dzd IS NULL OR ABS(monthly_rent_per_m2_dzd-price_dzd/surface_m2)>0.000001)))))")
        fail_unless(cursor.fetchone()["n"] == 0, "Inconsistent original or derived asking price units")
        checked["price_basis_and_placeholder_checks"] = "passed"
        cursor.execute("SELECT COUNT(*) AS n, COUNT(DISTINCT listing_id) AS ids FROM properties WHERE source_code='lkeria'")
        listings = cursor.fetchone()
        fail_unless(listings["n"] == listings["ids"], "Repeated or missing source listing ID")
        checked["lkeria_unique_listings"] = listings["ids"]
        for name in COHORTS:
            frame = frames[name] = verify_cohort(cursor, name, stats["populations"][name])
            count = verify_correlations(frame, stats["correlations"][name], name)
            checked["cohorts"][name] = {"rows": len(frame), "valid_prices": stats["populations"][name]["price"]["n"],
                                        "descriptive_and_group_checks": "passed", "correlation_cells_checked": count}
    fail_unless(hypotheses["alpha"] == .05 and hypotheses["correction"] == "Holm", "Test settings changed")
    secondary = [test for test in hypotheses["tests"] if test["id"] in TEST_DESIGN]
    primary = [test for test in hypotheses["tests"] if test["id"] not in TEST_DESIGN]
    fail_unless(len(primary) == 4 and {t["id"] for t in secondary} == set(TEST_DESIGN), "Unexpected hypothesis families")
    for test in secondary:
        fail_unless(tuple(test[key] for key in ["population", "x", "y", "alternative"]) == TEST_DESIGN[test["id"]], f"{test['id']}: unexpected cohort, variable or alternative")
        frame = frames[test["population"]]
        fail_unless(test["population_rows"] == len(frame) and test["missing_x_or_y"] == frame[[test["x"], test["y"]]].isna().any(axis=1).sum(), "Pair exclusion count mismatch")
        checked["tests"][test["id"]] = {"primary": verify_permutation(frame, test, test),
            "sensitivity": verify_permutation(frame[~frame.extreme_price_screen.eq(1)], test, test["sensitivity_without_phase2_extreme_flag"])}
        fail_unless(test["confidence_interval_95"] is None, "Unjustified confidence interval")
    tested = sorted([t for t in secondary if t["status"] == "testé"], key=lambda t: t["p_value"])
    independent_p = np.array([checked["tests"][t["id"]]["primary"]["p_exact_scipy"] for t in tested])
    holm = np.minimum(1, np.maximum.accumulate(independent_p * np.arange(len(tested), 0, -1)))
    for test, adjusted in zip(tested, holm):
        close(test["p_holm"], adjusted, f"{test['id']}.Holm")
        fail_unless(test["decision"] == ("H0 rejetée" if adjusted <= .05 else "H0 non rejetée"), "Decision mismatch")
        checked["tests"][test["id"]].update(p_holm=float(adjusted), decision=test["decision"])
    primary_frame = frames["supplied_unknown_basis"]
    ordered = sorted(primary, key=lambda test: test["p_value"])
    independent = []
    for test in ordered:
        if test["id"] == "H1-CSV":
            groups = [g.price_dzd.astype(float) for _, g in primary_frame.groupby("wilaya_name") if len(g)>=10]
            statistic,p = kruskal(*groups)
            close(test["statistic"], statistic, test["id"])
        else:
            pairs = primary_frame[[test["x"], test["y"]]].dropna().astype(float)
            statistic,p = spearmanr(pairs.iloc[:,0],pairs.iloc[:,1])
            close(test["rho"],statistic,test["id"])
            low,high = test["confidence_interval_95"]
            fail_unless(-1 <= low <= high <= 1, "Invalid bootstrap interval")
        close(test["p_value"],p,test["id"])
        independent.append(p)
    adjusted = np.minimum(1,np.maximum.accumulate(np.array(independent)*np.arange(len(ordered),0,-1)))
    for test,p in zip(ordered,adjusted):
        close(test["p_holm"],p,test["id"]+" Holm")
        fail_unless(test["decision"] == ("H0 rejetée" if p<=.05 else "H0 non rejetée"),"Primary decision mismatch")
        checked["tests"][test["id"]] = {"status":"passed","p_holm":float(p)}
    for name, model in stats["regression"].items():
        frame = frames[name]
        metric = COHORTS[name][0]
        checked["regression"][name] = {"primary": verify_regression(frame, metric, model, name),
            "sensitivity": verify_regression(frame[~frame.extreme_price_screen.eq(1)], metric, stats["regression_sensitivity"][name], name + ".sensitivity")}
    adjusted_model = stats["adjusted_regression"]
    numeric = ["surface_m2", "rooms", "bathrooms", "floor", "building_age_years", "condition_score",
               "location_tier", "has_legal_deed", "distance_to_center_km", "has_parking",
               "has_elevator", "has_garden_or_terrace"]
    data = primary_frame[[*numeric,"price_dzd","type_code","wilaya_name"]].dropna()
    x = data[numeric].astype(float)
    x["surface_m2"] = np.log(x.surface_m2)
    x = pd.concat([x,pd.get_dummies(data[["type_code","wilaya_name"]],drop_first=True,dtype=float)],axis=1)
    design = np.column_stack([np.ones(len(x)),x])
    y = np.log(data.price_dzd.astype(float).to_numpy())
    beta,_,_,_=lstsq(design,y)
    for name,value in zip(["intercept",*x.columns],beta):
        close(adjusted_model["coefficients"][name]["estimate"],value,"adjusted."+name)
    close(adjusted_model["r_squared"],1-np.sum((y-design@beta)**2)/np.sum((y-y.mean())**2),"adjusted.R2")
    checked["adjusted_regression"] = {"status":"passed","n":len(y),"coefficients":len(beta)}
    report = (ROOT / "reports" / "analysis_report.md").read_text(encoding="utf-8")
    for name in FIGURES:
        figure = imread(ROOT / "results" / "figures" / name)
        fail_unless(figure.ndim == 3 and min(figure.shape[:2]) > 200 and float(np.std(figure[:, :, :3])) > .01, f"Invalid PNG: {name}")
        fail_unless(f"../results/figures/{name}" in report, f"Missing report figure: {name}")
        checked["figures"][name] = {"height_px": figure.shape[0], "width_px": figure.shape[1]}
    (ROOT / "results" / "verification.json").write_text(json.dumps(checked, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Audit passed: {checked['database_rows']} MySQL rows, {len(frames)} cohorts, {len(tested)} secondary tests with sensitivity, {sum(c['correlation_cells_checked'] for c in checked['cohorts'].values())} correlation cells, {len(FIGURES)} images.")


if __name__ == "__main__":
    main()
