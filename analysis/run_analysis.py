"""Reproduce Phase 4 from MySQL, including figures and the French report."""

import json
import math

import numpy as np

from acquisition.common import ROOT, configure_logging
from .descriptive_statistics import retrieve, populations, describe
from .correlation import correlations
from .hypotheses import run
from .regression import fit
from .visualisations import charts
from .primary import primary_tests, adjusted


def serial(value):
    if isinstance(value, dict):
        return {str(k): serial(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [serial(v) for v in value]
    if isinstance(value, np.generic):
        return serial(value.item())
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def write(path, value):
    path.write_text(json.dumps(serial(value), ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def f(value):
    if value is None or not math.isfinite(float(value)):
        return "—"
    return (f"{value:.4g}" if 0 < abs(value) < .0001 else f"{value:.4f}").replace(".", ",")


def money(value):
    return "—" if value is None or not math.isfinite(float(value)) else f"{value:,.2f}".replace(",", "\u00a0").replace(".", ",")


LABELS = {"sale_total": "Vente, prix total (DA)", "sale_per_m2": "Vente, DA/m²", "sale_land_rate": "Terrains à vendre, tarif DA/m²", "rent_monthly": "Location, DA/mois", "rent_per_m2_month": "Location, DA/m²/mois", "supplied_unknown_basis": "CSV house_prices, montant DZD, base inconnue"}


def report(stats, tests, path):
    lines = ["# Analyse statistique — intégration des sources originales", "",
             f"Les {stats['total_records']:,} observations MySQL incluent les deux CSV originaux, les annonces Lkeria et annonces_final. Les populations sont séparées selon les unités et la base du prix. Le montant price_dzd du fichier house_prices constitue la cible exploratoire principale, de provenance et de transaction non vérifiées. Les codes de types restent des codes, et les wilayas sont des correspondances provisoires. Les montants originaux non rapprochés restent bruts ; les lignes rapprochées de annonces_final sont des ventes en DZD et m² selon confirmation du fournisseur.", "",
             "| Population | n prix | Moyenne | Médiane | Q1 | Q3 |", "|---|---:|---:|---:|---:|---:|"]
    for name, entry in stats["populations"].items():
        price = entry["price"]
        lines.append(f"| {name} | {price['n']} | " + " | ".join(money(price.get(k)) for k in ["mean","median","q1","q3"]) + " |")
    lines += ["", "supplied_ratio = montant DZD / surface m², base initiale inconnue. real_estate_raw = prix brut en unité inconnue. Aucune conversion non documentée.", "",
              "## Hypothèses et résultats", "", "Les quatre hypothèses CSV constituent une famille Holm à 5 %. Les quatre tests complémentaires constituent une famille distincte, avec permutation exacte lorsque n ≤ 9 et approximation asymptotique autrement. Les p-valeurs asymptotiques et intervalles bootstrap sont conditionnels à l'indépendance des lignes, non démontrée. Les p-valeurs affichées 0 correspondent à un sous-flux numérique en double précision, pas à une probabilité exactement nulle. Les valeurs extrêmes ne sont pas retirées automatiquement.", "",
              "| Test | n | rho / epsilon² | p | p Holm | IC 95 % rho | Décision |", "|---|---:|---:|---:|---:|---|---|"]
    for row in tests:
        ci = row.get("confidence_interval_95")
        lines.append(f"| {row['id']} | {row['n']} | {f(row.get('rho',row.get('effect')))} | {f(row.get('p_value'))} | {f(row.get('p_holm'))} | {str(ci) if ci else '—'} | {row.get('decision')} |")
    for row in tests:
        lines += ["", f"### {row['id']} — {row['question']}", "", f"H0 : {row['h0']} H1 : {row['h1']}", "", f"{row['method']}. {row['confidence_interval_reason']}"]
    lines += ["", "## Régressions", "", "| Population | n | Pente log-log | R² |", "|---|---:|---:|---:|"]
    for name, model in stats["regression"].items():
        if model:
            lines.append(f"| {name} | {model['n']} | {f(model['log_slope'])} | {f(model['r_squared'])} |")
    model = stats["adjusted_regression"]
    lines += ["", f"Régression ajustée sur le CSV : n={model['n']}, R²={f(model['r_squared'])}. {model['method']}.",
              "Elle contrôle la superficie, les caractéristiques, les codes de type et la wilaya. Les coefficients représentent des associations conditionnelles et ne prouvent aucun effet causal.", "",
              "| Variable | Coefficient | p | IC 95 % |", "|---|---:|---:|---|"]
    for name, row in model["coefficients"].items():
        lines.append(f"| {name} | {f(row['estimate'])} | {f(row['p_value'])} | {f(row['ci95'][0])} à {f(row['ci95'][1])} |")
    lines += ["", "## Visualisations", ""]
    for name in ["histogrammes","comparaisons","couverture","regressions","correlations"]:
        lines += [f"![{name}](../results/figures/{name}.png)", ""]
    lines += ["## Limites", "", "Les relations internes au fichier fourni peuvent refléter un processus de génération inconnu. Elles ne démontrent pas des prix de vente réels ni des effets de marché. Les valeurs brutes non documentées restent séparées. Les ventes normalisées de différentes sources sont réunies, avec limites de provenance et représentativité. Les annonces Lkeria restent un complément contextualisé. La population 2008 des anciennes wilayas est disponible comme contexte historique ; la densité et les dates individuelles restent indisponibles. L'audit indépendant vérifie les calculs et les fichiers.", ""]
    path.write_text("\n".join(lines), encoding="utf-8")

def main():
    configure_logging("analysis")
    frame = retrieve()
    groups = populations(frame)
    stats = describe(frame, groups)
    stats["correlations"] = {k: correlations(subset, metric) for k, (subset, metric) in groups.items()}
    stats["regression"] = {k: fit(*groups[k]) for k in ["supplied_unknown_basis", "sale_total", "rent_monthly"]}
    stats["regression_sensitivity"] = {k: fit(groups[k][0][~groups[k][0].extreme_price_screen.eq(1)], groups[k][1]) for k in stats["regression"]}
    stats["adjusted_regression"] = adjusted(groups["supplied_unknown_basis"][0])
    tests = primary_tests(groups["supplied_unknown_basis"][0]) + run(groups)
    if sum(r["status"] == "testé" for r in tests) < 3:
        raise ValueError("Fewer than three exploratory tests supported by this snapshot")
    directory = ROOT / "results"
    directory.mkdir(exist_ok=True)
    write(directory / "statistics.json", stats)
    write(directory / "hypotheses.json", {"alpha": .05, "correction": "Holm", "tests": tests})
    charts(groups, stats["correlations"], directory / "figures")
    report(stats, tests, ROOT / "reports" / "analysis_report.md")
    print(f"{len(frame)} database rows; {len(tests)} exploratory hypotheses evaluated")


if __name__ == "__main__":
    main()
