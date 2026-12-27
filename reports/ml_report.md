# Phase 7 — Apprentissage automatique après intégration des données originales

Current expansion (27 December): the original exploratory model remains unchanged. A separate default sale model was trained on 5,403 eligible records, with 4,542 training and 861 test records. Gradient Boosting test MAE 19,925,778 DZD, RMSE 35,762,265 DZD, R² 0.750096. The targets differ; no numerical improvement over the original exploratory model is claimed. See [dataset expansion report](dataset_expansion.md).

Le modèle exploratoire original utilise toujours les 10 000 enregistrements du fichier house_prices disponibles dans MySQL. L'utilisateur a confirmé l'absence de dictionnaire ou de provenance documentée et autorisé la cible exploratoire price_dzd. La transaction, la base du prix et l'interprétation des codes de type 0–2 sont inconnues. Le modèle de vente est distinct, avec 5 101 lignes real_estate rapprochées, 177 annonces Lkeria et 125 ventes Darrna éligibles. Les 3 180 lignes real_estate restantes ont une transaction et des unités non vérifiées. Les locations sont écartées des deux modèles.

Le partitionnement par groupes rapproche les fiches similaires à partir des attributs disponibles, sans utiliser le prix. Il donne 9 986 groupes et 7 999 lignes d'apprentissage, 2 001 de test. Les 14 paramètres utilisés sont la wilaya provisoire, le code de type, la superficie, le code de niveau de localisation, le score d'état, les pièces, salles de bains, étage, âge, ascenseur, parking, jardin, acte et distance au centre. La commune et l'état textuel, manquants dans ce fichier, sont écartés des entrées. Le ratio montant/surface n'est jamais une variable d'entrée.

Pour la cible originale, les quatre modèles sont comparés par validation croisée à cinq plis sur l'apprentissage uniquement. Gradient Boosting obtient la meilleure MAE de validation. Les performances de test sont les suivantes.

| Modèle | MAE DZD | RMSE DZD | R² | Erreur médiane DZD |
|---|---:|---:|---:|---:|
| Dummy | 14 147 851 | 24 055 226 | -0,132001 | 7 800 000 |
| Linéaire | 2 569 814 | 4 360 720 | 0,962800 | 1 473 022 |
| Forêt aléatoire | 2 898 960 | 4 994 486 | 0,951201 | 1 637 598 |
| Gradient Boosting | 2 097 488 | 3 529 121 | 0,975635 | 1 271 633 |

![Comparaison de performances](../results/figures/ml_comparison.png)

![Prix observés et estimés](../results/figures/ml_actual_predicted.png)

![Résidus](../results/figures/ml_residuals.png)

![Importance](../results/figures/ml_importance.png)

La superficie, la wilaya, le niveau de localisation, le code de type et le score d'état sont les caractéristiques les plus importantes selon les permutations sur le test. Ces relations sont cohérentes avec les associations descriptives de Phase 4 dans ce fichier et peuvent refléter la méthode inconnue de génération des données. Elles ne prouvent pas une causalité, la représentativité du marché ni la validité du modèle sur des ventes réelles. Aucun intervalle prédictif n'est fourni. Les API et l'interface font apparaître la portée exploratoire des montants.

La commande python -m ml.run_training régénère les deux modèles dans models/price_model.joblib et models/price_model_sale.joblib (ignorés par Git), ainsi que les métriques et figures. Les tests confrontent directement l'artefact sauvegardé aux prédictions REST et aux scores du jeu de test. Le rapport de correction détaille les effectifs, exclusions, résultats et vérifications.
