# Algerian Real Estate Observatory

University mini-project — Phases 1 and 2: Data Acquisition and Processing.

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

The processing report documents the missing-value comparison, joins, duplicate decisions, outlier method, feature definitions and validation outcomes. MySQL, Flask, the dashboard, statistical hypothesis tests and modeling belong to later phases.
