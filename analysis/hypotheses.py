"""Exact permutation tests of rank association in small observed samples."""

from itertools import permutations

import numpy as np
from scipy.stats import rankdata


def exact_test(frame, x, y, alternative):
    pairs = frame[[x, y]].dropna()
    n = len(pairs)
    if n < 3 or n > 9 or pairs[x].nunique() < 2 or pairs[y].nunique() < 2:
        return {"n": n, "status": "non testable"}
    xr, yr = rankdata(pairs[x]), rankdata(pairs[y])
    xr -= xr.mean()
    yr -= yr.mean()
    denominator = np.linalg.norm(xr) * np.linalg.norm(yr)
    observed = float(np.dot(xr, yr) / denominator)
    extreme = total = 0
    for permuted in permutations(yr):
        statistic = np.dot(xr, permuted) / denominator
        extreme += (statistic >= observed - 1e-12) if alternative == "greater" else (abs(statistic) >= abs(observed) - 1e-12)
        total += 1
    return {"n": n, "status": "testé", "rho": observed, "p_value": extreme / total,
            "permutations": total, "ties_x": n - pairs[x].nunique(), "ties_y": n - pairs[y].nunique()}


def run(groups):
    specifications = [
        ("H1-alt", "sale_land_rate", "surface_m2", "price_dzd", "two-sided", "Association entre superficie et tarif affiché au m² des terrains à vendre"),
        ("H2-vente", "sale_total", "surface_m2", "price_dzd", "greater", "Association positive entre superficie et prix total affiché à la vente"),
        ("H2-location", "rent_monthly", "surface_m2", "price_dzd", "greater", "Association positive entre superficie et loyer mensuel affiché"),
        ("H3-alt", "rent_monthly", "rooms", "price_dzd", "two-sided", "Association entre nombre de pièces et loyer mensuel affiché"),
    ]
    results = []
    for key, population, x, y, direction, question in specifications:
        frame = groups[population][0]
        primary = exact_test(frame, x, y, direction)
        sensitivity = exact_test(frame[~frame.extreme_price_screen.eq(1)], x, y, direction)
        results.append({"id": key, "population": population, "question": question, "x": x, "y": y,
                        "h0": "Absence d'association de rang (sous échangeabilité).", "h1": "Association positive." if direction == "greater" else "Association non nulle.",
                        "method": "Spearman, permutation exacte des observations, rangs moyens en cas d'ex aequo", "alternative": direction, **primary,
                        "sensitivity_without_phase2_extreme_flag": sensitivity})
    tested = sorted([r for r in results if r["status"] == "testé"], key=lambda r: r["p_value"])
    previous = 0.0
    for i, result in enumerate(tested):
        previous = max(previous, min(1.0, (len(tested) - i) * result["p_value"]))
        result["p_holm"] = previous
        result["decision"] = "H0 rejetée" if previous <= .05 else "H0 non rejetée"
    return results
