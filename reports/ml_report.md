# Phase 7 — Apprentissage automatique et estimation immobilière

## Objectif et données réellement disponibles

La cible demandée est le prix total affiché en DZD d’un bien résidentiel proposé à la vente. La Phase 7 lit le référentiel MySQL existant, sans modifier les données ni les résultats des phases antérieures.

L’exécution sur les données MySQL a identifié **19 885 observations**. La sélection séquentielle est la suivante.

| Étape | Lignes restantes | Exclusions |
|---|---:|---|
| MySQL | 19 885 | — |
| Vente déclarée | 15 | 19 863 transactions inconnues et 7 locations |
| Prix total de vente | 3 | 12 annonces de terrain au m² |
| Type résidentiel | 2 | 1 local commercial |
| Contrôles de prix, surface, géographie et doublons | 2 | 0 |

![Éligibilité](../results/figures/ml_eligibility.png)

Les deux observations sont un duplex de 168 m², 5 pièces à Dely Ibrahim (85 millions DZD) et une villa de 340 m², 7 pièces à Ain Benian (120 millions DZD). Elles se situent dans la wilaya d’Alger et représentent deux groupes distincts. Les fichiers fournis ne documentent pas le type de transaction ni la base du prix. Les valeurs extrêmes légitimes restent conservées.

| Variable candidate | Disponibles sur 2 |
|---|---:|
| Wilaya, commune, type, superficie, pièces | 2 chacune |
| État, étage, salles de bains, âge, ascenseur, parking, jardin/terrasse, distance au centre | 0 chacune |
| Densité de population | Indisponible dans la source géographique |

Avec deux observations, l’asymétrie du prix n’est pas estimable. Une division unique donnerait au mieux un seul bien d’apprentissage et un seul bien de test. Elle ne permet ni une validation croisée, ni un R² de test, ni une comparaison fiable des erreurs. Les différents types sont chacun représentés par une seule observation.

## Méthodologie implémentée

La chaîne refuse l’entraînement en dessous de 50 observations éligibles et 25 groupes indépendants, puis exige au moins 30 lignes d’apprentissage, 10 lignes de test et 5 groupes de test. Ces seuils sont des critères minimaux de faisabilité adoptés provisoirement, sans garantie de représentativité. Le futur échantillon doit être enrichi et diversifié.

- Cible strictement limitée au prix total DZD. Aucune variable dérivée du prix ne figure dans les entrées.
- Contrôles des unités, transactions, catégories résidentielles, correspondances administratives, champs incohérents et doublons signalés. Répétitions d’identifiants supprimées. Regroupement conservateur transitif par commune/wilaya/type et surfaces voisines à 5 %, indépendamment des prix. Une séparation par groupes protège des ressemblances observables, mais l’identité de biens distincts ne peut être garantie sans adresses fiables.
- Partition GroupShuffleSplit avec graine 42, test indépendant. Caractéristiques facultatives retenues si elles varient et sont renseignées dans au moins la moitié des lignes d’apprentissage.
- Pipeline Scikit-learn avec ColumnTransformer, imputation médiane, standardisation numérique, encodage OneHot et imputation catégorielle. Les transformations sont ajustées dans chaque pli.
- Cinq plis GroupKFold pour comparer les modèles par MAE. Recherche bornée des paramètres des arbres et comparaison des cibles brute/logarithmique, puis choix du modèle le plus simple à moins de 1 % de la meilleure MAE de validation. Le test n’intervient pas dans le choix.
- Évaluation finale MAE, RMSE, R² et erreur absolue médiane. Analyse par wilaya, type et tranches de prix définies sur l’apprentissage, pour au moins dix observations par groupe. Importance par permutation sur le test indépendant, avec 15 répétitions.
- Enregistrement Joblib local et métadonnées du jeu de données, du modèle et des plages observées à l’apprentissage.

## Résultats de la Phase 7

| Modèle | Apprentissage | MAE | RMSE | R² | Erreur absolue médiane |
|---|---|---:|---:|---:|---:|
| Dummy Regressor | Non exécuté | — | — | — | — |
| Linear Regression | Non exécuté | — | — | — | — |
| Random Forest Regressor | Non exécuté | — | — | — | — |
| Gradient Boosting Regressor | Non exécuté | — | — | — | — |

Le contrôle d’éligibilité a produit le statut `insufficient_data`, avec **0 ligne d’apprentissage et 0 ligne de test**. Aucun modèle ni figure d’évaluation prédictive n’a été produit pour les données réelles. La figure d’éligibilité montre la sélection réelle. Les métriques sont nulles dans `results/ml_metrics.json`; `results/feature_importance.json` signale l’absence d’importance mesurable. Les graphiques de prédictions, de résidus, de comparaison et d’importance sont générés automatiquement lors d’un futur entraînement autorisé par les données.

### Lien avec la Phase 4

La Phase 4 a observé une association positive entre surface et prix total sur trois ventes incluant un local commercial (ρ = 1, p exacte = 0,1667, p Holm = 0,5). Cette analyse exploratoire ne démontre pas un effet général. Les deux ventes résidentielles actuelles ne permettent pas de vérifier la généralisation de cette association ni d’établir une importance prédictive des caractéristiques. Les effets géographiques, la condition du logement et la densité de population restent non estimables. L’importance des variables, lorsqu’elle sera calculée, ne démontrera pas une causalité.

## API et interface

Les routes GET `/api/model/metrics`, `/api/model/features` et `/api/model/importance` exposent les métadonnées et le résultat d’éligibilité. POST `/api/predict` vérifie les champs et les plages observées; une requête admissible reçoit aujourd’hui HTTP 503 avec un message clair. Les champs facultatifs deviennent disponibles selon les caractéristiques retenues. La section SPA « Estimation du prix immobilier » utilise AJAX, affiche les effectifs, les limites et l’absence d’estimation; le formulaire se limite aux communes et catégories observées. Une fois un modèle local entraîné, la prédiction fournit le prix total et le prix au m². Aucun intervalle de prédiction n’est fourni.

## Reproductibilité et suites

Exécuter `python -m ml.run_training` depuis la racine avec l’environnement MySQL existant et les dépendances installées. Le modèle local est ignoré par Git. Le rapport et les fichiers JSON documentent la réalité des données. L’interface et l’API sont utilisables pour constater l’état du modèle. Le passage à une estimation exploitable exige davantage d’annonces de ventes résidentielles aux prix totaux vérifiés, avec diversité de types et localisations. Les prix restent des montants affichés, sans valeur d’expertise immobilière officielle.

## Vérifications exécutées

La suite complète a terminé avec **54 tests réussis en 61,73 secondes**. Les 44 tests REST des phases antérieures, 6 tests Chrome (dont formulaire, requête AJAX, erreur 503 attendue, absence d’erreur JavaScript et écran mobile), ainsi que 4 tests ML ont validé l’intégration. Le contrôle MySQL a été répété avec le même contenu et les mêmes effectifs. Les tests ML vérifient également le regroupement des annonces proches et le rejet des entrées non admissibles. Un jeu artificiel isolé, limité aux tests techniques, permet de vérifier le fonctionnement des quatre pipelines, la séparation des groupes, la reproductibilité des scores de test, Joblib et l’égalité des réponses API avec la prédiction directe. Aucun résultat de ce jeu de test n’est publié ni utilisé pour estimer les prix réels.
