# Phase 4 — Analyse statistique exploratoire

## Problématique et questions

Quels sont les facteurs qui déterminent les prix de l'immobilier en Algérie, et comment varient-ils selon la localisation géographique, la superficie et les caractéristiques des biens immobiliers sur le marché immobilier algérien ?

Les questions portent sur les écarts géographiques et les types de biens, l'association entre superficie et prix, et les caractéristiques des biens. Les montants Lkeria sont des **prix affichés**; les prix effectivement conclus ne sont pas observés.

## Population étudiée

La base MySQL contient 19,885 observations. Répartition par source : house_prices (10,000), real_estate (9,863), lkeria (22).

Les ventes et locations Lkeria sont analysées séparément. Les fichiers fournis ont une provenance inconnue, un type de transaction non documenté et, pour le second CSV, des unités non vérifiées. Le premier CSV est décrit séparément, sans l'assimiler à des transactions réelles. Les six montants de vente de 1 DA/m² sont déjà censurés en Phase 2; aucune valeur chère n'est supprimée des tests principaux.

## Statistiques descriptives

| Population | n prix | Moyenne | Médiane | Écart-type | Q1 | Q3 |
|---|---:|---:|---:|---:|---:|---:|
| Vente, prix total (DA) | 3 | 7.367e+07 | 8.5e+07 | 5.292e+07 | 5.05e+07 | 1.025e+08 |
| Vente, DA/m² | 9 | 2.035e+08 | 3.529e+05 | 4.706e+08 | 1.6e+05 | 5.06e+05 |
| Terrains à vendre, tarif DA/m² | 6 | 3.051e+08 | 1.6e+05 | 5.633e+08 | 1.525e+05 | 3.225e+08 |
| Location, DA/mois | 7 | 2.86e+08 | 1.5e+05 | 7.558e+08 | 1.05e+05 | 6.75e+05 |
| Location, DA/m²/mois | 7 | 2.199e+06 | 1,117 | 5.814e+06 | 748.9 | 1,577 |
| CSV house_prices, montant DZD, base inconnue | 10000 | 2.791e+07 | 2.04e+07 | 2.295e+07 | 1.401e+07 | 3.19e+07 |

Les médianes et quartiles sont préférables pour décrire le centre des distributions très asymétriques. Les montants affichés extrêmes restent inclus; les écarts entre moyenne et médiane signalent notamment une forte sensibilité à ces valeurs.

![Histogrammes des prix](../results/figures/histogrammes.png)

### Localisation et types de biens

**Vente, DA/m²** — 3 wilayas et 11 communes dans les annonces, y compris prix manquants.

| wilaya_name | n prix | Médiane |
|---|---:|---:|
| Alger | 8 | 4.05e+05 |
| Blida | 0 | — |
| Tipaza | 1 | 8.5e+04 |

| commune_name | n prix | Médiane |
|---|---:|---:|
| Ain Benian | 1 | 3.529e+05 |
| Ben Aknoun | 1 | 4.571e+05 |
| Birkhadem | 0 | — |
| Bougara | 0 | — |
| Bouzareah | 1 | 1.5e+05 |
| Cheraga | 1 | 1.6e+05 |
| Dely Ibrahim | 1 | 5.06e+05 |
| Douira | 1 | 4.3e+08 |
| Fouka | 1 | 8.5e+04 |
| Herraoua | 1 | 1.4e+09 |
| Ouled Fayet | 1 | 1.6e+05 |

| type_code | n prix | Médiane |
|---|---:|---:|
| commercial | 1 | 4.571e+05 |
| duplex | 1 | 5.06e+05 |
| land | 6 | 1.6e+05 |
| villa | 1 | 3.529e+05 |

**Location, DA/m²/mois** — 2 wilayas et 5 communes dans les annonces, y compris prix manquants.

| wilaya_name | n prix | Médiane |
|---|---:|---:|
| Alger | 6 | 957.4 |
| Béjaïa | 1 | 1,154 |

| commune_name | n prix | Médiane |
|---|---:|---:|
| Alger Centre | 1 | 1.538e+07 |
| Bejaia | 1 | 1,154 |
| Cheraga | 2 | 957.4 |
| Dar El Beida | 1 | 2,000 |
| Ouled Fayet | 2 | 600 |

| type_code | n prix | Médiane |
|---|---:|---:|
| apartment | 1 | 1,154 |
| building | 1 | 2,000 |
| commercial | 1 | 1.538e+07 |
| villa_floor | 4 | 748.9 |

![Comparaisons géographiques et types](../results/figures/comparaisons.png)

![Couverture géographique](../results/figures/couverture.png)

### Caractéristiques et loyer mensuel

| Pièces | n prix | Médiane (DA/mois) |
|---|---:|---:|
| 1.0 | 1 | 1.5e+05 |
| 3.0 | 2 | 1e+09 |
| 4.0 | 2 | 1.05e+05 |
| 5.0 | 1 | 1.5e+05 |
| 10.0 | 1 | 1.2e+06 |

L'état des biens n'est pas renseigné dans les annonces Lkeria. Les autres caractéristiques et effectifs sont fournis dans le JSON descriptif; les catégories de la source house_prices demeurent exploratoires.

## Hypothèses et méthodologie

H1 géographique et H3 type ne disposent pas d'effectifs suffisants dans plusieurs groupes comparables (notamment une seule annonce valide dans certains groupes). Un Kruskal-Wallis ou une ANOVA ne serait pas probant. H1-alt porte donc sur la taille des terrains et leur tarif au m², et H3-alt sur les pièces et le loyer mensuel, deux relations directement liées aux caractéristiques des biens. H2 est séparée entre ventes et locations. H4 nécessiterait un échantillon plus grand, des mesures fiables de condition et plusieurs groupes géographiques; H5 est impossible car la densité de population est absente.

Les tests exacts de permutation de la corrélation de Spearman utilisent les rangs moyens, tiennent compte des ex aequo et évitent les approximations asymptotiques avec ces petits effectifs. Sous H0, les appariements sont supposés échangeables; l'indépendance des annonces est plausible à partir des identifiants uniques mais ne peut être garantie, et le prélèvement n'est pas représentatif. Les directions de H2 suivent la question positive posée. Les alternatives exploratoires H1-alt et H3-alt sont bilatérales. Le coefficient rho est une taille d'effet; les intervalles de confiance ne sont pas estimés, car les petits groupes et la forte discrétisation ne permettent pas une estimation stable. Seuil familial de 5 %, correction de Holm sur tous les tests exécutés.

| Hypothèse | n | rho | p exacte | p Holm | Décision |
|---|---:|---:|---:|---:|---|
| H1-alt | 6 | -0.4638 | 0.3944 | 0.7889 | H0 non rejetée |
| H2-vente | 3 | 1 | 0.1667 | 0.5 | H0 non rejetée |
| H2-location | 7 | 0.5556 | 0.1016 | 0.4063 | H0 non rejetée |
| H3-alt | 7 | 0.1481 | 0.7579 | 0.7889 | H0 non rejetée |

### H1-alt — Association entre superficie et tarif affiché au m² des terrains à vendre

H0 : Absence d'association de rang (sous échangeabilité). H1 : Association non nulle.

Méthode : Spearman, permutation exacte des observations, rangs moyens en cas d'ex aequo. 720 permutations; ex aequo supplémentaires pour X : 0, Y : 1.

Dans cet échantillon, l'association observée est négative (rho = -0.4638). H0 non rejetée au seuil ajusté de 5 %. Le non-rejet ne prouve pas l'absence de lien, notamment avec si peu d'annonces.

Analyse de sensibilité excluant uniquement les prix déjà signalés comme extrêmes en Phase 2 : n=5, rho=-0.1539, p brute=0.8333. Ces résultats secondaires ne déterminent pas la décision principale.

Confusions possibles : type de bien, commune, état, équipements, erreurs d'unité et sélection des annonces. L'association ne démontre pas un effet causal.

### H2-vente — Association positive entre superficie et prix total affiché à la vente

H0 : Absence d'association de rang (sous échangeabilité). H1 : Association positive.

Méthode : Spearman, permutation exacte des observations, rangs moyens en cas d'ex aequo. 6 permutations; ex aequo supplémentaires pour X : 0, Y : 0.

Dans cet échantillon, l'association observée est positive (rho = 1). H0 non rejetée au seuil ajusté de 5 %. Le non-rejet ne prouve pas l'absence de lien, notamment avec si peu d'annonces.
Avec trois observations et six permutations, la plus petite p-valeur unilatérale possible est 1/6 : ce test ne peut pas rejeter H0 au seuil de 5 % et reste descriptif-exploratoire.

Analyse de sensibilité excluant uniquement les prix déjà signalés comme extrêmes en Phase 2 : n=3, rho=1, p brute=0.1667. Ces résultats secondaires ne déterminent pas la décision principale.

Confusions possibles : type de bien, commune, état, équipements, erreurs d'unité et sélection des annonces. L'association ne démontre pas un effet causal.

### H2-location — Association positive entre superficie et loyer mensuel affiché

H0 : Absence d'association de rang (sous échangeabilité). H1 : Association positive.

Méthode : Spearman, permutation exacte des observations, rangs moyens en cas d'ex aequo. 5040 permutations; ex aequo supplémentaires pour X : 2, Y : 2.

Dans cet échantillon, l'association observée est positive (rho = 0.5556). H0 non rejetée au seuil ajusté de 5 %. Le non-rejet ne prouve pas l'absence de lien, notamment avec si peu d'annonces.

Analyse de sensibilité excluant uniquement les prix déjà signalés comme extrêmes en Phase 2 : n=6, rho=0.821, p brute=0.03333. Ces résultats secondaires ne déterminent pas la décision principale.

Confusions possibles : type de bien, commune, état, équipements, erreurs d'unité et sélection des annonces. L'association ne démontre pas un effet causal.

### H3-alt — Association entre nombre de pièces et loyer mensuel affiché

H0 : Absence d'association de rang (sous échangeabilité). H1 : Association non nulle.

Méthode : Spearman, permutation exacte des observations, rangs moyens en cas d'ex aequo. 5040 permutations; ex aequo supplémentaires pour X : 2, Y : 2.

Dans cet échantillon, l'association observée est positive (rho = 0.1481). H0 non rejetée au seuil ajusté de 5 %. Le non-rejet ne prouve pas l'absence de lien, notamment avec si peu d'annonces.

Analyse de sensibilité excluant uniquement les prix déjà signalés comme extrêmes en Phase 2 : n=6, rho=0.5374, p brute=0.2667. Ces résultats secondaires ne déterminent pas la décision principale.

Confusions possibles : type de bien, commune, état, équipements, erreurs d'unité et sélection des annonces. L'association ne démontre pas un effet causal.

## Corrélations et régressions descriptives

Les matrices Spearman et effectifs par paire se trouvent dans `results/statistics.json`. Les corrélations sur les dossiers fournis sont exploratoires et ne valident aucune relation de marché. Les ajustements log-log de la superficie et du prix total ou mensuel sont descriptifs; aucun intervalle ni test paramétrique de pente n'est présenté en raison des petits effectifs.

- Vente, prix total (DA) : n=3, pente log-log=0.916, R²=0.9785.
- Location, DA/mois : n=7, pente log-log=0.2763, R²=0.002632.

![Nuages et régressions](../results/figures/regressions.png)

![Corrélations](../results/figures/correlations.png)

## Limites et conclusion

Les données Lkeria se concentrent dans la région d'Alger, avec seulement quelques wilayas et de très petits groupes. Les prix extrêmes affectent les moyennes et les régressions. Les fichiers fournis restent de provenance incertaine et ne doivent pas être fusionnés avec les ventes ou locations connues. Les résultats renseignent les associations internes aux annonces disponibles; une collecte géographiquement stratifiée, des unités vérifiées et des caractéristiques plus complètes sont nécessaires pour déterminer les facteurs de prix à l'échelle nationale. Les tests sont exploratoires et ne permettent pas une causalité ni une généralisation au marché algérien.
