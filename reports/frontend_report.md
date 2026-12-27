# Phase 6 — Interactive SPA dashboard report

Current expansion: the dashboard defaults to integrated sale metrics and offers both original and expanded sale models, linked-source filters and historical/contextual indicator panels. See [dataset expansion report](dataset_expansion.md).

Previous integration baseline: the earlier default was the original DZD source, with 19,885 observations. See [data integration correction](data_integration_fix.md) for that historical baseline.

## Implementation

The French single-page dashboard uses HTML5, CSS3, modular vanilla JavaScript and the Fetch API. Flask now serves `templates/index.html` and `static/` assets from the project root. The responsive layout contains the sidebar, shared filters, active filter chips, sale/rental price mode, loading and error states. Navigation is hash-based and keeps the document and filter state. Local Chart.js 4.4.9 and Leaflet 1.9.4 render the charts and geographic map without CDN requests during use; license files are included.

| Section | Implemented content |
|---|---|
| Vue d’ensemble | Total observations, distinct wilayas, average verified surface, median and mean selected transaction price, median unit price, geographic price bars, property-type doughnut, price histogram and quality counts. |
| Analyse géographique | Choropleth of 58 actual wilaya polygons; count/median price selector, zoom, territory tooltips, clickable wilayas, commune reference points and comparison table. |
| Analyse des superficies | Scatter plots of comparable total or per-m² prices and surface, descriptive log-log fit, Spearman coefficient and pair count, surface-band bars and correlation heatmap. |
| Caractéristiques | Price bars by type, room count and known condition; selectable additional characteristics and dynamic five-number-summary boxes with min/max whiskers, quartiles and median. |
| Hypothèses et résultats | All four audited Phase 4 tests, their question, motivation, H0/H1, method, sample size, effect, raw/adjusted p-values, decision, sensitivity, limitations and associated figure. Effect bars distinguish magnitude from significance. |
| Explorateur de données | Search across complete filtered results, sorting, page-size control and pagination, property detail dialog, full filtered CSV export. |
| Sources et méthodologie | Live source catalog, observation/reference counts, available dates, acquisition/processing/storage/analysis chain, coverage, price and provenance limitations. |

## Filters and API integration

Global filters cover wilaya, dependent commune, property type, transaction, minimum/maximum price and surface, rooms, condition, and date range. Price basis, source and geographic matching confidence are additional advanced filters. Active chips are individually removable; reset clears the shared filters and the explorer returns to page one. The explorer search is local to the explorer result set and does not redefine the analytical KPIs. All form values are passed through the existing validated API contract.

The dashboard consumes `/api/health`, `/api/properties`, `/api/properties/{record_id}`, `/api/properties/export.csv`, `/api/statistics`, `/api/wilayas`, `/api/communes`, `/api/property-types`, `/api/analysis/geographic`, `/api/analysis/surface`, `/api/analysis/property-types`, `/api/analysis/characteristics`, `/api/analysis/correlations`, `/api/hypotheses`, `/api/map`, `/api/sources`, `/api/analysis/summary`, and `/api/analysis/figures/{name}`.

Three necessary extensions were made to Phase 5:

1. `/api/statistics` now returns `surface.mean_m2` and surface observations, plus price histograms with SQL-computed logarithmic bins grouped by transaction, price basis and metric. This allows the displayed mean and histogram to cover the complete filtered population instead of the first page or scatter subset.
2. The shared `q` parameter supports literal substring search across stable record/listing IDs, raw and standardized type/location fields, source and reference region names. User values are bound and SQL LIKE metacharacters escaped.
3. `/api/properties/export.csv` writes all matching rows in the requested sort order through an unbuffered MySQL cursor and bounded temporary spool, with UTF-8 BOM, missing values preserved and formula-like text protected. This avoids hundreds of AJAX pagination requests. The exporter does not accept page/limit parameters.

There were no MySQL schema or row changes and no new hypothesis tests. `docs/api.md` records the extensions. The existing API price bases and Phase 4 cohort definitions remain in use. Requests are deduplicated by canonical URL with a short successful-response cache and shared in-flight promises; independent render revisions discard stale replies. Existing Chart.js instances are destroyed before replacement; missing/empty datasets show an explanatory placeholder.

## Analytical and cartographic fidelity

The current unfiltered total is 20,393 observations, including 7,206 sales, seven rentals and 13,180 unknown transactions. There are 7,144 comparable known-transaction amounts, 7,128 sale unit rates, seven rental rates and 17,165 standardized surfaces. The default total-sale median is 35,500,000 DZD (n=7,087), mean is 84,780,914.80 DZD, sale-unit median is 214,976.64 DZD/m² and overall mean surface is 261.08 m². The coverage is 25 matched reference wilayas and 117 communes; 824 observations lack wilaya IDs and 10,000 retain provisional-code status. These figures are provided by the live API, not constants in dashboard code.

The choropleth uses open MIT-licensed actual polygon geometry from [samdace/Algeria-Cities-GeoJson](https://github.com/samdace/Algeria-Cities-GeoJson), with all 58 shapes matched uniquely to the existing MySQL reference. The geometries retain their original coordinates; only labels and ID properties were normalized. Source names MENIAA/MEGHAIER were explicitly mapped to El Menia/El Meghaier. The shape file, source hash, crosswalk and original license are documented in [static/data/README.md](../static/data/README.md). The asset corresponds to the database's historical 58-wilaya nomenclature and is not an authoritative present-day territorial survey. Region colors represent observed count or comparable median price; no-price areas are neutral gray, not zero-priced. Commune interaction uses actual administrative reference points, not inferred coordinates or invented boundaries. Population density is unavailable and expressly identified as such.

Dynamic medians use consistent sale-total, sale-unit, monthly rent and monthly-rent-unit metrics. Price bars annotate the sample sizes; box whiskers display the actual min/max with Q1, median and Q3, and singletons are not given an implied distribution. Scatter uses positive, known prices and surfaces, with explicitly labelled log scales and flag colors for extreme values. The descriptive log-log fit uses the complete selected population with at least three varying complete pairs, even when rendered scatter points are limited. Correlation values and pair counts come from Phase 4's algorithm through the live API. The audited hypothesis cards and existing figures are marked as a precomputed snapshot unaffected by filters. The UI does not infer causal effects or pretend that advertised prices equal realized transaction prices.

## Historical Phase 6 browser and API tests

Date: 26 December 2026. The existing local MySQL 8.0.46 database, Flask 3.1.3, Python 3.12, Playwright 1.56.0 and the installed Google Chrome browser were used. The final `python -m pytest -q tests/test_api.py tests/test_dashboard_browser.py` run reported **49 passed in 31.94 s** (44 API tests and 5 real-browser tests). A preliminary Chrome smoke test also opened all seven sections successfully, verified 58 reference polygons and reported no console errors after suppressing the missing favicon request.

| Browser test scenario | Actual outcome |
|---|---|
| SPA navigation, charts, sale/rental mode, Phase 4 comparison, sources and figure dialog | All seven sections reached ready state, charts rendered, mode changed the monetary population while using cached responses, browser document and audited results preserved. |
| Map and dependent filters | Exactly 58 polygon features; price/count modes, zoom, clickable wilaya and commune reference markers verified; dependent communes updated. |
| Combined global filters, KPI updates and empty state | Actual villa query yielded one sale before an unavailable publication-date filter yielded zero; all global filters and reset checked. |
| Explorer navigation, sorting, search, detail and CSV | Page change and price sort matched API order; filtered search/detail matched the Ain Benian villa; full sale export contained 15 rows despite 10-row page size, searched export contained 1 row. |
| Loading, failure recovery, mobile | Loading state observed during intercepted request; intentionally mocked 503 produced French error/retry and successful recovery; 390×844 mobile overview and explorer had no document overflow; menu opened/closed correctly. |

The browser suite captures uncaught JavaScript errors and console errors. All five scenarios passed with no uncaught JavaScript errors or unexpected console errors; the deliberate HTTP 503 network error is expected and tested separately. Desktop viewport was 1440×1000 and mobile viewport 390×844. Screenshots were inspected for readability and layout and remain available locally under `logs/browser/` (ignored by Git). The test harness opens and stops its own temporary loopback server. A separate prior backend verification populated the database, and it was not mutated by frontend requests.

## Reproduction and limitations

From the project root with the existing MySQL instance and `.env` configured, run `python app.py` and visit `http://127.0.0.1:5000`. Chart.js, Leaflet and the selected geography GeoJSON are local static assets, so browser rendering requires no online CDN or basemap. For browser tests, install Playwright into the ignored local `.browser-tools` directory as described in the README; the test uses the installed Chrome/Chromium executable or `PLAYWRIGHT_BROWSER_PATH`.

The expanded dashboard reflects the remaining unknown transaction/price-unit definitions, geographic concentration, extreme advertised values, missing dates/characteristics and unavailable population density. Historical 2008 population and other supplied context are displayed separately. A provisional geographic match is indicated rather than treated as confirmed. Dashboard filters dynamically recalculate descriptive results only. Precomputed Phase 4 results need regeneration if the database snapshot changes. No credentials, MySQL storage, raw data, browser dependency packages or screenshots are included in Git.

The interactive observatory and its API contract are ready for Phase 7. This phase is limited to the requested SPA and related backend extensions.
