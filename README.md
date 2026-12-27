# Algerian Real Estate Observatory

## Dataset expansion (27 December 2026)

The existing application now supports the supplied annonces_final.csv sale export and the separate commune, population and economic indicator CSVs. The user confirmed that prix_total is DZD, surface is m² and the export represents sales. Original records are preserved, matching Kaggle observations enrich their existing original record instead of inserting a second property, and matching Lkeria listing IDs are linked. The default dashboard price mode and prediction model use integrated residential sale data; the original exploratory model and price modes remain available. The database contains 20,393 unique properties (7,206 sales, 7 rentals, 13,180 unknown transactions), 25 linked wilayas and 117 communes. The median of 7,087 usable total-sale prices is 35,500,000 DZD. The default sale model is Gradient Boosting, trained on 4,542 and tested on 861 grouped records (MAE 19,925,778 DZD; RMSE 35,762,265 DZD; R² 0.750096). The original exploratory model is unchanged. The numerical results and reconciliation are in [dataset expansion report](reports/dataset_expansion.md).

To reproduce, obtain the four new original files (local, excluded from Git), copy annonces_final.csv into data/raw/open_data/, copy communes.csv, population.csv and economie.csv into data/external/supplied_context/, and restore the expanded Lkeria snapshots documented in the report. Use the existing API reference snapshot and rerun the processing, database, analysis, and ML commands below. The training command now regenerates both local model artifacts.

Ouedkniss extraction requires prior written authorization; see the expansion report. The permitted Lkeria scraper supports card-only sales, configurable limits, checkpointing and resumption, and bounded retry of transient failures. The supplied contextual indicators retain their vintage and unverified provenance.

The remaining 13,180 unknown transactions comprise the 10,000 house_prices rows and 3,180 unmatched real_estate rows. Neither original CSV identifies sale/rental, and price_type in real_estate denotes negotiation terms. Unknown records remain browsable but excluded from sale and rental metrics. The original model is explicitly exploratory. The Phase 8 submission work is paused. Its local drafts are preserved in logs/phase8_paused until the user requests resumption.


## Previous integration baseline (before the 27 December expansion)

At this earlier baseline, the dashboard defaulted to the original house_prices CSV amount (DZD; transaction and price basis unverified). The second original CSV contributes 9,863 property rows with independently labelled raw price/area values and known property categories. Lkeria supplied 22 supplementary listings in that baseline. At that time, all 19,885 observations were available to the explorer, maps, source counts and filters. The three original house property codes are preserved as source categories 0–2, with unknown definitions.

For this earlier baseline, the user authorized an exploratory model of the original price_dzd target. The target is not established as a total residential sale price. The model uses 10,000 records, split into 7,999 training and 2,001 test records by related listing groups. Gradient Boosting Regressor is selected using training cross-validation. Test MAE is 2,097,488 DZD, RMSE 3,529,121 DZD, R² 0.975635 and median absolute error 1,271,633 DZD. These metrics characterize prediction of the supplied file. The units of the second CSV and the transaction basis of the first cannot be assumed; supplementary scraped sales are incompatible with the primary target.

To reproduce the full correction using the existing MySQL server and original acquisition snapshots:

```powershell
.venv\Scripts\python.exe -m processing.run_processing
.venv\Scripts\python.exe -m database.run_database
.venv\Scripts\python.exe -m analysis.run_analysis
.venv\Scripts\python.exe -m analysis.verify_analysis --reproduce
.venv\Scripts\python.exe -m ml.run_training
.venv\Scripts\python.exe -m pytest -q tests/test_api.py tests/test_ml.py tests/test_dashboard_browser.py
.venv\Scripts\python.exe app.py
```

See the [reconciliation report](reports/data_integration_fix.md), [statistical report](reports/analysis_report.md), [ML report](reports/ml_report.md) and [recorded correction prompt](prompts/data_integration_fix.md). The following earlier phase descriptions provide historical context; the current corrected results and commands above supersede the earlier small-sample prediction status.


University mini-project — Phases 1–7: Data Acquisition, Processing, MySQL Storage, Statistical Analysis, Flask REST Backend, Interactive SPA and Machine Learning.

**Teacher's instructions** — [Original project README](TEACHER_README.md), imported from the teacher's Git repository with its history and original asset.

**Module** — Exact module title to be supplied by the team.

**Team** — MiniProjetPravan. Student names to be supplied by the team.

**Problématique** — Quels sont les facteurs qui déterminent les prix de l'immobilier en Algérie, et comment varient-ils selon la localisation géographique, la superficie et les caractéristiques des biens immobiliers sur le marché immobilier algérien ?

Key concepts for the observatory include open data, web scraping, REST API acquisition, geographic coverage, data quality and property price indicators. The proposed analytical questions concern differences by wilaya and commune, the relationship between property surface and price, and the association between property features and prices. Their hypotheses and statistical validation belong to later phases.

## Acquisition pipeline

| Step | Source | Local output |
|---|---|---|
| Inspect | Two supplied CSVs, unchanged at the project root | `reports/dataset_profile.json`, byte-identical local snapshots in `data/raw/open_data/` |
| Scrape | Public property listings on [Lkeria](https://www.lkeria.com/annonces/immobilier/) | `data/raw/lkeria_<UTC run>/listings.csv`, manifest and robots snapshot |
| Request API | [Open Admin Data Algeria API](https://openadmindata.org/api/dz/) | `data/external/open_admin_data_<UTC run>/` (exact response, three CSV tables and manifest) |

### Requirements

Python 3.12 was used for verification. From the project directory, create a virtual environment and install the dependencies.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If `python` is unavailable on Windows, substitute the full path of your Python installation or use `py -3.12` if the Windows launcher is configured. On macOS/Linux, activate the environment or use `.venv/bin/python` in the examples.

### Reproduce Phase 1

1. Place the two original CSV files (`algeria_house_prices.csv` and `algeria_realEstate_dataset.csv`) at the project root. These files were supplied locally and their original download sites and licenses are unknown. The profiler is read-only.
2. Install the requirements and run a small sample with the environment's Python.

```powershell
.venv\Scripts\python.exe -m acquisition.run_collection --limit 3 --max-pages 1
```

3. After inspecting the resulting manifest and CSV, optionally request a larger bounded collection.

```powershell
.venv\Scripts\python.exe -m acquisition.scraper --limit 22 --max-pages 2 --delay 3
```

Each command can also be run independently.

```powershell
.venv\Scripts\python.exe -m acquisition.inspect_dataset
.venv\Scripts\python.exe -m acquisition.scraper --limit 3 --max-pages 1
.venv\Scripts\python.exe -m acquisition.api_collection
```

The scraper follows actual pagination links and uses at least three seconds between consecutive requests. It checks `robots.txt` before visiting listings, honors additional declared delay requirements, and stops on access denial, rate limiting, redirects or a challenge. Review the [Lkeria legal notice](https://www.lkeria.com/Mentions-Legales.html) and robots policy before future collections because they can change. There are no accounts, personal contact fields or CAPTCHA-solving services involved. Prices and units reflect the source as displayed. Missing fields are blank.

The API endpoint returns the complete administrative dataset in one document, so there is no API pagination. CSVs include the provider's administrative IDs, parent hierarchy and geographic coordinates. Keep the provider's original response and attribution with the exports. The supplied API vintage has 58 wilayas. The candidate numeric wilaya code requires crosswalk verification before joins.

All live acquisitions create timestamped directories and retain their own manifests. An unsuccessful collector exits nonzero and saves the error/partial data, when possible. Logs are under `logs/`. The combined runner continues to independent steps, then exits nonzero if a step failed. Internet access is required for the scraper and API.

## Project layout

```text
acquisition/       Python acquisition commands and shared utilities
data/raw/          original listing extracts and policy snapshots (local)
data/external/     geographic API responses and tables (local)
processing/        Python cleaning, transformation, integration and validation
database/          MySQL schema, connection, loader and SQL validation
analysis/          descriptive analysis, exploratory tests and visualisations
backend/           Flask blueprints, read-only services and API utilities
templates/         French SPA entry point
static/            CSS, JavaScript, local Chart.js/Leaflet assets and wilaya polygons
tests/             API integration tests using MySQL and Phase 4 exports
docs/              REST API contract and examples
results/           aggregate JSON statistics and static figures
data/processed/    cleaned properties, transaction subsets and audit files (local)
logs/              collection diagnostics (local)
prompts/           AI prompt records
reports/           data profile and acquisition report
```

The initial CSVs, collected datasets, logs, credentials and virtual environments are excluded from Git. Preserve the local originals and run snapshots separately for reproducibility. Before adding additional files, inspect `git status --short` and `git count-objects -vH` to keep the project under 20 MB.

## Documentation

- [Acquisition report](reports/acquisition_report.md)
- [Machine-readable dataset profile](reports/dataset_profile.json)
- [Phase 1 AI prompt](prompts/phase_01.md)
- [Git setup AI prompt](prompts/git_setup.md)
- [Phase 2 processing report](reports/processing_report.md)
- [Phase 2 AI prompt](prompts/phase_02.md)
- [Phase 3 database report](reports/database_report.md)
- [Phase 3 AI prompt](prompts/phase_03.md)
- [Historical Phase 4 analysis report (French)](reports/analysis_report.md)
- [Phase 4 AI prompt](prompts/phase_04.md)
- [Phase 5 backend report](reports/backend_report.md)
- [REST API documentation](docs/api.md)
- [Phase 5 AI prompt](prompts/phase_05.md)
- [Phase 6 frontend report](reports/frontend_report.md)
- [Phase 6 AI prompt](prompts/phase_06.md)

The completed Phase 1 runs inspected 20,305 supplied CSV rows, obtained 22 distinct Lkeria listing IDs and acquired 2,147 geographic reference entities. Detailed quality findings appear in the acquisition report.

## Phase 2 — Reproduce processing

Install the updated requirements and run the following command from the project root after Phase 1 data is available.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m processing.run_processing
```

The runner uses the original snapshots under `data/raw/open_data/`, all Lkeria listing snapshots, and the latest complete geographic API snapshot. Use `--reference data/external/<snapshot-directory>` to specify the reference explicitly. Input hashes are checked for preservation.

Outputs in `data/processed/` are regenerated locally and excluded from Git because the input data's provenance and reuse rights remain unverified.

- `properties_cleaned.csv` — unified property observations with source references, original units, standardized values, geographic match confidence and quality flags.
- `properties_sale.csv`, `properties_rental.csv`, `properties_unknown.csv` — separate transaction groups.
- `removed_records.csv` — repeated and invalid observations retained with exclusion reasons.
- `geographic_review.csv` — candidate code joins and unresolved/ambiguous commune matches.

The expanded run retained 20,393 records from 28,093 property inputs, preserving all 19,885 records from the original Phase 2 run. The unknown transaction group and unverified currency/area units should be resolved before market price analysis. Statistical outliers remain flagged in the dataset. Geographic coordinates are administrative reference points.

The processing report documents the missing-value comparison, joins, duplicate decisions, outlier method, feature definitions and validation outcomes.

## Phase 3 — MySQL database

Requires MySQL 8.0 or newer, a running server, and a dedicated account permitted to create and load the project database. Phase 3 uses the local Phase 2 cleaned CSV and the complete geographic API snapshot. The expanded schema creates nine tables: properties, sources, types, wilayas, communes, property source links, historical wilaya population, commune context and economic indicators, with a joined property_details view. Geographic coordinates are stored at the administrative level. Open Admin Data does not provide population density. The expansion supplies historical 2008 population and additional contextual CSVs independently.

Install dependencies, copy `.env.example` to `.env` if it does not already exist, and enter your local MySQL user and password. Never commit `.env`. Existing environment variables override the local file. Use the server's actual port and a dedicated database name.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
# After filling in the local connection settings:
.venv\Scripts\python.exe -m database.run_database
```

The runner initializes the schema, loads the tables in foreign-key order, validates stored values and aggregates, repeats the import to verify idempotence, and tests key constraints and transaction rollback. `--reference` selects the same geographic API snapshot used in Phase 2. `--batch-size` controls parameterized insert batches. Existing records that are outside the provided snapshot cause a rollback instead of silent removal.

To independently load or validate the database after initialization:

```powershell
.venv\Scripts\python.exe -m database.load_data
.venv\Scripts\python.exe -m database.validate
```

`database/queries.sql` contains named SQL statements for totals, price averages and medians, price-per-square-metre summaries, geographic/type distributions, surface and property characteristic comparisons, and parameterized price filters. Sale and rental prices are grouped by actual price basis and transaction. Unknown transaction or unit records are excluded from comparable price metrics.

For the local Phase 3 verification, an isolated MySQL 8.0.46 instance was initialized in `.mysql-local/data`, bound to `127.0.0.1:3307` with a dedicated project account. The local `.env` is already configured for that instance. If it is stopped, restart it from the project folder in a separate PowerShell terminal (requires the same installed MySQL binary):

```powershell
$mysql = 'C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqld.exe'
$localData = Join-Path (Get-Location) '.mysql-local\data'
$localLog = Join-Path (Get-Location) '.mysql-local\server.log'
& $mysql --no-defaults "--datadir=$localData" --port=3307 --bind-address=127.0.0.1 --mysqlx=OFF "--log-error=$localLog"
```

Run this only if the existing local instance is stopped and you still have its data directory. For a different workstation, use its own configured MySQL server and `.env`. Local database files, private credentials, processed data and validation logs stay outside Git. See the database report for verified execution results.

## Phase 4 — Statistical analysis

Run `python -m analysis.run_analysis` with the local MySQL server. The updated analysis reads all integrated observations and produces nine source-specific cohorts, including the original DZD amounts and ratio, the second CSV raw amounts, and the supplementary sale and rental populations. The historical analysis is preserved for reproducibility. The active dashboard and hypothesis endpoint use exactly three tests on confirmed sales: total-price differences by wilaya and type (Kruskal–Wallis), and the historical association between land surface and advertised price per square metre (Spearman). Holm correction is applied across the active family; the original historical adjustment remains documented. The land association is not established at the 5% threshold. Reproduce them with `python -m analysis.active_hypotheses`. Conditional bootstrap intervals and the adjusted log-price HC3 regression are available for the original DZD cohort. The five static visualizations and JSON reports are reproduced from the database. The provenance and transaction basis of the original source remain unverified, so population-wide conclusions are unavailable.

Run `python -m analysis.verify_analysis --reproduce` to independently check the SQL cohorts, descriptive and correlation calculations, test family results, regression coefficients and byte-identical exports. See [verification results](results/verification.json).

## Phase 5 — Flask backend and REST API

Ensure the Phase 3 MySQL server is running and `.env` has valid `DB_*` settings. Install the updated dependencies and start the local backend from the project root.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

The default local URL is `http://127.0.0.1:5000`. `/` serves the SPA dashboard and `/api/health` verifies MySQL connectivity. `APP_HOST`, `APP_PORT`, `API_MAX_LIMIT` (1–100) and `API_CORRELATION_LIMIT` are configurable via environment variables. Keep `.env` private. The server is read-only and binds to loopback by default.

Example requests:

```text
GET /api/health
GET /api/properties?wilaya=Alger&property_type=Villa&transaction_type=sale&min_surface=80
GET /api/statistics?transaction_type=sale
GET /api/analysis/geographic?level=commune
GET /api/analysis/correlations?transaction_type=rental&population=rent_monthly
GET /api/hypotheses
GET /api/analysis/summary
GET /api/map?level=wilaya
```

The API reuses the Phase 3 connection, groups current MySQL price metrics separately by source, transaction and basis, and reads the three active hypothesis results and the existing Phase 4 correlations. The filtered correlation endpoint uses the same population definitions for dynamic descriptive results. The API contract documents filtering, field types, pagination, sorting, price units, snapshot scope and error handling. The backend does not assume an unknown transaction or unit is verified.

Run the integration suite against the actual MySQL database and Phase 4 artifacts:

```powershell
.venv\Scripts\python.exe -m pytest -q tests/test_api.py
```

The integration tests cover all endpoint families, validated filters, exact detail identifiers, catalog counts, SQL-backed KPIs, Phase 4 numerical equivalence, pagination, input errors and simulated database/snapshot failures. The frontend consumes the documented read-only endpoints and aggregate figures.

## Phase 6 — Interactive French dashboard

With the existing MySQL instance running and `.env` configured, start Flask and open [http://127.0.0.1:5000](http://127.0.0.1:5000).

```powershell
.venv\Scripts\python.exe app.py
```

The SPA uses HTML, CSS, modular vanilla JavaScript, Fetch, local Chart.js and Leaflet (no frontend build or framework). It offers overview KPIs, the geographic choropleth with 58 real wilaya polygons and commune reference points, surface/price scatter and descriptive fit, correlation heatmaps, characteristic and box-plot comparisons, audited hypothesis cards, four primary sections with four overview KPIs, market analytics, hypotheses and estimation; search, pagination, CSV export and source metadata remain available through REST endpoints. Global filters and navigation operate without a page reload. The current default is integrated sale prices; the original CSV, raw amounts and supplementary rental modes remain separate. Hypothesis results are explicitly precomputed. The expanded sale cohort, smaller rental sample and missing source values are visible in the dashboard.

The API adds aggregate mean surface and logarithmic histogram bins in `/api/statistics`, `q` for search and `/api/properties/export.csv` for the complete filtered explorer result. See [API documentation](docs/api.md). Third-party [library licenses](static/vendor/README.md) and [boundary provenance](static/data/README.md) are included. The map does not require online basemap tiles. Data provenance and unavailable population density remain as documented in earlier reports.

### Frontend tests

Run the API integration suite as before. The real-browser tests are optional development tests and require Playwright and Chrome/Chromium. For the tested Windows environment, the browser was already installed and Playwright was installed into the ignored local test directory:

```powershell
.venv\Scripts\python.exe -m pip install --target .browser-tools playwright==1.56.0
.venv\Scripts\python.exe -m pytest -q tests/test_api.py tests/test_dashboard_browser.py
```

Set `PLAYWRIGHT_BROWSER_PATH` to a different installed Chromium browser if necessary. The suite launches a temporary loopback Flask server using the existing MySQL data, exercises each SPA section and interactions, checks responsive desktop/mobile behavior and collects screenshots in the ignored `logs/browser/` directory. It stops its temporary server after testing.

## Phase 7 — Machine learning and price estimation

Two models are available: the default expanded residential sale model predicts a total asking price in DZD, and the original house_prices model predicts price_dzd with undocumented transaction and price basis. Train it offline with `python -m ml.run_training`. The runner preserves categorical type codes and provisional wilaya IDs, selects features on training data, groups related rows and compares the four requested models on a fixed split. Its local Joblib artifact is ignored by Git; regenerate from the database. The prediction form exposes the applicable source code labels and optional characteristics, and shows the model's held-out metrics and limitations. The estimated amount/surface ratio is numerical; its interpretation as an actual sale rate is unverified.

The expanded sale model includes 5,101 matched real_estate rows, 177 Lkeria sale listings and 125 Darrna-labelled sales after eligibility checks. Unknown transaction rows and rentals are excluded from it. The original model remains restricted to its own separate cohort. See the correction report above.

## Interface refinement

Four main sections, with market sub-tabs and secondary technical details. The explorer and sources sections were removed from the client navigation; their REST endpoints and data remain available. Prices use millions and milliards of centimes with DZD equivalents; filter inputs accept all three units and convert to DZD. Terrain remains visible in all property categories and statistical analyses; residential estimation is unavailable for land. See [interface refinement report](reports/interface_refinement_report.md).

See [dashboard polish report](reports/dashboard_polish_report.md) for the current hypothesis selection, decisions and verification. The prior interface refinement report records the previous snapshot.
