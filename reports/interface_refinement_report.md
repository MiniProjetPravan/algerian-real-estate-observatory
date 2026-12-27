# Dashboard refinement (historical snapshot)

The current UI and three-test selection are recorded in [dashboard polish](dashboard_polish_report.md). This report preserves the previous implementation and its verified results.

## Interface

The SPA retains its existing Flask REST, MySQL and vanilla JavaScript architecture. The primary navigation contains five destinations with three market sub-tabs. The overview shows four KPIs. Supporting histograms, quality details, characteristic comparisons and model diagnostics are available on demand. The property explorer and source panel remain accessible. No database or model target was changed.

Prices are presented as millions or milliards of centimes, with DZD in parentheses; raw unknown units remain explicitly unknown. Filters accept DZD, millions of centimes (×10,000) and milliards of centimes (×10,000,000) and submit DZD to the API. Sale and rental bases remain distinct. The central functions in static/js/utils.js supply cards, listing tables, charts, maps, prediction results and model metrics.

## Terrain reconciliation

The original real-estate CSV contained 2,127 terrain rows and annonces_final.csv 1,635. Raw snapshots are preserved. Normalisation already maps Terrain to land, and cleaning clears inconsistent room counts on land without discarding the listing. The cleaned CSV and MySQL preserve 2,105 land records, including 2,039 from real_estate, 48 from Lkeria and 18 from Darrna. 1,580 of these have Kaggle source links, so counting those links again would duplicate listings. There are 1,646 confirmed land sales and 459 land records with unknown transaction. The prior type chart aggregated less frequent categories as Autres; the new distribution exposes every category and the market price chart no longer truncates categories with comparable prices. The residential prediction model deliberately excludes land.

| Property type | Before | After |
|---|---:|---:|
| Appartement | 3129 | 3129 |
| Immeuble | 152 | 152 |
| Bungalow | 7 | 7 |
| Local commercial | 1133 | 1133 |
| Duplex | 447 | 447 |
| Usine | 7 | 7 |
| Code logement 0 | 6944 | 6944 |
| Code logement 1 | 1559 | 1559 |
| Code logement 2 | 1497 | 1497 |
| Terrain | 2105 | 2105 |
| Bureau | 5 | 5 |
| Studio | 238 | 238 |
| Carcasse | 362 | 362 |
| Villa | 2686 | 2686 |
| Niveau de villa | 6 | 6 |
| Hangar | 100 | 100 |
| Non renseigné | 16 | 16 |
| Total | 20393 | 20393 |

Transactions remain 7,206 sales, 7 rentals and 13,180 unknown. Land has 1,601 total-sale records, 1,586 in Alger, and 1,598 positive, usable prices in H3. The sample is heavily concentrated in Alger, with limited land-specific features (zoning, road access, servicing, title). It does not justify a reliable general-purpose land estimator. Existing residential and exploratory models remain unchanged, because their targets/features and eligible records did not change. Land estimation is explicitly unavailable.

## Active statistical analysis

Reproduce with python -m analysis.active_hypotheses using MySQL. Tests use confirmed comparable total sale prices only; positive prices and positive complete surfaces are required when applicable. Group comparisons require at least ten observations per group. Significance is evaluated at 5% with Holm adjustment across three tests. Figures are presented in billions of centimes. Historical analysis exports are retained for reproducibility, outside the active hypothesis endpoint.

| Hypothesis | Method | n | Effect | Holm-adjusted p | Decision |
|---|---|---:|---:|---:|---|
| H1 Geographic location | Kruskal–Wallis | 6997 | ε² 0.019328 | 4.303 × 10⁻²⁹ | Reject H0 |
| H2 Surface | Spearman | 7078 | ρ 0.796793 | < 0.0001 | Reject H0 |
| H3 Property type | Kruskal–Wallis | 7067 | ε² 0.422486 | < 0.0001 | Reject H0 |

H2 and H3 asymptotic p-values underflow floating-point precision. Geography shows a small effect, surface a strong positive association, and type a substantial distributional difference. Results are observational and can be confounded by characteristics and source composition. The uneven geographic coverage and undocumented sampling limit generalization.

## Mandatory technologies

| Technology | Purpose | Implementation | Verification |
|---|---|---|---|
| HTML | Semantic interface | templates/index.html | Browser navigation and controls |
| CSS | Styling, responsive layouts | static/css/style.css | Desktop and mobile browser checks |
| JavaScript | Interactions and charts | static/js/app.js, charts.js | Dynamic rendering and console checks |
| Python | Processing and statistical logic | processing/, analysis/ | Actual dataset-derived exports |
| Flask | HTTP/backend framework | backend/ | API integration tests |
| MySQL | Persistent storage | database/, backend/services/db.py | SQL reconciliation and API checks |
| REST | Resources, filters, predictions | backend/routes/ | Endpoint integration tests |
| AJAX | Asynchronous data exchange | static/js/api.js | Fetch requests and filter updates |
| SPA | Navigation without reload | static/js/navigation.js | Browser test verifies one navigation entry |

## Remaining limitations

Unknown transaction types and code interpretations remain as previously documented. The application analyses asking/source amounts, and does not establish causality or realized sale prices. Historical reports document previous snapshots; the active report and endpoint define the current three hypotheses. Phase 8 remains paused.

## Test results and repository

The complete pytest suite passed with 62 tests in 112.99 seconds, using the local MySQL instance and Chrome through Playwright. This includes independent SQL-backed checks of the three retained statistics, unchanged counts, all five price format examples, both colloquial filter conversions, the Terrain filter, all navigation sections, SPA requests, desktop/mobile, estimation and JavaScript console checks. Screenshots were reviewed during refinement. The first run identified a chart overflow that covered the disclosure control; fixing its container height resolved the problem. Git objects occupied 5.17 MiB before the final commit.
A final targeted Chrome rerun of the active hypothesis navigation and Terrain/centime conversion checks passed both tests (30.63 seconds).
