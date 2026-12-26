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
    return "—" if value is None or not math.isfinite(float(value)) else f"{value:,.4g}"


LABELS = {"sale_total": "Vente, prix total (DA)", "sale_per_m2": "Vente, DA/m²", "sale_land_rate": "Terrains à vendre, tarif DA/m²", "rent_monthly": "Location, DA/mois", "rent_per_m2_month": "Location, DA/m²/mois", "supplied_unknown_basis": "CSV house_prices, montant DZD, base inconnue"}


def report(stats, tests, path):
    lines = ["# Phase 4 — Analyse statistique exploratoire", "", "## Problématique et questions", "", "Quels sont les facteurs qui déterminent les prix de l'immobilier en Algérie, et comment varient-ils selon la localisation géographique, la superficie et les caractéristiques des biens immobiliers sur le marché immobilier algérien ?", "",
             "Les questions portent sur les écarts géographiques et les types de biens, l'association entre superficie et prix, et les caractéristiques des biens. Les montants Lkeria sont des **prix affichés**; les prix effectivement conclus ne sont pas observés.", "", "## Population étudiée", "", f"La base MySQL contient {stats['total_records']:,} observations. Répartition par source : " + ", ".join(f"{k} ({v:,})" for k,v in stats['sources'].items()) + ".", "", "Les ventes et locations Lkeria sont analysées séparément. Les fichiers fournis ont une provenance inconnue, un type de transaction non documenté et, pour le second CSV, des unités non vérifiées. Le premier CSV est décrit séparément, sans l'assimiler à des transactions réelles. Les six montants de vente de 1 DA/m² sont déjà censurés en Phase 2; aucune valeur chère n'est supprimée des tests principaux.", "", "## Statistiques descriptives", "", "| Population | n prix | Moyenne | Médiane | Écart-type | Q1 | Q3 |", "|---|---:|---:|---:|---:|---:|---:|"]
    for name, entry in stats["populations"].items():
        price = entry["price"]
        lines.append(f"| {LABELS[name]} | {price['n']} | " + " | ".join(f(price.get(key)) for key in ["mean", "median", "std", "q1", "q3"]) + " |")
    lines += ["", "Les médianes et quartiles sont préférables pour décrire le centre des distributions très asymétriques. Les montants affichés extrêmes restent inclus; les écarts entre moyenne et médiane signalent notamment une forte sensibilité à ces valeurs.", "", "![Histogrammes des prix](../results/figures/histogrammes.png)", "", "### Localisation et types de biens", ""]
    for name in ["sale_per_m2", "rent_per_m2_month"]:
        entry = stats["populations"][name]
        lines += [f"**{LABELS[name]}** — {entry['coverage']['wilayas']} wilayas et {entry['coverage']['communes']} communes dans les annonces, y compris prix manquants.", ""]
        for dimension in ["wilaya_name", "commune_name", "type_code"]:
            lines += [f"| {dimension} | n prix | Médiane |", "|---|---:|---:|"]
            for key, data in entry["group_summaries"][dimension].items():
                lines.append(f"| {key} | {data['n']} | {f(data.get('median'))} |")
            lines.append("")
    lines += ["![Comparaisons géographiques et types](../results/figures/comparaisons.png)", "", "![Couverture géographique](../results/figures/couverture.png)", "", "### Caractéristiques et loyer mensuel", "", "| Pièces | n prix | Médiane (DA/mois) |", "|---|---:|---:|"]
    for key, data in stats["populations"]["rent_monthly"]["group_summaries"]["rooms"].items():
        lines.append(f"| {key} | {data['n']} | {f(data.get('median'))} |")
    lines += ["", "L'état des biens n'est pas renseigné dans les annonces Lkeria. Les autres caractéristiques et effectifs sont fournis dans le JSON descriptif; les catégories de la source house_prices demeurent exploratoires.", "", "## Hypothèses et méthodologie", "",
              "H1 géographique et H3 type ne disposent pas d'effectifs suffisants dans plusieurs groupes comparables (notamment une seule annonce valide dans certains groupes). Un Kruskal-Wallis ou une ANOVA ne serait pas probant. H1-alt porte donc sur la taille des terrains et leur tarif au m², et H3-alt sur les pièces et le loyer mensuel, deux relations directement liées aux caractéristiques des biens. H2 est séparée entre ventes et locations. H4 nécessiterait un échantillon plus grand, des mesures fiables de condition et plusieurs groupes géographiques; H5 est impossible car la densité de population est absente.", "",
              "Les tests exacts de permutation de la corrélation de Spearman utilisent les rangs moyens, tiennent compte des ex aequo et évitent les approximations asymptotiques avec ces petits effectifs. Sous H0, les appariements sont supposés échangeables; l'indépendance des annonces est plausible à partir des identifiants uniques mais ne peut être garantie, et le prélèvement n'est pas représentatif. Les directions de H2 suivent la question positive posée. Les alternatives exploratoires H1-alt et H3-alt sont bilatérales. Le coefficient rho est une taille d'effet; les intervalles de confiance ne sont pas estimés, car les petits groupes et la forte discrétisation ne permettent pas une estimation stable. Seuil familial de 5 %, correction de Holm sur tous les tests exécutés.", "",
              "| Hypothèse | n | rho | p exacte | p Holm | Décision |", "|---|---:|---:|---:|---:|---|"]
    for r in tests:
        lines.append(f"| {r['id']} | {r['n']} | {f(r.get('rho'))} | {f(r.get('p_value'))} | {f(r.get('p_holm'))} | {r.get('decision', 'Non testable')} |")
    for r in tests:
        lines += ["", f"### {r['id']} — {r['question']}", "", f"H0 : {r['h0']} H1 : {r['h1']}", "", f"Méthode : {r['method']}. {r.get('permutations', 0)} permutations; ex aequo supplémentaires pour X : {r.get('ties_x', 0)}, Y : {r.get('ties_y', 0)}."]
        if r.get("rho") is not None:
            direction = "positive" if r["rho"] > 0 else "négative" if r["rho"] < 0 else "nulle"
            lines += ["", f"Dans cet échantillon, l'association observée est {direction} (rho = {f(r['rho'])}). {r['decision']} au seuil ajusté de 5 %. Le non-rejet ne prouve pas l'absence de lien, notamment avec si peu d'annonces."]
            if r["n"] == 3:
                lines.append("Avec trois observations et six permutations, la plus petite p-valeur unilatérale possible est 1/6 : ce test ne peut pas rejeter H0 au seuil de 5 % et reste descriptif-exploratoire.")
        s = r["sensitivity_without_phase2_extreme_flag"]
        lines += ["", f"Analyse de sensibilité excluant uniquement les prix déjà signalés comme extrêmes en Phase 2 : n={s['n']}, rho={f(s.get('rho'))}, p brute={f(s.get('p_value'))}. Ces résultats secondaires ne déterminent pas la décision principale.", "", "Confusions possibles : type de bien, commune, état, équipements, erreurs d'unité et sélection des annonces. L'association ne démontre pas un effet causal."]
    lines += ["", "## Corrélations et régressions descriptives", "", "Les matrices Spearman et effectifs par paire se trouvent dans `results/statistics.json`. Les corrélations sur les dossiers fournis sont exploratoires et ne valident aucune relation de marché. Les ajustements log-log de la superficie et du prix total ou mensuel sont descriptifs; aucun intervalle ni test paramétrique de pente n'est présenté en raison des petits effectifs.", ""]
    for name, fit_result in stats["regression"].items():
        if fit_result:
            lines.append(f"- {LABELS[name]} : n={fit_result['n']}, pente log-log={f(fit_result['log_slope'])}, R²={f(fit_result['r_squared'])}.")
    lines += ["", "![Nuages et régressions](../results/figures/regressions.png)", "", "![Corrélations](../results/figures/correlations.png)", "",
              "## Limites et conclusion", "", "Les données Lkeria se concentrent dans la région d'Alger, avec seulement quelques wilayas et de très petits groupes. Les prix extrêmes affectent les moyennes et les régressions. Les fichiers fournis restent de provenance incertaine et ne doivent pas être fusionnés avec les ventes ou locations connues. Les résultats renseignent les associations internes aux annonces disponibles; une collecte géographiquement stratifiée, des unités vérifiées et des caractéristiques plus complètes sont nécessaires pour déterminer les facteurs de prix à l'échelle nationale. Les tests sont exploratoires et ne permettent pas une causalité ni une généralisation au marché algérien.", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    configure_logging("analysis")
    frame = retrieve()
    groups = populations(frame)
    stats = describe(frame, groups)
    stats["correlations"] = {k: correlations(subset, metric) for k, (subset, metric) in groups.items()}
    stats["regression"] = {k: fit(*groups[k]) for k in ["sale_total", "rent_monthly"]}
    tests = run(groups)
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
