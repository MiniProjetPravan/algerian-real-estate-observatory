# Phase 4 — Analyse statistique exploratoire

## Problématique et questions

Quels sont les facteurs qui déterminent les prix de l'immobilier en Algérie, et comment varient-ils selon la localisation géographique, la superficie et les caractéristiques des biens immobiliers sur le marché immobilier algérien ?

Les questions portent sur les écarts géographiques et les types de biens, l'association entre superficie et prix, et les caractéristiques des biens. Les montants Lkeria sont des **prix affichés**; les prix effectivement conclus ne sont pas observés.

## Population étudiée

La base MySQL contient 19,885 observations. Répartition par source : house_prices (10,000), real_estate (9,863), lkeria (22).

Les ventes et locations Lkeria sont analysées séparément. Les fichiers fournis ont une provenance inconnue, un type de transaction non documenté et, pour le second CSV, des unités non vérifiées. Le premier CSV est décrit séparément, sans l'assimiler à des transactions réelles. Le second est exclu des statistiques monétaires et surfaciques. Les six montants de vente de 1 DA/m² ont été convertis en valeurs manquantes SQL NULL en Phase 2 (prix de substitution suspects); aucune valeur chère n'est supprimée des tests principaux. Aucun remplissage des valeurs manquantes n'est effectué.

## Statistiques descriptives

| Population | n prix | Moyenne | Médiane | Écart-type | Q1 | Q3 |
|---|---:|---:|---:|---:|---:|---:|
| Vente, prix total (DA) | 3 | 73 666 666,67 | 85 000 000,00 | 52 918 175,83 | 50 500 000,00 | 102 500 000,00 |
| Vente, DA/m² | 9 | 203 541 226,27 | 352 941,18 | 470 643 096,38 | 160 000,00 | 505 952,38 |
| Terrains à vendre, tarif DA/m² | 6 | 305 092 500,00 | 160 000,00 | 563 278 169,22 | 152 500,00 | 322 540 000,00 |
| Location, DA/mois | 7 | 285 969 285,71 | 150 000,00 | 755 816 609,82 | 105 000,00 | 675 000,00 |
| Location, DA/m²/mois | 7 | 2 198 697,73 | 1 117,02 | 5 814 443,17 | 748,94 | 1 576,92 |
| CSV house_prices, montant DZD, base inconnue | 10000 | 27 908 558,00 | 20 405 000,00 | 22 952 920,51 | 14 010 000,00 | 31 900 000,00 |

L'écart-type est celui de l'échantillon (diviseur n−1; indéfini pour n=1). Les quartiles utilisent l'interpolation linéaire des rangs. Les médianes et quartiles sont préférables pour décrire le centre des distributions très asymétriques. Les montants affichés extrêmes restent inclus; les écarts entre moyenne et médiane signalent notamment une forte sensibilité à ces valeurs.

### Disponibilité et qualité des prix

| Population | Annonces/lignes | Prix disponibles | Prix absents | Prix de substitution | Prix signalés > 1 Md DA |
|---|---:|---:|---:|---:|---:|
| Vente, prix total (DA) | 3 | 3 | 0 | 0 | 0 |
| Vente, DA/m² | 15 | 9 | 6 | 6 | 1 |
| Terrains à vendre, tarif DA/m² | 12 | 6 | 6 | 6 | 1 |
| Location, DA/mois | 7 | 7 | 0 | 0 | 1 |
| Location, DA/m²/mois | 7 | 7 | 0 | 0 | 1 |
| CSV house_prices, montant DZD, base inconnue | 10000 | 10000 | 0 | 0 | 0 |

Les populations peuvent se recouvrir : trois annonces de vente sans suffixe de prix ont été interprétées comme des prix totaux en Phase 2; leurs tarifs par m² sont calculés à partir de la surface. Les six tarifs de terrain exploitables affichés directement au m² complètent ce groupe. La méthode de construction du tarif est donc liée au type de bien dans cet échantillon. Les 22 annonces Lkeria n'ont pas de drapeau IQR évalué en Phase 2 (groupes trop petits). L'absence de ce drapeau n'est pas une preuve d'absence d'anomalie.

![Histogrammes des prix](../results/figures/histogrammes.png)

### Localisation et types de biens

**Vente, DA/m²** — 3 wilayas et 11 communes dans les annonces, dont 2 wilayas et 9 communes avec un prix exploitable.

| wilaya_name | n prix | Médiane |
|---|---:|---:|
| Alger | 8 | 405 042,02 |
| Blida | 0 | — |
| Tipaza | 1 | 85 000,00 |

| commune_name | n prix | Médiane |
|---|---:|---:|
| Ain Benian | 1 | 352 941,18 |
| Ben Aknoun | 1 | 457 142,86 |
| Birkhadem | 0 | — |
| Bougara | 0 | — |
| Bouzareah | 1 | 150 000,00 |
| Cheraga | 1 | 160 000,00 |
| Dely Ibrahim | 1 | 505 952,38 |
| Douira | 1 | 430 000 000,00 |
| Fouka | 1 | 85 000,00 |
| Herraoua | 1 | 1 400 000 000,00 |
| Ouled Fayet | 1 | 160 000,00 |

| type_code | n prix | Médiane |
|---|---:|---:|
| commercial | 1 | 457 142,86 |
| duplex | 1 | 505 952,38 |
| land | 6 | 160 000,00 |
| villa | 1 | 352 941,18 |

**Location, DA/m²/mois** — 2 wilayas et 5 communes dans les annonces, dont 2 wilayas et 5 communes avec un prix exploitable.

| wilaya_name | n prix | Médiane |
|---|---:|---:|
| Alger | 6 | 957,45 |
| Béjaïa | 1 | 1 153,85 |

| commune_name | n prix | Médiane |
|---|---:|---:|
| Alger Centre | 1 | 15 384 615,38 |
| Bejaia | 1 | 1 153,85 |
| Cheraga | 2 | 957,45 |
| Dar El Beida | 1 | 2 000,00 |
| Ouled Fayet | 2 | 600,00 |

| type_code | n prix | Médiane |
|---|---:|---:|
| apartment | 1 | 1 153,85 |
| building | 1 | 2 000,00 |
| commercial | 1 | 15 384 615,38 |
| villa_floor | 4 | 748,94 |

L'ensemble des annonces étudiées couvre 4 wilayas du référentiel de 58 wilayas. Alger représente 18/22 annonces et 14/16 annonces avec un prix exploitable dans ces groupes. L'échantillon ne permet donc pas une comparaison géographique représentative du marché national.

Dans les boîtes à moustaches ci-dessous, chaque point représente une valeur disponible; n=1 indique simplement un prix individuel (aucune distribution estimable); les groupes sans prix disponible sont absents des graphiques mais présents dans les tableaux. L'axe des prix est logarithmique.

![Comparaisons géographiques et types](../results/figures/comparaisons.png)

![Couverture géographique](../results/figures/couverture.png)

### Caractéristiques et loyer mensuel

| Pièces | n prix | Médiane (DA/mois) |
|---|---:|---:|
| 1.0 | 1 | 150 000,00 |
| 3.0 | 2 | 1 000 037 500,00 |
| 4.0 | 2 | 105 000,00 |
| 5.0 | 1 | 150 000,00 |
| 10.0 | 1 | 1 200 000,00 |

L'état des biens n'est pas renseigné dans les annonces Lkeria. Les autres caractéristiques et effectifs sont fournis dans le JSON descriptif; les catégories de la source house_prices demeurent exploratoires.

## Hypothèses et méthodologie

H1 géographique et H3 type ne disposent pas d'effectifs suffisants dans plusieurs groupes comparables : côté vente, huit prix au m² à Alger et un seul à Tipaza; les terrains ont six prix, tandis que trois autres types en ont un seul chacun. Côté location, six à Alger et un à Béjaïa; trois types ont un seul prix. Un Kruskal-Wallis ou une ANOVA ne serait pas probant. H1-alt porte donc sur la taille des terrains et leur tarif au m² afin d'étudier la variation du prix unitaire au sein d'une même catégorie. H2 compare la superficie aux montants totaux des ventes ou aux loyers mensuels afin d'étudier la taille et le budget affiché à bases distinctes. H3-alt porte sur les pièces et le loyer mensuel, caractéristique de l'espace intérieur et de la capacité du bien. H4 nécessiterait un échantillon plus grand, des mesures fiables de condition et plusieurs groupes géographiques; H5 est impossible car la densité de population est absente.

Les tests exacts de permutation de la corrélation de Spearman utilisent les rangs moyens, tiennent compte des ex aequo et évitent les approximations asymptotiques avec ces petits effectifs. La p-valeur est la proportion des n! appariements équiprobables dont rho est au moins aussi grand que le rho observé pour H2, ou dont |rho| est au moins aussi grand pour les tests bilatéraux. La nullité de la corrélation seule ne suffit pas à justifier cette permutation : H0 suppose l'échangeabilité des appariements. Les tests utilisent uniquement les paires complètes et des variables non constantes; la normalité et l'égalité de variances ne sont pas requises. Les identifiants d'annonces sont uniques, mais ne démontrent ni l'indépendance des biens ou annonceurs ni l'échangeabilité. Les p-valeurs sont donc exactes pour la distribution conditionnelle de permutation, sous cette hypothèse, et restent exploratoires. Les directions de H2 suivent la question positive posée. Les alternatives H1-alt et H3-alt sont bilatérales. Le coefficient rho est une taille d'effet descriptive; aucun intervalle de confiance inférentiel n'est présenté, faute de prélèvement représentatif et avec des effectifs de 3 à 7. Seuil familial de 5 %, correction de Holm sur les quatre tests principaux, y compris les deux tests liés aux mêmes locations. Les analyses de sensibilité restent secondaires.

Références de méthode : [SciPy — test de permutation, appariements](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.permutation_test.html), [SciPy — corrélation de Spearman](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html).

| Hypothèse | n | rho | p exacte | p Holm | Décision |
|---|---:|---:|---:|---:|---|
| H1-alt | 6 | -0,4638 | 0,3944 | 0,7889 | H0 non rejetée |
| H2-vente | 3 | 1,0000 | 0,1667 | 0,5000 | H0 non rejetée |
| H2-location | 7 | 0,5556 | 0,1016 | 0,4063 | H0 non rejetée |
| H3-alt | 7 | 0,1481 | 0,7579 | 0,7889 | H0 non rejetée |

### H1-alt — Association entre superficie et tarif affiché au m² des terrains à vendre

H0 : Les appariements sont échangeables : toutes les permutations du prix conditionnellement aux valeurs observées de la variable explicative (la superficie) sont équiprobables dans ce groupe. H1 : Association monotone positive ou négative entre la superficie et le tarif affiché au m² des terrains.

Méthode : Spearman, permutation exacte des observations, rangs moyens en cas d'ex aequo. 6/12 paires complètes; 284/720 permutations au moins aussi extrêmes; ex aequo supplémentaires pour X : 0, Y : 1.

Dans cet échantillon, l'association observée est négative (rho = -0,4638). H0 non rejetée au seuil ajusté de 5 %. Le non-rejet ne prouve pas l'absence de lien, notamment avec si peu d'annonces.

Analyse de sensibilité excluant uniquement le drapeau `extreme_price_screen` préexistant en Phase 2 (montant affiché supérieur à 1 milliard DA) : n=5, rho=-0,1539, p brute=0,8333. Ce seuil n'identifie pas toutes les anomalies potentielles. Ces tests secondaires non corrigés ne déterminent pas la décision principale.

Confusions possibles : type de bien, commune, état, équipements, erreurs d'unité et sélection des annonces. L'association ne démontre pas un effet causal.

### H2-vente — Association positive entre superficie et prix total affiché à la vente

H0 : Les appariements sont échangeables : toutes les permutations du prix conditionnellement aux valeurs observées de la variable explicative (la superficie) sont équiprobables dans ce groupe. H1 : Association monotone positive entre la superficie et le prix total affiché.

Méthode : Spearman, permutation exacte des observations, rangs moyens en cas d'ex aequo. 3/3 paires complètes; 1/6 permutations au moins aussi extrêmes; ex aequo supplémentaires pour X : 0, Y : 0.

Dans cet échantillon, l'association observée est positive (rho = 1,0000). H0 non rejetée au seuil ajusté de 5 %. Le non-rejet ne prouve pas l'absence de lien, notamment avec si peu d'annonces.
Avec trois observations et six permutations, la plus petite p-valeur unilatérale possible est 1/6 : ce test ne peut pas rejeter H0 au seuil de 5 % et reste descriptif-exploratoire.

Analyse de sensibilité excluant uniquement le drapeau `extreme_price_screen` préexistant en Phase 2 (montant affiché supérieur à 1 milliard DA) : n=3, rho=1,0000, p brute=0,1667. Ce seuil n'identifie pas toutes les anomalies potentielles. Ces tests secondaires non corrigés ne déterminent pas la décision principale.

Confusions possibles : type de bien, commune, état, équipements, erreurs d'unité et sélection des annonces. L'association ne démontre pas un effet causal.

### H2-location — Association positive entre superficie et loyer mensuel affiché

H0 : Les appariements sont échangeables : toutes les permutations du prix conditionnellement aux valeurs observées de la variable explicative (la superficie) sont équiprobables dans ce groupe. H1 : Association monotone positive entre la superficie et le loyer mensuel affiché.

Méthode : Spearman, permutation exacte des observations, rangs moyens en cas d'ex aequo. 7/7 paires complètes; 512/5040 permutations au moins aussi extrêmes; ex aequo supplémentaires pour X : 2, Y : 2.

Dans cet échantillon, l'association observée est positive (rho = 0,5556). H0 non rejetée au seuil ajusté de 5 %. Le non-rejet ne prouve pas l'absence de lien, notamment avec si peu d'annonces.

Analyse de sensibilité excluant uniquement le drapeau `extreme_price_screen` préexistant en Phase 2 (montant affiché supérieur à 1 milliard DA) : n=6, rho=0,8210, p brute=0,0333. Ce seuil n'identifie pas toutes les anomalies potentielles. Ces tests secondaires non corrigés ne déterminent pas la décision principale.

Confusions possibles : type de bien, commune, état, équipements, erreurs d'unité et sélection des annonces. L'association ne démontre pas un effet causal.

### H3-alt — Association entre nombre de pièces et loyer mensuel affiché

H0 : Les appariements sont échangeables : toutes les permutations du prix conditionnellement aux valeurs observées de la variable explicative (le nombre de pièces) sont équiprobables dans ce groupe. H1 : Association monotone positive ou négative entre le nombre de pièces et le loyer mensuel affiché.

Méthode : Spearman, permutation exacte des observations, rangs moyens en cas d'ex aequo. 7/7 paires complètes; 3820/5040 permutations au moins aussi extrêmes; ex aequo supplémentaires pour X : 2, Y : 2.

Dans cet échantillon, l'association observée est positive (rho = 0,1481). H0 non rejetée au seuil ajusté de 5 %. Le non-rejet ne prouve pas l'absence de lien, notamment avec si peu d'annonces.

Analyse de sensibilité excluant uniquement le drapeau `extreme_price_screen` préexistant en Phase 2 (montant affiché supérieur à 1 milliard DA) : n=6, rho=0,5374, p brute=0,2667. Ce seuil n'identifie pas toutes les anomalies potentielles. Ces tests secondaires non corrigés ne déterminent pas la décision principale.

Confusions possibles : type de bien, commune, état, équipements, erreurs d'unité et sélection des annonces. L'association ne démontre pas un effet causal.

## Corrélations et régressions descriptives

Les matrices Spearman et effectifs par paire se trouvent dans `results/statistics.json`. Chaque corrélation est calculée sur ses paires complètes, avec au moins trois valeurs appariées et une variation suffisante des deux variables (aucune corrélation calculable si une variable est constante dans ces paires). Les effectifs peuvent donc différer et ne constituent pas tous le même sous-échantillon; la carte thermique indique n. Les corrélations sur les dossiers fournis sont exploratoires et ne valident aucune relation de marché. Les ajustements utilisent les moindres carrés sur log(prix) = a + b·log(surface); R² est sur cette échelle, pas sur les prix en DA. La pente b décrit l'association proportionnelle interne à l'échantillon. Les résidus et leviers évaluent la stabilité descriptive, sans établir la linéarité, l'indépendance, l'homoscédasticité ou la normalité des erreurs. Avec ces effectifs, ces hypothèses ne peuvent pas être vérifiées de façon convaincante. Aucun intervalle de confiance ni test paramétrique de pente n'est présenté.

| Population | n | Pente log-log | R² log-log | ddl résiduels | Écart-type résiduel log | Levier max. | Plage des pentes en retirant 1 observation | Pente sans drapeau > 1 Md |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Vente, prix total (DA) | 3 | 0,9160 | 0,9785 | 1 | 0,2233 | 0,9388 | 0,4891 à 1,0647 | 0,9160 |
| Location, DA/mois | 7 | 0,2763 | 0,0026 | 5 | 4,0070 | 0,7183 | -0,3000 à 1,2112 | 1,2112 |

Les ajustements après retrait d'une observation quantifient l'influence descriptive des cas individuels; leurs plages ne sont pas des intervalles de confiance. Les régressions de vente reposent sur trois biens de types différents et un seul degré de liberté résiduel; le R² élevé ne constitue pas une validation de modèle. Les régressions de location mêlent des types et communes hétérogènes et leur pente peut changer de signe selon l'annonce retirée. Les retraits ne changent pas les modèles principaux. Voir aussi [NIST — diagnostics de régression](https://itl.nist.gov/div898/software/dataplot/refman1/ch3/fit.pdf).

L'annonce extrême de location exerce une forte influence sur l'ajustement. Sans le drapeau supérieur à 1 milliard, la pente passe de 0,2763 à 1,2112 et R² de 0,0026 à 0,7926. La p-valeur de rang brute de la sensibilité est de 0,0333. Elle ne détermine pas la décision du test principal corrigé; la conclusion est très sensible à cette annonce.

![Nuages, régressions et résidus](../results/figures/regressions.png)

![Corrélations](../results/figures/correlations.png)

## Limites et conclusion

Les données Lkeria se concentrent dans la région d'Alger, avec seulement quelques wilayas et de très petits groupes; aucun échantillonnage national probabiliste n'a été effectué. Les prix extrêmes affectent les moyennes et les régressions (un tarif de terrain à 430 millions DA/m² dans l'instantané audité, par exemple, demeure élevé même en dehors du drapeau à 1 milliard DA). Les fichiers fournis restent de provenance incertaine et ne doivent pas être fusionnés avec les ventes ou locations connues. Les résultats renseignent les associations internes aux annonces disponibles; une collecte géographiquement stratifiée, des unités vérifiées et des caractéristiques plus complètes sont nécessaires pour déterminer les facteurs de prix à l'échelle nationale. Nombre de rejets au seuil familial de 5 % : 0. Les tests sont exploratoires et ne permettent pas une interprétation causale ni une généralisation au marché algérien.

## Audit de la Phase 4

La vérification du 26 décembre 2026 a confirmé la reproductibilité de la version initiale sur les huit fichiers de résultats et de rapport, puis apporté les corrections suivantes aux points identifiés.

| Point vérifié | Constat et correction |
|---|---|
| Tests et valeurs p | Les quatre tests exacts et la correction de Holm sont valides conditionnellement à H0. Toutes les valeurs ont été vérifiées sans changer les tests ni les décisions. |
| Formulation des hypothèses | La nullité d'un coefficient ne suffit pas à définir la distribution exacte. H0 précise désormais l'échangeabilité, et H1 la direction. |
| Données et qualité | Aucun calcul de prix avec un prix de substitution. Les effectifs et drapeaux non évalués ont été ajoutés; les statistiques séparent les unités, les populations et les catégories manquantes. |
| Régressions et intervalles | Les pentes et R² étaient exacts; résidus, leviers, retrait unitaire et sensibilité au seuil de Phase 2 ont été ajoutés. Aucun intervalle inférentiel fiable n'est disponible. |
| Graphiques et exports | Les graphiques indiquent les points isolés, les n par paire et les prix repérés comme extrêmes; les décomptes sont entiers. Les JSON signalent explicitement les intervalles absents. |
| Exigences pédagogiques | Quatre tests exploratoires (dont un test de vente à n=3 incapable de rejeter H0 à 5 %), description séparée vente/location, rapport en français, cinq figures et une commande de reproduction. H1/H3 ont des remplaçants justifiés; H4/H5 ne sont pas identifiables ici. |

La vérification indépendante est enregistrée dans [verification.json](../results/verification.json) par `python -m analysis.verify_analysis --reproduce` après le pipeline. Elle compare les calculs à des requêtes SQL, des tests exacts SciPy et des ajustements par algèbre linéaire, et vérifie les fichiers exportés ainsi que leurs empreintes SHA-256. Sur l'instantané audité, les résultats principaux et de sensibilité du commit `540073e` ont été retrouvés à l'identique : 19 885 lignes MySQL, six cohortes descriptives, quatre tests principaux avec leurs sensibilités, 140 cellules de corrélation et cinq images vérifiées. La validation de la Phase 3 a également confirmé les valeurs persistées par rapport aux fichiers préparés. Le rapport, les JSON et les graphiques sont régénérés à l'identique sur le même instantané MySQL et le même environnement logiciel.
