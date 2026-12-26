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
    if value is None or not math.isfinite(float(value)):
        return "—"
    return (f"{value:.4g}" if 0 < abs(value) < .0001 else f"{value:.4f}").replace(".", ",")


def money(value):
    return "—" if value is None or not math.isfinite(float(value)) else f"{value:,.2f}".replace(",", "\u00a0").replace(".", ",")


LABELS = {"sale_total": "Vente, prix total (DA)", "sale_per_m2": "Vente, DA/m²", "sale_land_rate": "Terrains à vendre, tarif DA/m²", "rent_monthly": "Location, DA/mois", "rent_per_m2_month": "Location, DA/m²/mois", "supplied_unknown_basis": "CSV house_prices, montant DZD, base inconnue"}


def report(stats, tests, path):
    lines = ["# Phase 4 — Analyse statistique exploratoire", "", "## Problématique et questions", "", "Quels sont les facteurs qui déterminent les prix de l'immobilier en Algérie, et comment varient-ils selon la localisation géographique, la superficie et les caractéristiques des biens immobiliers sur le marché immobilier algérien ?", "",
             "Les questions portent sur les écarts géographiques et les types de biens, l'association entre superficie et prix, et les caractéristiques des biens. Les montants Lkeria sont des **prix affichés**; les prix effectivement conclus ne sont pas observés.", "", "## Population étudiée", "", f"La base MySQL contient {stats['total_records']:,} observations. Répartition par source : " + ", ".join(f"{k} ({v:,})" for k,v in stats['sources'].items()) + ".", "", "Les ventes et locations Lkeria sont analysées séparément. Les fichiers fournis ont une provenance inconnue, un type de transaction non documenté et, pour le second CSV, des unités non vérifiées. Le premier CSV est décrit séparément, sans l'assimiler à des transactions réelles. Le second est exclu des statistiques monétaires et surfaciques. Les six montants de vente de 1 DA/m² ont été convertis en valeurs manquantes SQL NULL en Phase 2 (prix de substitution suspects); aucune valeur chère n'est supprimée des tests principaux. Aucun remplissage des valeurs manquantes n'est effectué.", "", "## Statistiques descriptives", "", "| Population | n prix | Moyenne | Médiane | Écart-type | Q1 | Q3 |", "|---|---:|---:|---:|---:|---:|---:|"]
    for name, entry in stats["populations"].items():
        price = entry["price"]
        lines.append(f"| {LABELS[name]} | {price['n']} | " + " | ".join(money(price.get(key)) for key in ["mean", "median", "std", "q1", "q3"]) + " |")
    lines += ["", "L'écart-type est celui de l'échantillon (diviseur n−1; indéfini pour n=1). Les quartiles utilisent l'interpolation linéaire des rangs. Les médianes et quartiles sont préférables pour décrire le centre des distributions très asymétriques. Les montants affichés extrêmes restent inclus; les écarts entre moyenne et médiane signalent notamment une forte sensibilité à ces valeurs.", "", "### Disponibilité et qualité des prix", "", "| Population | Annonces/lignes | Prix disponibles | Prix absents | Prix de substitution | Prix signalés > 1 Md DA |", "|---|---:|---:|---:|---:|---:|"]
    for name, entry in stats["populations"].items():
        quality = entry["quality"]
        lines.append(f"| {LABELS[name]} | {quality['rows']} | {entry['price']['n']} | {entry['price']['missing']} | {quality['placeholders']} | {quality['extreme_price_screen']} |")
    lines += ["", "Les populations peuvent se recouvrir : trois annonces de vente sans suffixe de prix ont été interprétées comme des prix totaux en Phase 2; leurs tarifs par m² sont calculés à partir de la surface. Les six tarifs de terrain exploitables affichés directement au m² complètent ce groupe. La méthode de construction du tarif est donc liée au type de bien dans cet échantillon. Les 22 annonces Lkeria n'ont pas de drapeau IQR évalué en Phase 2 (groupes trop petits). L'absence de ce drapeau n'est pas une preuve d'absence d'anomalie.", "", "![Histogrammes des prix](../results/figures/histogrammes.png)", "", "### Localisation et types de biens", ""]
    for name in ["sale_per_m2", "rent_per_m2_month"]:
        entry = stats["populations"][name]
        coverage = entry["coverage"]
        lines += [f"**{LABELS[name]}** — {coverage['wilayas']} wilayas et {coverage['communes']} communes dans les annonces, dont {coverage['priced_wilayas']} wilayas et {coverage['priced_communes']} communes avec un prix exploitable.", ""]
        for dimension in ["wilaya_name", "commune_name", "type_code"]:
            lines += [f"| {dimension} | n prix | Médiane |", "|---|---:|---:|"]
            for key, data in entry["group_summaries"][dimension].items():
                lines.append(f"| {key} | {data['n']} | {money(data.get('median'))} |")
            lines.append("")
    sales = stats["populations"]["sale_per_m2"]
    rentals = stats["populations"]["rent_per_m2_month"]
    regional_groups = [entry["coverage"]["wilaya_counts"] for entry in (sales, rentals)]
    price_groups = [entry["coverage"]["priced_wilaya_counts"] for entry in (sales, rentals)]
    total_live = sales["quality"]["rows"] + rentals["quality"]["rows"]
    total_priced = sales["price"]["n"] + rentals["price"]["n"]
    alger_all = sum(group.get("Alger", 0) for group in regional_groups)
    alger_priced = sum(group.get("Alger", 0) for group in price_groups)
    wilayas_live = len((set(regional_groups[0]) | set(regional_groups[1])) - {"non identifié"})
    lines += [f"L'ensemble des annonces étudiées couvre {wilayas_live} wilayas du référentiel de 58 wilayas. Alger représente {alger_all}/{total_live} annonces et {alger_priced}/{total_priced} annonces avec un prix exploitable dans ces groupes. L'échantillon ne permet donc pas une comparaison géographique représentative du marché national.", ""]
    lines += ["Dans les boîtes à moustaches ci-dessous, chaque point représente une valeur disponible; n=1 indique simplement un prix individuel (aucune distribution estimable); les groupes sans prix disponible sont absents des graphiques mais présents dans les tableaux. L'axe des prix est logarithmique.", "", "![Comparaisons géographiques et types](../results/figures/comparaisons.png)", "", "![Couverture géographique](../results/figures/couverture.png)", "", "### Caractéristiques et loyer mensuel", "", "| Pièces | n prix | Médiane (DA/mois) |", "|---|---:|---:|"]
    for key, data in stats["populations"]["rent_monthly"]["group_summaries"]["rooms"].items():
        lines.append(f"| {key} | {data['n']} | {money(data.get('median'))} |")
    lines += ["", "L'état des biens n'est pas renseigné dans les annonces Lkeria. Les autres caractéristiques et effectifs sont fournis dans le JSON descriptif; les catégories de la source house_prices demeurent exploratoires.", "", "## Hypothèses et méthodologie", "",
              "H1 géographique et H3 type ne disposent pas d'effectifs suffisants dans plusieurs groupes comparables : côté vente, huit prix au m² à Alger et un seul à Tipaza; les terrains ont six prix, tandis que trois autres types en ont un seul chacun. Côté location, six à Alger et un à Béjaïa; trois types ont un seul prix. Un Kruskal-Wallis ou une ANOVA ne serait pas probant. H1-alt porte donc sur la taille des terrains et leur tarif au m² afin d'étudier la variation du prix unitaire au sein d'une même catégorie. H2 compare la superficie aux montants totaux des ventes ou aux loyers mensuels afin d'étudier la taille et le budget affiché à bases distinctes. H3-alt porte sur les pièces et le loyer mensuel, caractéristique de l'espace intérieur et de la capacité du bien. H4 nécessiterait un échantillon plus grand, des mesures fiables de condition et plusieurs groupes géographiques; H5 est impossible car la densité de population est absente.", "",
              "Les tests exacts de permutation de la corrélation de Spearman utilisent les rangs moyens, tiennent compte des ex aequo et évitent les approximations asymptotiques avec ces petits effectifs. La p-valeur est la proportion des n! appariements équiprobables dont rho est au moins aussi grand que le rho observé pour H2, ou dont |rho| est au moins aussi grand pour les tests bilatéraux. La nullité de la corrélation seule ne suffit pas à justifier cette permutation : H0 suppose l'échangeabilité des appariements. Les tests utilisent uniquement les paires complètes et des variables non constantes; la normalité et l'égalité de variances ne sont pas requises. Les identifiants d'annonces sont uniques, mais ne démontrent ni l'indépendance des biens ou annonceurs ni l'échangeabilité. Les p-valeurs sont donc exactes pour la distribution conditionnelle de permutation, sous cette hypothèse, et restent exploratoires. Les directions de H2 suivent la question positive posée. Les alternatives H1-alt et H3-alt sont bilatérales. Le coefficient rho est une taille d'effet descriptive; aucun intervalle de confiance inférentiel n'est présenté, faute de prélèvement représentatif et avec des effectifs de 3 à 7. Seuil familial de 5 %, correction de Holm sur les quatre tests principaux, y compris les deux tests liés aux mêmes locations. Les analyses de sensibilité restent secondaires.", "",
              "Références de méthode : [SciPy — test de permutation, appariements](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.permutation_test.html), [SciPy — corrélation de Spearman](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html).", "",
              "| Hypothèse | n | rho | p exacte | p Holm | Décision |", "|---|---:|---:|---:|---:|---|"]
    for r in tests:
        lines.append(f"| {r['id']} | {r['n']} | {f(r.get('rho'))} | {f(r.get('p_value'))} | {f(r.get('p_holm'))} | {r.get('decision', 'Non testable')} |")
    for r in tests:
        lines += ["", f"### {r['id']} — {r['question']}", "", f"H0 : {r['h0']} H1 : {r['h1']}", "", f"Méthode : {r['method']}. {r['n']}/{r['population_rows']} paires complètes; {r.get('extreme_permutations', 0)}/{r.get('permutations', 0)} permutations au moins aussi extrêmes; ex aequo supplémentaires pour X : {r.get('ties_x', 0)}, Y : {r.get('ties_y', 0)}."]
        if r.get("rho") is not None:
            direction = "positive" if r["rho"] > 0 else "négative" if r["rho"] < 0 else "nulle"
            lines += ["", f"Dans cet échantillon, l'association observée est {direction} (rho = {f(r['rho'])}). {r['decision']} au seuil ajusté de 5 %. Le non-rejet ne prouve pas l'absence de lien, notamment avec si peu d'annonces."]
            if r["n"] == 3:
                lines.append("Avec trois observations et six permutations, la plus petite p-valeur unilatérale possible est 1/6 : ce test ne peut pas rejeter H0 au seuil de 5 % et reste descriptif-exploratoire.")
        s = r["sensitivity_without_phase2_extreme_flag"]
        lines += ["", f"Analyse de sensibilité excluant uniquement le drapeau `extreme_price_screen` préexistant en Phase 2 (montant affiché supérieur à 1 milliard DA) : n={s['n']}, rho={f(s.get('rho'))}, p brute={f(s.get('p_value'))}. Ce seuil n'identifie pas toutes les anomalies potentielles. Ces tests secondaires non corrigés ne déterminent pas la décision principale.", "", "Confusions possibles : type de bien, commune, état, équipements, erreurs d'unité et sélection des annonces. L'association ne démontre pas un effet causal."]
    lines += ["", "## Corrélations et régressions descriptives", "", "Les matrices Spearman et effectifs par paire se trouvent dans `results/statistics.json`. Chaque corrélation est calculée sur ses paires complètes, avec au moins trois valeurs appariées et une variation suffisante des deux variables (aucune corrélation calculable si une variable est constante dans ces paires). Les effectifs peuvent donc différer et ne constituent pas tous le même sous-échantillon; la carte thermique indique n. Les corrélations sur les dossiers fournis sont exploratoires et ne valident aucune relation de marché. Les ajustements utilisent les moindres carrés sur log(prix) = a + b·log(surface); R² est sur cette échelle, pas sur les prix en DA. La pente b décrit l'association proportionnelle interne à l'échantillon. Les résidus et leviers évaluent la stabilité descriptive, sans établir la linéarité, l'indépendance, l'homoscédasticité ou la normalité des erreurs. Avec ces effectifs, ces hypothèses ne peuvent pas être vérifiées de façon convaincante. Aucun intervalle de confiance ni test paramétrique de pente n'est présenté.", "", "| Population | n | Pente log-log | R² log-log | ddl résiduels | Écart-type résiduel log | Levier max. | Plage des pentes en retirant 1 observation | Pente sans drapeau > 1 Md |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, fit_result in stats["regression"].items():
        if fit_result:
            sensitivity = stats["regression_sensitivity"][name]
            slopes = f"{f(fit_result['leave_one_out_slope_min'])} à {f(fit_result['leave_one_out_slope_max'])}"
            lines.append(f"| {LABELS[name]} | {fit_result['n']} | {f(fit_result['log_slope'])} | {f(fit_result['r_squared'])} | {fit_result['residual_df']} | {f(fit_result['residual_std_error_log'])} | {f(fit_result['max_leverage'])} | {slopes} | {f(sensitivity['log_slope'] if sensitivity else None)} |")
    lines += ["", "Les ajustements après retrait d'une observation quantifient l'influence descriptive des cas individuels; leurs plages ne sont pas des intervalles de confiance. Les régressions de vente reposent sur trois biens de types différents et un seul degré de liberté résiduel; le R² élevé ne constitue pas une validation de modèle. Les régressions de location mêlent des types et communes hétérogènes et leur pente peut changer de signe selon l'annonce retirée. Les retraits ne changent pas les modèles principaux. Voir aussi [NIST — diagnostics de régression](https://itl.nist.gov/div898/software/dataplot/refman1/ch3/fit.pdf).", ""]
    rent_fit, rent_sensitivity = stats["regression"]["rent_monthly"], stats["regression_sensitivity"]["rent_monthly"]
    rent_test = next(test for test in tests if test["id"] == "H2-location")
    if rent_fit and rent_sensitivity:
        lines += [f"L'annonce extrême de location exerce une forte influence sur l'ajustement. Sans le drapeau supérieur à 1 milliard, la pente passe de {f(rent_fit['log_slope'])} à {f(rent_sensitivity['log_slope'])} et R² de {f(rent_fit['r_squared'])} à {f(rent_sensitivity['r_squared'])}. La p-valeur de rang brute de la sensibilité est de {f(rent_test['sensitivity_without_phase2_extreme_flag'].get('p_value'))}. Elle ne détermine pas la décision du test principal corrigé; la conclusion est très sensible à cette annonce.", ""]
    decision_count = sum(result.get("decision") == "H0 rejetée" for result in tests)
    lines += ["![Nuages, régressions et résidus](../results/figures/regressions.png)", "", "![Corrélations](../results/figures/correlations.png)", "",
              "## Limites et conclusion", "", "Les données Lkeria se concentrent dans la région d'Alger, avec seulement quelques wilayas et de très petits groupes; aucun échantillonnage national probabiliste n'a été effectué. Les prix extrêmes affectent les moyennes et les régressions (un tarif de terrain à 430 millions DA/m² dans l'instantané audité, par exemple, demeure élevé même en dehors du drapeau à 1 milliard DA). Les fichiers fournis restent de provenance incertaine et ne doivent pas être fusionnés avec les ventes ou locations connues. Les résultats renseignent les associations internes aux annonces disponibles; une collecte géographiquement stratifiée, des unités vérifiées et des caractéristiques plus complètes sont nécessaires pour déterminer les facteurs de prix à l'échelle nationale. " + f"Nombre de rejets au seuil familial de 5 % : {decision_count}. Les tests sont exploratoires et ne permettent pas une interprétation causale ni une généralisation au marché algérien.", "",
              "## Audit de la Phase 4", "", "La vérification du 26 décembre 2026 a confirmé la reproductibilité de la version initiale sur les huit fichiers de résultats et de rapport, puis apporté les corrections suivantes aux points identifiés.", "",
              "| Point vérifié | Constat et correction |", "|---|---|",
              "| Tests et valeurs p | Les quatre tests exacts et la correction de Holm sont valides conditionnellement à H0. Toutes les valeurs ont été vérifiées sans changer les tests ni les décisions. |",
              "| Formulation des hypothèses | La nullité d'un coefficient ne suffit pas à définir la distribution exacte. H0 précise désormais l'échangeabilité, et H1 la direction. |",
              "| Données et qualité | Aucun calcul de prix avec un prix de substitution. Les effectifs et drapeaux non évalués ont été ajoutés; les statistiques séparent les unités, les populations et les catégories manquantes. |",
              "| Régressions et intervalles | Les pentes et R² étaient exacts; résidus, leviers, retrait unitaire et sensibilité au seuil de Phase 2 ont été ajoutés. Aucun intervalle inférentiel fiable n'est disponible. |",
              "| Graphiques et exports | Les graphiques indiquent les points isolés, les n par paire et les prix repérés comme extrêmes; les décomptes sont entiers. Les JSON signalent explicitement les intervalles absents. |",
              "| Exigences pédagogiques | Quatre tests exploratoires (dont un test de vente à n=3 incapable de rejeter H0 à 5 %), description séparée vente/location, rapport en français, cinq figures et une commande de reproduction. H1/H3 ont des remplaçants justifiés; H4/H5 ne sont pas identifiables ici. |", "",
              "La vérification indépendante est enregistrée dans [verification.json](../results/verification.json) par `python -m analysis.verify_analysis --reproduce` après le pipeline. Elle compare les calculs à des requêtes SQL, des tests exacts SciPy et des ajustements par algèbre linéaire, et vérifie les fichiers exportés ainsi que leurs empreintes SHA-256. Sur l'instantané audité, les résultats principaux et de sensibilité du commit `540073e` ont été retrouvés à l'identique : 19 885 lignes MySQL, six cohortes descriptives, quatre tests principaux avec leurs sensibilités, 140 cellules de corrélation et cinq images vérifiées. La validation de la Phase 3 a également confirmé les valeurs persistées par rapport aux fichiers préparés. Le rapport, les JSON et les graphiques sont régénérés à l'identique sur le même instantané MySQL et le même environnement logiciel.", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    configure_logging("analysis")
    frame = retrieve()
    groups = populations(frame)
    stats = describe(frame, groups)
    stats["correlations"] = {k: correlations(subset, metric) for k, (subset, metric) in groups.items()}
    stats["regression"] = {k: fit(*groups[k]) for k in ["sale_total", "rent_monthly"]}
    stats["regression_sensitivity"] = {k: fit(groups[k][0][~groups[k][0].extreme_price_screen.eq(1)], groups[k][1]) for k in stats["regression"]}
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
