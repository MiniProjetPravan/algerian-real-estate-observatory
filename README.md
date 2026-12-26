# Algerian Real Estate Observatory

University mini-project — Phases 1–6: Data Acquisition, Processing, MySQL Storage, Statistical Analysis, Flask REST Backend and Interactive SPA.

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
- [Phase 4 analysis report (French)](reports/analysis_report.md)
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

The actual Phase 2 run retained 19,885 records from 20,330 inputs. The unknown transaction group and unverified currency/area units should be resolved before market price analysis. Statistical outliers remain flagged in the dataset. Geographic coordinates are administrative reference points.

The processing report documents the missing-value comparison, joins, duplicate decisions, outlier method, feature definitions and validation outcomes.

## Phase 3 — MySQL database

Requires MySQL 8.0 or newer, a running server, and a dedicated account permitted to create and load the project database. Phase 3 uses the local Phase 2 cleaned CSV and the complete geographic API snapshot. The schema creates five normalized tables for properties, sources, property types, wilayas and communes and a joined `property_details` view. Geographic coordinates are stored at the administrative level. Population and density are unavailable in the source.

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

With the existing MySQL server running and the local `.env` configured, install the updated dependencies and run:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m analysis.run_analysis
```

The command reads the `property_details` view, separates Lkeria sales and rentals by price basis, summarizes descriptive statistics and outputs exact permutation Spearman tests with Holm correction. The source `house_prices` is described separately because the underlying price basis and transaction type are unverified. The other supplied file has unverified price and area units. No assumption about sale or rental status is made for either supplied file.

The four exploratory tests use the small observed Lkeria sample. Geographic and property-type group tests, adjusted multiple regression and population density testing are unsupported with current verified data and are explained in the report. The generated files include `results/statistics.json`, `results/hypotheses.json`, five PNG figures and the French analysis report. The JSON and figures contain aggregate results and can be reused in later phases. No raw data, secrets or individual source identifiers are exported there.

### Phase 4 statistical audit

The audit retained the original test family and estimates, clarified the exchangeability null and selection limitations, expanded price availability and missing-value counts, and added regression influence diagnostics and pairwise sample sizes. No reliable inferential confidence intervals are reported for this convenience sample. To independently verify the JSON, SQL aggregates, exact p-values, Holm adjustment, regression diagnostics and generated figures, run after the analysis:

```powershell
.venv\Scripts\python.exe -m analysis.verify_analysis --reproduce
```

The `--reproduce` option reruns the analysis and compares all eight result/report files byte-for-byte before performing the independent checks. See [verification results](results/verification.json) and the [audit prompt](prompts/phase_04_verification.md).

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

The API reuses the Phase 3 connection, groups current MySQL price metrics by transaction and basis, and reads the audited Phase 4 results for the precomputed hypotheses and correlations. The filtered correlation endpoint uses the same population definitions for dynamic descriptive results. The API contract documents filtering, field types, pagination, sorting, price units, snapshot scope and error handling. The backend does not assume an unknown transaction or unit is verified.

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

The SPA uses HTML, CSS, modular vanilla JavaScript, Fetch, local Chart.js and Leaflet (no frontend build or framework). It offers overview KPIs, the geographic choropleth with 58 real wilaya polygons and commune reference points, surface/price scatter and descriptive fit, correlation heatmaps, characteristic and box-plot comparisons, audited hypothesis cards, a searchable paginated explorer with CSV export, and source/methodology panels. Global filters and navigation operate without a page reload. Sale and rental prices remain separate, and hypothesis results stay explicitly precomputed. The small Phase 4 samples and missing source values are visible in the dashboard.

The API adds aggregate mean surface and logarithmic histogram bins in `/api/statistics`, `q` for search and `/api/properties/export.csv` for the complete filtered explorer result. See [API documentation](docs/api.md). Third-party [library licenses](static/vendor/README.md) and [boundary provenance](static/data/README.md) are included. The map does not require online basemap tiles. Data provenance and unavailable population density remain as documented in earlier reports.

### Frontend tests

Run the API integration suite as before. The real-browser tests are optional development tests and require Playwright and Chrome/Chromium. For the tested Windows environment, the browser was already installed and Playwright was installed into the ignored local test directory:

```powershell
.venv\Scripts\python.exe -m pip install --target .browser-tools playwright==1.56.0
.venv\Scripts\python.exe -m pytest -q tests/test_api.py tests/test_dashboard_browser.py
```

Set `PLAYWRIGHT_BROWSER_PATH` to a different installed Chromium browser if necessary. The suite launches a temporary loopback Flask server using the existing MySQL data, exercises each SPA section and interactions, checks responsive desktop/mobile behavior and collects screenshots in the ignored `logs/browser/` directory. It stops its temporary server after testing.

## Phase 7 — Machine learning and price estimation

The target is the total residential sale asking price in DZD. With MySQL running, regenerate the eligibility assessment and, when the dataset supports it, train models:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m ml.run_training
```

The actual Phase 7 snapshot contains 19,885 rows, including 19,863 unknown transactions, 15 sales and 7 rentals. Of the 15 sales, 12 quote land prices per square metre, and one total-price listing is commercial. Only two verified residential sales remain (villa and duplex in Alger). The runner requires at least 50 eligible rows and 25 independent listing groups before attempting group-separated training, plus minimum split sizes. These are preliminary feasibility thresholds. It records the unavailable state and does not fit or serve a price estimator on the current data.

If enough verified observations are acquired, the training code compares Dummy, Linear, Random Forest and Gradient Boosting regressors with five-fold GroupKFold on a fixed training partition, tunes raw/log target treatment and tree parameters, selects by training CV MAE, and evaluates once on unseen listing groups. It exports the JSON metrics, permutation importance and four evaluation charts, and saves the selected pipeline locally in `models/price_model.joblib`. Joblib artifacts are excluded from Git and should only be loaded if generated locally by the project. Re-run training and restart Flask after updating the verified data.

The French SPA includes **Estimation du prix immobilier** (`/#estimation`). It uses the model metadata to populate the form and displays model readiness, evaluation metrics and limitations. With current data, a valid AJAX request returns HTTP 503 and displays the reason. No estimated price or evaluation metric is invented. See the [Phase 7 report](reports/ml_report.md) and [API documentation](docs/api.md).

```powershell
.venv\Scripts\python.exe -m pytest -q tests/test_ml.py tests/test_api.py tests/test_dashboard_browser.py
```

The ML tests verify the actual MySQL eligibility gate and the unavailable API. An isolated, explicitly artificial fixture also checks the executable four-model path, group splitting, reproducibility, saving/loading and API prediction consistency. Its temporary models and numerical results are never used by the observatory.
