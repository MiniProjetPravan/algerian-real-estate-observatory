# Observatoire de l’immobilier en Algérie

## 1. Le cadre du projet

Mini-projet universitaire USTHB (2026), réalisé en équipe pour construire un observatoire Web du marché immobilier algérien. Le projet transforme des données immobilières collectées et fournies en indicateurs, visualisations interactives et estimations de prix.

**Problématique** — Quels sont les facteurs qui déterminent les prix de l’immobilier en Algérie, et comment varient-ils selon la localisation géographique, la superficie et les caractéristiques des biens immobiliers sur le marché immobilier algérien ?

[Consignes originales de l’enseignant](TEACHER_README.md) · [Dépôt de l’équipe](https://github.com/MiniProjetPravan/algerian-real-estate-observatory)

## 2. Le module concerné

**Programmation Avancée (PRAVAN).** Le mini-projet mobilise les technologies Web, les bases de données et l’analyse de données étudiées dans le module.

## 3. Les noms des étudiants

Équipe MiniProjetPravan.

- Chaabane Aymen
- Sahari Celina lydia
- Berkani Elissa
- Benamer ines maya
- Baaziz hiba tou allah

## 4. Les concepts clés utilisés

- Acquisition multicanal, qualité des données, déduplication, traçabilité, standardisation et appariement géographique.
- Prix affiché, prix médian, prix par mètre carré, surface, type de bien et séparation entre vente, location et transaction inconnue.
- Statistiques descriptives, corrélation de Spearman, test de Kruskal–Wallis, correction de Holm et régression.
- Apprentissage supervisé, validation croisée et séparation par groupes, MAE, RMSE et R².

| Technologie obligatoire | Utilisation réelle | Fichiers principaux |
|---|---|---|
| HTML | Structure de la SPA et formulaires | templates/index.html |
| CSS | Mise en page responsive, états et animations | static/css/style.css |
| JavaScript | Navigation, graphiques, filtres et estimation | static/js/app.js, charts.js, prediction.js |
| Python | Acquisition, traitement, analyse et apprentissage | acquisition/, processing/, analysis/, ml/ |
| Flask | Application et routes HTTP | app.py, backend/routes/ |
| MySQL | Stockage relationnel et requêtes | database/schema.sql, database/connection.py |
| REST Web Services | Ressources, agrégats, hypothèses et prédiction | backend/routes/, docs/api.md |
| AJAX | Requêtes asynchrones Fetch | static/js/api.js |
| SPA | Navigation et actualisation sans rechargement complet | static/js/navigation.js, app.js |

Chart.js et Leaflet sont livrés localement avec leurs licences. Le projet n’exige aucun framework frontend ni processus de compilation.

## 5. Les questions d’analyse posées

1. Les prix totaux affichés à la vente diffèrent-ils selon la wilaya ?
2. La superficie des terrains est-elle associée à leur prix affiché au m² ?
3. Les prix totaux affichés à la vente diffèrent-ils selon le type de bien ?

H1 et H3 utilisent le test de Kruskal–Wallis. H2 utilise la corrélation de Spearman bilatérale. Les trois tests actifs appliquent la correction de Holm au seuil de 5 %. Les locations et transactions inconnues restent séparées des ventes confirmées. Les associations ne permettent pas d’établir un effet causal.

## 6. La chaîne de collecte de données

| Méthode | Source et exécution | Données disponibles |
|---|---|---|
| Données ouvertes et fichiers fournis | acquisition/inspect_dataset.py ; CSV immobiliers locaux ; contours [Algeria Cities GeoJSON](static/data/README.md) sous licence MIT | 3 CSV immobiliers, 27 411 lignes ; contours de 58 wilayas |
| Web scraping | acquisition/scraper.py ; [Lkeria](https://www.lkeria.com/annonces/immobilier/) ; pagination, robots.txt, limitation et reprise | 682 lignes dans 5 collectes locales, avant rapprochement et déduplication |
| Consommation d’API | acquisition/api_collection.py ; [Open Admin Data Algeria](https://openadmindata.org/api/dz/) | Réponse JSON HTTP 200 vérifiée le 26 décembre 2026 ; 58 wilayas, 548 dairas, 1 541 communes |

Les contours et le référentiel administratif sont documentés dans les sources ouvertes. La provenance complète et les droits de redistribution des CSV immobiliers fournis ne sont pas établis. Les fichiers communaux, démographiques et économiques fournis complètent l’analyse (population de 2008). Les données originales sont conservées localement, sans modification.

Le traitement suit la chaîne suivante :

Collecte → fichiers bruts → nettoyage et harmonisation → intégration géographique → MySQL → analyse et apprentissage → services REST → SPA.

Les rapprochements Kaggle et Lkeria préservent les liens de provenance sans double comptage. Lkeria reste la source de scraping utilisée. Ouedkniss nécessite une autorisation écrite préalable pour la collecte automatisée. Toute nouvelle collecte doit respecter les conditions d’accès en vigueur, sans contournement.

### Installation et exécution après clonage

Prérequis : Python 3.12, MySQL 8 ou supérieur, Git. Les tests navigateur utilisent Playwright et Chrome/Chromium. Les dépendances Python sont figées dans requirements.txt.

```powershell
git clone https://github.com/MiniProjetPravan/algerian-real-estate-observatory.git
cd algerian-real-estate-observatory
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Sur macOS/Linux, utiliser `source .venv/bin/activate`. Si Python n’est pas accessible dans le PATH, utiliser le chemin de l’installation Python 3.12.

1. Démarrer MySQL et créer un compte local disposant des droits nécessaires à la création du schéma et aux imports dans une base dédiée. Copier .env.example vers .env une seule fois, puis renseigner DB_HOST, DB_PORT, DB_NAME, DB_USER et DB_PASSWORD avec les valeurs locales. Le port MySQL par défaut est 3306 ; l’instance de vérification locale utilisait 3307. Ne jamais versionner .env.
2. Restaurer les données locales nécessaires au résultat exact de 20 393 observations. Les fichiers bruts ne sont pas hébergés dans Git en raison de leurs droits de redistribution non établis. Les membres de l’équipe doivent récupérer les copies originales et les snapshots autorisés auprès de l’équipe, en conservant les noms et chemins suivants.

| Chemin local | Fichiers attendus |
|---|---|
| data/raw/open_data/ | algeria_house_prices.csv (10 000), algeria_realEstate_dataset.csv (10 305), annonces_final.csv (7 106) |
| data/raw/lkeria_20261226T133640192727Z/ | listings.csv (3), manifest/policy de collecte |
| data/raw/lkeria_20261226T133723906454Z/ | listings.csv (22), manifest/policy de collecte |
| data/raw/lkeria_20261227T093418586873Z/ | listings.csv (379), manifest/checkpoint |
| data/raw/lkeria_20261227T094307529289Z/ | listings.csv (192), manifest/checkpoint |
| data/raw/lkeria_20261227T094341538756Z/ | listings.csv (86), manifest/checkpoint |
| data/external/open_admin_data_20261226T133653918178Z/ | algeria_response.json, manifest.json, wilaya.csv, daira.csv, commune.csv |
| data/external/supplied_context/ | communes.csv (141), population.csv (48), economie.csv (48) |

Une nouvelle collecte est possible avec les scripts ci-dessous, mais elle crée un instantané différent. Le résultat historique exact nécessite les fichiers listés ci-dessus. Pour exécuter le profileur acquisition.inspect_dataset, placer également les deux premiers CSV d’origine à la racine.

```powershell
python -m acquisition.inspect_dataset
python -m acquisition.scraper --limit 3 --max-pages 1 --delay 3
python -m acquisition.api_collection
```

3. Régénérer les observations, initialiser la base dédiée, charger les données, vérifier l’intégrité et régénérer les résultats et les deux modèles locaux.

```powershell
python -m processing.run_processing --reference data/external/open_admin_data_20261226T133653918178Z
python -c "from database.connection import initialize; initialize()"
python -m database.load_data --reference data/external/open_admin_data_20261226T133653918178Z
python -m database.validate --reference data/external/open_admin_data_20261226T133653918178Z
python -m analysis.run_analysis
python -m analysis.active_hypotheses
python -m ml.run_training
```

Les commandes de traitement et d’analyse régénèrent également leurs exports historiques. Le chargement est transactionnel, utilise des requêtes paramétrées et évite les doublons. Choisir une base dédiée vide ou correspondant au même snapshot. Les modèles Joblib locaux et fichiers traités sont ignorés par Git et régénérés par les commandes ci-dessus.

4. Démarrer Flask.

```powershell
python app.py
```

Ouvrir [http://127.0.0.1:5000](http://127.0.0.1:5000). L’endpoint [/api/health](http://127.0.0.1:5000/api/health) vérifie la connexion MySQL. APP_HOST et APP_PORT peuvent être configurés localement. Les endpoints /api/statistics, /api/hypotheses, /api/map et /api/predict alimentent l’application. Les endpoints des biens, sources et export CSV restent disponibles via l’[API REST](docs/api.md).

### Tests

Installer Playwright dans l’environnement de développement. Si Chrome/Chromium n’est pas déjà installé, utiliser la commande Playwright pour installer Chromium.

```powershell
python -m pip install playwright==1.56.0
python -m playwright install chromium
python -m pytest -q
```

Pour utiliser une installation de Chrome/Edge spécifique, définir PLAYWRIGHT_BROWSER_PATH. La suite utilise la base MySQL restaurée et un serveur Flask temporaire en loopback. Elle couvre les scripts de collecte sans relancer le scraping, les API, les calculs statistiques, les modèles et le dashboard en navigateur. Les captures et journaux restent dans logs/browser/. La vérification technique finale a réussi **63 tests sur 63** avec MySQL et Chrome.

### Organisation

- acquisition/, processing/, database/ — collecte, traitement et stockage.
- analysis/, ml/ — analyses et prédiction.
- backend/, templates/, static/ — application Flask, REST et interface française.
- tests/ — tests automatisés ; results/ — résultats agrégés et figures.
- data/, models/, logs/ — données, modèles et journaux locaux, ignorés par Git.
- prompts/ — prompts enregistrés et modèle/version lorsqu’elle est connue.
- reports/, docs/ — documents existants et références.

## 7. Les résultats obtenus

### Données intégrées

- **20 393 biens uniques** sur 28 093 lignes d’entrée avant nettoyage et rapprochement.
- 7 206 ventes, 7 locations, 13 180 transactions inconnues. Les catégories inconnues restent explicites.
- 25 wilayas et 117 communes représentées ; 2 105 terrains conservés.
- Prix médian des 7 087 prix totaux de vente comparables : **35 500 000 DZD (3,55 milliards de centimes)**.

### Hypothèses actives

| Hypothèse | Effectif | Effet | p corrigée | Conclusion |
|---|---:|---:|---:|---|
| H1 — Wilaya | 6 997 | ε² = 0,0193 | 8,606 × 10⁻²⁹ | H₀ rejetée ; différences observées |
| H2 — Surface des terrains et prix au m² | 37 | ρ = −0,2734 | 0,1016 | H₀ non rejetée ; hypothèse non confirmée |
| H3 — Type de bien | 7 067 | ε² = 0,4225 | < 0,0001 | H₀ rejetée ; différences observées |

H2 ne démontre ni l’absence de relation ni un effet causal. Les faibles effectifs, la concentration géographique et la provenance incomplète limitent la généralisation. Les montants affichés ne sont pas nécessairement les prix effectivement conclus.

### Estimation de prix

| Modèle Gradient Boosting | Apprentissage | Test | MAE (DZD) | RMSE (DZD) | R² |
|---|---:|---:|---:|---:|---:|
| Ventes résidentielles confirmées | 4 542 | 861 | 19 925 778 | 35 762 265 | 0,7501 |
| CSV logements exploratoire | 7 999 | 2 001 | 2 097 488 | 3 529 121 | 0,9756 |

Les deux cibles restent distinctes. La seconde correspond au montant DZD fourni, dont la transaction et la base ne sont pas vérifiées. L’estimation résidentielle est indisponible pour les terrains. Les nombres et prix affichés conservent leurs valeurs DZD internes, avec affichage en millions/milliards de centimes.

### Application et documentation

Quatre sections accessibles : Vue d’ensemble, Analyse du marché, Hypothèses et Estimation du prix. Les filtres, cartes, graphiques, transitions et animations respectent les préférences de mouvement réduit. Les sources et données sous-jacentes sont toujours accessibles via REST.

- [Acquisition](reports/acquisition_report.md), [traitement](reports/processing_report.md), [base MySQL](reports/database_report.md)
- [Expansion des données](reports/dataset_expansion.md), [hypothèses actives](reports/dashboard_polish_report.md), [modèles](reports/ml_report.md)
- [API](docs/api.md), [interface](reports/final_visual_polish_report.md), [prompts](prompts/)
- Les rapports historiques documentent les étapes antérieures. Les résultats actuels sont dans results/active_hypotheses.json, results/statistics.json, results/ml_metrics.json et results/ml_metrics_sale.json.

### Déploiement sur Vercel

Vercel détecte Flask à partir de app.py et utilise Python 3.12. Le backend envoie les journaux vers la sortie du runtime sur Vercel. Pour rendre les API de données disponibles, provisionner une instance MySQL 8 accessible depuis Vercel, charger le snapshot traité avec les scripts de la section 6 et configurer DB_HOST, DB_PORT, DB_NAME, DB_USER et DB_PASSWORD dans les variables d'environnement Production du projet. Une adresse 127.0.0.1 désigne l'environnement de la fonction, et ne permet pas d'accéder à MySQL sur l'ordinateur de l'équipe. Redéployer après modification des variables, puis vérifier /api/health. Les deux modèles Joblib locaux doivent également être mis à disposition de la fonction à partir d'artefacts de confiance correspondant aux métadonnées d'entraînement. Les fichiers .env, données brutes et modèles locaux restent exclus du dépôt.
