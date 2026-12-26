"""Primary exploratory analysis of the original price target."""
import numpy as np
import pandas as pd
from scipy.stats import kruskal, spearmanr, t


def primary_tests(frame):
    results = []
    rng = np.random.default_rng(42)
    groups = [g.price_dzd.to_numpy() for _, g in frame.groupby("wilaya_name") if len(g) >= 10]
    statistic, p = kruskal(*groups)
    results.append({"id": "H1-CSV", "population": "supplied_unknown_basis",
                    "question": "Différences de montants DZD selon la wilaya (codes provisoires)",
                    "h0": "Les distributions du montant sont identiques dans les groupes de wilaya.",
                    "h1": "Au moins une distribution diffère.", "method": "Kruskal-Wallis (rangs, p asymptotique)",
                    "n": sum(map(len, groups)), "statistic": float(statistic), "effect": float(max(0, (statistic-len(groups)+1)/(sum(map(len,groups))-len(groups)))),
                    "p_value": float(p), "confidence_interval_95": None,
                    "confidence_interval_reason": "Taille d'effet epsilon² descriptive ; provenance et échantillonnage inconnus.", "status": "testé"})
    for key, x, question in [
        ("H2-CSV", "surface_m2", "Association entre superficie et montant DZD"),
        ("H3-CSV", "rooms", "Association entre nombre de pièces et montant DZD"),
        ("H4-CSV", "condition_score", "Association entre score d’état (code source) et montant DZD"),
    ]:
        data = frame[[x, "price_dzd"]].dropna().to_numpy()
        rho, p = spearmanr(data[:, 0], data[:, 1])
        boot = []
        for _ in range(300):
            sample = data[rng.integers(0, len(data), len(data))]
            boot.append(spearmanr(sample[:, 0], sample[:, 1]).statistic)
        results.append({"id": key, "population": "supplied_unknown_basis", "question": question,
                        "x": x, "y": "price_dzd", "h0": "Absence d'association monotone (rho = 0).",
                        "h1": "Association monotone positive ou négative.", "method": "Spearman, p asymptotique bilatérale",
                        "alternative": "two-sided", "n": len(data), "rho": float(rho), "p_value": float(p),
                        "confidence_interval_95": np.quantile(boot, [.025,.975]).tolist(),
                        "confidence_interval_reason": "Bootstrap percentile (300 rééchantillonnages, graine 42), conditionnel à l'hypothèse de lignes indépendantes.", "status": "testé"})
    previous = 0
    for i, item in enumerate(sorted(results, key=lambda row: row["p_value"])):
        previous = max(previous, min(1, (len(results)-i)*item["p_value"]))
        item["p_holm"] = previous
        item["decision"] = "H0 rejetée" if previous <= .05 else "H0 non rejetée"
    return results


def adjusted(frame):
    numeric = ["surface_m2", "rooms", "bathrooms", "floor", "building_age_years",
               "condition_score", "location_tier", "has_legal_deed", "distance_to_center_km", "has_parking", "has_elevator",
               "has_garden_or_terrace"]
    data = frame[[*numeric, "price_dzd", "type_code", "wilaya_name"]].dropna()
    x = data[numeric].copy()
    x["surface_m2"] = np.log(x.surface_m2)
    x = pd.concat([x, pd.get_dummies(data[["type_code", "wilaya_name"]], drop_first=True, dtype=float)], axis=1)
    design = np.column_stack([np.ones(len(x)), x.to_numpy(dtype=float)])
    y = np.log(data.price_dzd.to_numpy())
    beta, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
    if rank != design.shape[1]:
        raise ValueError("Adjusted regression design is rank deficient")
    residual = y-design@beta
    inverse = np.linalg.inv(design.T @ design)
    leverage = np.einsum("ij,jk,ik->i", design, inverse, design)
    meat = design.T @ (design * (residual/(1-leverage))[:, None]**2)
    se = np.sqrt(np.diag(inverse @ meat @ inverse))
    df = len(y)-len(beta)
    critical = t.ppf(.975, df)
    return {"n": len(data), "r_squared": float(1-residual@residual/np.sum((y-y.mean())**2)),
            "method": "OLS log-prix, erreurs robustes HC3, IC conditionnels 95 %",
            "coefficients": {name: {"estimate": float(b), "p_value": float(2*t.sf(abs(b/e), df)),
                                    "ci95": [float(b-critical*e), float(b+critical*e)]}
                             for name,b,e in zip(["intercept", *x.columns], beta, se)},
            "limitations": "Association interne au CSV ; indépendance et provenance non établies, aucune causalité."}
