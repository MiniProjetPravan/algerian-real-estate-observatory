# Phase 5 — Flask backend and REST API report

Current expansion: 20,393 properties, source links, contextual indicators and two scopes (sale and original) for the REST model. See [dataset expansion report](dataset_expansion.md) and API documentation.

Previous integration baseline: source-specific original DZD and raw metrics were added before the expansion. See [data integration correction](data_integration_fix.md) and the current API documentation.

## Implementation

The Flask app factory registers three blueprints (`health`, `properties`, `analytics`) and serves a minimal HTML SPA entry point at `/`. Read-only services reuse the Phase 3 MySQL connection and the Phase 4 cohort and correlation functions. Configuration is loaded from environment variables or the ignored local `.env`. No database schema or acquired/processed dataset was changed.

| API family | Implemented routes |
|---|---|
| Health | `/api/health` |
| Properties | `/api/properties`, `/api/properties/{record_id}` |
| Reference catalogs | `/api/wilayas`, `/api/communes`, `/api/property-types`, `/api/sources` |
| Market indicators | `/api/statistics` |
| Descriptive analysis | `/api/analysis/geographic`, `/api/analysis/surface`, `/api/analysis/property-types`, `/api/analysis/characteristics`, `/api/analysis/correlations` |
| Hypothesis snapshot | `/api/hypotheses` |
| Geographic map | `/api/map` |
| Additional Phase 4 accessibility | `/api/analysis/summary`, `/api/analysis/figures/{name}` |

All 15 requested endpoints are implemented. The two additional analysis endpoints expose the complete audited statistics, regression diagnostics, aggregate figures and verification status for the future SPA. The full developer contract, example requests, responses, parameters and error codes are in [docs/api.md](../docs/api.md).

## Filters, methodology and performance

- The same validated predicate builder drives property listings, filtered KPI counts, geographic and surface statistics, property-type and characteristic groups, maps and dynamic correlations. It supports wilaya, commune, type, transaction, DZD price range, m² range, rooms, condition, publication dates, source, price basis and geographic confidence. Names are matched against the reference catalogs, including Arabic labels. French property-type and transaction labels are accepted.
- Property pagination uses count plus bounded LIMIT/OFFSET with stable record-ID ordering and a fixed sorting allowlist; NULL values sort last. Counts and corresponding detail/aggregate rows use the same filter contract. Multi-query services operate in a single read transaction where necessary for consistency with concurrent MySQL imports.
- MySQL aggregation computes counts and separate transaction/price-basis groups with means, medians, sample standard deviations, minima, maxima and linearly interpolated quartiles. Window functions rank the filtered amounts for medians and quartiles. Grouped queries use existing indexed property columns and administrative references. Surface points are bounded; dynamic correlation retrieves only relevant numeric columns and caps the cohort size. There is no request-time full Phase 4 re-analysis.
- Precomputed hypotheses, correlation matrices without filters and summary artifacts carry explicit snapshot metadata. Filters applied to the correlation route produce dynamic descriptive correlations using Phase 4 cohort definitions, and no new p-values. Snapshot-only endpoints reject shared filters to prevent interpretation as a new hypothesis test.
- The Phase 4 correlation helper received one compatibility fix so an empty or all-constant filtered cohort returns empty matrices. Existing Phase 4 results were independently reverified after this fix: 19,885 source rows, six cohorts, four exact tests with sensitivities, 140 correlation cells and five figures; the original result/report files reproduced byte-for-byte.

## Security and error handling

All query values are parameterized, and interpolated SQL expressions and identifiers are selected from fixed constants. Pagination is restricted to at most 100 rows per page; dynamic correlation now defaults to a 40,000-row cap. Numeric ranges, dates, categories, supported parameters and duplicate query keys are validated. Missing database credentials/connectivity return HTTP 503. Invalid requests return 400; missing records return 404; unexpected failures return 500 with generic messages. Error bodies never expose underlying connection or SQL messages. Logs record endpoint names/status and controlled error classes, and are ignored by Git. API responses use no-store caching headers, and images are served through a fixed filename allowlist. The local development server defaults to loopback, with debug disabled. No authentication or user-management subsystem was introduced.

## Actual execution and validation

Date: 26 December 2026. Python uses the installed Flask 3.1.3, pytest 9.1.1 and the existing MySQL 8.0.46 database. The final `python -m pytest -q tests/test_api.py` execution returned **42 passed in 7.01 s**.

| Test category | Actual outcome |
|---|---|
| SPA entry point, health and actual MySQL connection | Passed |
| All 15 required endpoints and both extra analysis endpoints | Passed |
| Listing identity/detail, UTC dates, NULL and decimal-string serialization | Passed |
| Direct SQL catalog/source counts, pagination and stable sorting | Passed |
| Combined filters and consistency of KPI, listing, group and map counts | Passed |
| Empty results, empty/constant correlation cohorts and publication-date ranges | Passed |
| Input validation, parameter injection attempt and correlation-size cap | Passed |
| Missing record/figure/route and unsupported method | Passed |
| Phase 4 JSON parity and numerical averages, medians, quartiles and standard deviations | Passed |
| Administrative map coordinates compared with direct SQL | Passed |
| Simulated connection failure, missing snapshot and unexpected internal error with sanitized responses | Passed |

The statistical parity test compared each live price group against the independently audited Phase 4 export. The dynamic rental Spearman result matched the precomputed rental matrix and its pair counts. The test suite verifies the example French-label filters and stable, nonoverlapping records across pages.

In addition to Flask's in-process test client, a temporary development server was launched on a free loopback port. Real HTTP requests to `/api/health`, `/`, a filtered property collection and the returned `detail_url` all returned **200**. The filtered request `wilaya=Alger&property_type=Villa&transaction_type=sale&min_surface=80` returned one actual record: a 340 m² villa in Ain Benian with an advertised total price of 120,000,000 DZD. The temporary smoke-test server was stopped after verification. The MySQL server and the existing data remain available locally.

## Current expanded API KPIs

The unfiltered `/api/statistics` call returned the following counts from MySQL:

| Metric | Value |
|---|---:|
| Total cleaned property observations | 20,393 |
| Sale observations | 7,206 |
| Rental observations | 7 |
| Undocumented transaction type | 13,180 |
| Known standardized prices (including unknown basis) | 17,144 |
| Comparable known-transaction advertised prices | 7,144 |
| Sale per-m² rates | 7,128 |
| Monthly rental per-m² rates | 7 |
| Price placeholders excluded from price calculations | 7 |
| Observations without a resolved wilaya ID | 824 |
| Observations without a resolved commune ID | 11,899 |

The current price summary returns 7,087 usable total sale prices with median 35,500,000 DZD and seven monthly rental prices with median 150,000 DZD/month. Asking/source amounts are grouped by transaction and price basis. Property prices and rates are not pooled between different bases or transactions.

## Limitations and Phase 6 readiness

The filtered API counts all matched observations, including records of uncertain provenance, units or geography; price summaries include only known basis/transaction prices and retain existing flags. The expanded sales sample is geographically concentrated, rental counts remain small and the supplied historical population and contextual indicators have unverified provenance. Dynamic filters do not imply new hypothesis significance. Publication dates and standardized conditions are frequently unavailable. Reference coordinates are administrative points, so the map API provides point aggregates rather than property locations or polygons. The precomputed snapshots describe the audited Phase 4 instant, and should be regenerated if the underlying database is reimported with a different dataset.

The API, endpoint contract, verified JSON data and minimal SPA entry point are available for Phase 6. The interactive frontend and dashboard have not been implemented in this phase. Use `python app.py` to start the backend and `python -m pytest -q tests/test_api.py` to rerun its integration checks.
