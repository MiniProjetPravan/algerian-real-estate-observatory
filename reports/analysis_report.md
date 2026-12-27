# Analyse statistique — intégration des sources originales

Les 20,393 observations MySQL incluent les deux CSV originaux, les annonces Lkeria et annonces_final. Les populations sont séparées selon les unités et la base du prix. Le montant price_dzd du fichier house_prices constitue la cible exploratoire principale, de provenance et de transaction non vérifiées. Les codes de types restent des codes, et les wilayas sont des correspondances provisoires. Les montants originaux non rapprochés restent bruts ; les lignes rapprochées de annonces_final sont des ventes en DZD et m² selon confirmation du fournisseur.

| Population | n prix | Moyenne | Médiane | Q1 | Q3 |
|---|---:|---:|---:|---:|---:|
| supplied_unknown_basis | 10000 | 27 908 558,00 | 20 405 000,00 | 14 010 000,00 | 31 900 000,00 |
| supplied_ratio | 10000 | 205 889,25 | 196 406,10 | 151 722,82 | 252 970,17 |
| real_estate_raw | 9863 | 329 074 125 238 595,12 | 28 000 000,00 | 11 000 000,00 | 85 000 000,00 |
| sale_total | 7087 | 84 780 914,80 | 35 500 000,00 | 15 500 000,00 | 92 000 000,00 |
| sale_per_m2 | 7128 | 526 058,63 | 214 976,64 | 141 666,67 | 311 703,88 |
| sale_advertised_rate | 50 | 39 275 570,00 | 82 500,00 | 46 250,00 | 230 000,00 |
| sale_land_rate | 39 | 50 301 500,00 | 60 000,00 | 42 500,00 | 195 000,00 |
| rent_monthly | 7 | 285 969 285,71 | 150 000,00 | 105 000,00 | 675 000,00 |
| rent_per_m2_month | 7 | 2 198 697,73 | 1 117,02 | 748,94 | 1 576,92 |

supplied_ratio = montant DZD / surface m², base initiale inconnue. real_estate_raw = prix brut en unité inconnue. Aucune conversion non documentée.

## Hypothèses et résultats

Les quatre hypothèses CSV constituent une famille Holm à 5 %. Les quatre tests complémentaires constituent une famille distincte, avec permutation exacte lorsque n ≤ 9 et approximation asymptotique autrement. Les p-valeurs asymptotiques et intervalles bootstrap sont conditionnels à l'indépendance des lignes, non démontrée. Les p-valeurs affichées 0 correspondent à un sous-flux numérique en double précision, pas à une probabilité exactement nulle. Les valeurs extrêmes ne sont pas retirées automatiquement.

| Test | n | rho / epsilon² | p | p Holm | IC 95 % rho | Décision |
|---|---:|---:|---:|---:|---|---|
| H1-CSV | 10000 | 0,1961 | 0,0000 | 0,0000 | — | H0 rejetée |
| H2-CSV | 10000 | 0,7864 | 0,0000 | 0,0000 | [0.7781054550157387, 0.7951691682030932] | H0 rejetée |
| H3-CSV | 10000 | 0,7539 | 0,0000 | 0,0000 | [0.7449923953883774, 0.7650614529805821] | H0 rejetée |
| H4-CSV | 10000 | 0,1571 | 2,626e-56 | 2,626e-56 | [0.14074655871435815, 0.17649699706878966] | H0 rejetée |
| H1-alt | 37 | -0,2734 | 0,1016 | 0,3048 | — | H0 non rejetée |
| H2-vente | 7078 | 0,7968 | 0,0000 | 0,0000 | — | H0 rejetée |
| H2-location | 7 | 0,5556 | 0,1016 | 0,3048 | — | H0 non rejetée |
| H3-alt | 7 | 0,1481 | 0,7579 | 0,7579 | — | H0 non rejetée |

### H1-CSV — Différences de montants DZD selon la wilaya (codes provisoires)

H0 : Les distributions du montant sont identiques dans les groupes de wilaya. H1 : Au moins une distribution diffère.

Kruskal-Wallis (rangs, p asymptotique). Taille d'effet epsilon² descriptive ; provenance et échantillonnage inconnus.

### H2-CSV — Association entre superficie et montant DZD

H0 : Absence d'association monotone (rho = 0). H1 : Association monotone positive ou négative.

Spearman, p asymptotique bilatérale. Bootstrap percentile (300 rééchantillonnages, graine 42), conditionnel à l'hypothèse de lignes indépendantes.

### H3-CSV — Association entre nombre de pièces et montant DZD

H0 : Absence d'association monotone (rho = 0). H1 : Association monotone positive ou négative.

Spearman, p asymptotique bilatérale. Bootstrap percentile (300 rééchantillonnages, graine 42), conditionnel à l'hypothèse de lignes indépendantes.

### H4-CSV — Association entre score d’état (code source) et montant DZD

H0 : Absence d'association monotone (rho = 0). H1 : Association monotone positive ou négative.

Spearman, p asymptotique bilatérale. Bootstrap percentile (300 rééchantillonnages, graine 42), conditionnel à l'hypothèse de lignes indépendantes.

### H1-alt — Association entre superficie et tarif affiché au m² des terrains à vendre

H0 : Les appariements sont échangeables : toutes les permutations du prix conditionnellement aux valeurs observées de la variable explicative (la superficie) sont équiprobables dans ce groupe. H1 : Association monotone positive ou négative entre la superficie et le tarif affiché au m² des terrains.

Spearman, p asymptotique. Indépendance, échangeabilité et représentativité non établies ; aucun intervalle inférentiel fiable n'est présenté.

### H2-vente — Association positive entre superficie et prix total affiché à la vente

H0 : Les appariements sont échangeables : toutes les permutations du prix conditionnellement aux valeurs observées de la variable explicative (la superficie) sont équiprobables dans ce groupe. H1 : Association monotone positive entre la superficie et le prix total affiché.

Spearman, p asymptotique. Indépendance, échangeabilité et représentativité non établies ; aucun intervalle inférentiel fiable n'est présenté.

### H2-location — Association positive entre superficie et loyer mensuel affiché

H0 : Les appariements sont échangeables : toutes les permutations du prix conditionnellement aux valeurs observées de la variable explicative (la superficie) sont équiprobables dans ce groupe. H1 : Association monotone positive entre la superficie et le loyer mensuel affiché.

Spearman, permutation exacte des observations, rangs moyens en cas d'ex aequo. Indépendance, échangeabilité et représentativité non établies ; aucun intervalle inférentiel fiable n'est présenté.

### H3-alt — Association entre nombre de pièces et loyer mensuel affiché

H0 : Les appariements sont échangeables : toutes les permutations du prix conditionnellement aux valeurs observées de la variable explicative (le nombre de pièces) sont équiprobables dans ce groupe. H1 : Association monotone positive ou négative entre le nombre de pièces et le loyer mensuel affiché.

Spearman, permutation exacte des observations, rangs moyens en cas d'ex aequo. Indépendance, échangeabilité et représentativité non établies ; aucun intervalle inférentiel fiable n'est présenté.

## Régressions

| Population | n | Pente log-log | R² |
|---|---:|---:|---:|
| supplied_unknown_basis | 10000 | 1,1242 | 0,6991 |
| sale_total | 7078 | 0,8884 | 0,5560 |
| rent_monthly | 7 | 0,2763 | 0,0026 |

Régression ajustée sur le CSV : n=10000, R²=0,9952. OLS log-prix, erreurs robustes HC3, IC conditionnels 95 %.
Elle contrôle la superficie, les caractéristiques, les codes de type et la wilaya. Les coefficients représentent des associations conditionnelles et ne prouvent aucun effet causal.

| Variable | Coefficient | p | IC 95 % |
|---|---:|---:|---|
| intercept | 12,0253 | 0,0000 | 11,9974 à 12,0532 |
| surface_m2 | 0,9365 | 0,0000 | 0,9298 à 0,9432 |
| rooms | 0,0003 | 0,7200 | -0,0013 à 0,0019 |
| bathrooms | 0,0159 | 1,783e-43 | 0,0136 à 0,0181 |
| floor | -0,0063 | 2,704e-190 | -0,0067 à -0,0059 |
| building_age_years | -0,0043 | 0,0000 | -0,0044 à -0,0042 |
| condition_score | 0,0685 | 0,0000 | 0,0672 à 0,0699 |
| location_tier | 0,1182 | 0,0000 | 0,1167 à 0,1196 |
| has_legal_deed | 0,1652 | 0,0000 | 0,1624 à 0,1680 |
| distance_to_center_km | -0,0078 | 8,698e-238 | -0,0083 à -0,0074 |
| has_parking | 0,0421 | 0,0000 | 0,0401 à 0,0441 |
| has_elevator | 0,1018 | 0,0000 | 0,0992 à 0,1044 |
| has_garden_or_terrace | 0,0604 | 0,0000 | 0,0579 à 0,0628 |
| type_code_house_code_1 | 0,0973 | 0,0000 | 0,0939 à 0,1008 |
| type_code_house_code_2 | 0,2254 | 0,0000 | 0,2192 à 0,2315 |
| wilaya_name_Annaba | -0,3674 | 0,0000 | -0,3714 à -0,3634 |
| wilaya_name_Biskra | -0,8106 | 0,0000 | -0,8175 à -0,8037 |
| wilaya_name_Blida | -0,3311 | 0,0000 | -0,3350 à -0,3273 |
| wilaya_name_Boumerdès | -0,4511 | 0,0000 | -0,4554 à -0,4468 |
| wilaya_name_Béjaïa | -0,2868 | 0,0000 | -0,2909 à -0,2827 |
| wilaya_name_Constantine | -0,7256 | 0,0000 | -0,7293 à -0,7220 |
| wilaya_name_El Tarf | -1,0105 | 0,0000 | -1,0192 à -1,0017 |
| wilaya_name_Jijel | -0,8925 | 0,0000 | -0,9005 à -0,8844 |
| wilaya_name_Mostaganem | -0,2276 | 0,0000 | -0,2326 à -0,2226 |
| wilaya_name_Oran | -0,2098 | 0,0000 | -0,2127 à -0,2069 |
| wilaya_name_Sidi Bel Abbès | -0,7746 | 0,0000 | -0,7803 à -0,7689 |
| wilaya_name_Sétif | -0,5081 | 0,0000 | -0,5121 à -0,5041 |
| wilaya_name_Tipaza | -0,2754 | 0,0000 | -0,2798 à -0,2711 |
| wilaya_name_Tizi Ouzou | -0,5935 | 0,0000 | -0,5986 à -0,5884 |
| wilaya_name_Tlemcen | -0,6157 | 0,0000 | -0,6207 à -0,6107 |

## Visualisations

![histogrammes](../results/figures/histogrammes.png)

![comparaisons](../results/figures/comparaisons.png)

![couverture](../results/figures/couverture.png)

![regressions](../results/figures/regressions.png)

![correlations](../results/figures/correlations.png)

## Limites

Les relations internes au fichier fourni peuvent refléter un processus de génération inconnu. Elles ne démontrent pas des prix de vente réels ni des effets de marché. Les valeurs brutes non documentées restent séparées. Les ventes normalisées de différentes sources sont réunies, avec limites de provenance et représentativité. Les annonces Lkeria restent un complément contextualisé. La population 2008 des anciennes wilayas est disponible comme contexte historique ; la densité et les dates individuelles restent indisponibles. L'audit indépendant vérifie les calculs et les fichiers.
