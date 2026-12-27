# Original data integration — correction report

Historical integration baseline before the 27 December dataset expansion. The counts and results in this report describe that baseline; current results are in [dataset expansion report](dataset_expansion.md).

## Root cause and reconciliation

The original CSV files were correctly acquired, cleaned and loaded during Phases 1–3. Both raw root files equal their preserved copies under data/raw/open_data. The house prices file has 10,000 rows and 15 columns (DZD amount, m² surface, provisional wilaya code, three type codes, characteristics); the real estate file has 10,305 rows and seven columns (raw price and area, property type, location and two categorical fields).

The issue appeared downstream. Phase 2 left the house prices type code unavailable as a standardized category and correctly kept unknown transaction and price-basis fields. Phase 4 used Lkeria for all four hypotheses and regressions, although it computed the original house price descriptive cohort. The Flask price queries explicitly required a known transaction and basis. The dashboard initialized price mode to sale, causing price-dependent charts and KPIs to use the tiny Lkeria sample. The ML preparation required a verified residential sale, total price, known category and confirmed commune, admitting only two Lkeria listings.

The user confirmed the price definitions and originating documentation are unavailable and authorized using original price_dzd as an explicitly unverified target. Therefore the correct solution is source-specific price analytics and ML, retaining separate transaction/measurement semantics. The original data is the default analytical population. No transaction label or undocumented monetary conversion is introduced.

| Data source | Raw records | Cleaned records | MySQL records | ML-eligible records |
|---|---:|---:|---:|---:|
| house_prices | 10,000 | 10,000 | 10,000 | 10,000 |
| real_estate | 10,305 | 9,863 | 9,863 | 0 |
| Original subtotal | 20,305 | 19,863 | 19,863 | 10,000 |
| Lkeria snapshots | 25 | 22 | 22 | 0 |
| Total | 20,330 | 19,885 | 19,885 | 10,000 |

The 445 exclusions from integrated records comprise 431 repeated real_estate business attribute combinations, 11 remaining zero-area observations and 3 repeated scraped listing IDs. Removed records retain provenance and reasons in the local audit CSV. Neither missing optional characteristics nor extreme positive prices cause row deletion. All 10,000 house type codes are now represented as source-specific identifiers house_code_0/1/2; their meanings are unknown. The database reload and duplicate-safe repeat import passed with 19,885 properties, 15 types, 58 wilayas, 1,541 communes and four reference/source records. The API-derived locations keep their confidence statuses; population and density are absent.

The real_estate raw amounts and areas are used in separate exploratory price/surface, geographic and type analyses, with an unknown-unit label. They cannot be converted into DZD or m². The 22 Lkeria listings support supplementary verified price-basis analyses; the two residential total-sale candidates are not compatible with the unverified primary target. The model does not learn from these incompatible records.

## Updated statistics

The original house price DZD median is 20,405,000. The separate raw real_estate median is 28,000,000 (unknown unit), and raw area/price Spearman rho is 0.489952. The dashboard has four independently labelled reading modes: house_prices (default), real_estate raw, Lkeria sale and Lkeria rental. Global observation counts are not restricted by the selected price mode; explicit filters act on all sources. The selected price mode determines the price metric. The original source categories remain accessible in catalog, chart and table filters.

The original house_prices cohort provides four exploratory hypotheses. The 10,000 observations yield Spearman rho 0.786436 for surface, 0.753925 for rooms, and 0.157143 for source condition score. Kruskal–Wallis across provisional wilayas yields epsilon-squared 0.196150. All four source-specific tests reject H0 at Holm-adjusted 5%. The first three very small p-values underflow double precision; the fourth p-value is 2.626e-56. Percentile bootstrap intervals for rho are conditional on independence and do not establish national market inference. The adjusted log-price model has R² 0.995153 and descriptive log-log surface slope 1.124249 in the unadjusted model. Four exact Lkeria hypotheses remain secondary; none reject H0. The report, figures and JSON artifacts are regenerated.

## Updated ML

The primary model predicts the supplied price_dzd amount. The target is not documented as a total asking sale price. Type codes, condition scores, location tiers and wilaya meanings are source-specific/provisional. Commune is no longer required. Features use only input attributes and never the price ratio or other target-derived quantities. Near-similar source rows are grouped by wilaya, code type, observed characteristics and surface proximity; 9,986 groups on 10,000 rows. The split is fixed at 7,999 training and 2,001 test records. Five-fold grouping and tuning use training data alone. All four model pipelines were fitted against actual MySQL values.

| Model | CV MAE DZD | Test MAE DZD | Test RMSE DZD | Test R² | Test median absolute error DZD |
|---|---:|---:|---:|---:|---:|
| Dummy | 14,045,131 | 14,147,851 | 24,055,226 | -0.132001 | 7,800,000 |
| Linear | 2,531,552 | 2,569,814 | 4,360,720 | 0.962800 | 1,473,022 |
| Random forest | 2,950,062 | 2,898,960 | 4,994,486 | 0.951201 | 1,637,598 |
| Gradient boosting | 2,102,055 | 2,097,488 | 3,529,121 | 0.975635 | 1,271,633 |

Gradient Boosting Regressor was selected by training CV MAE. The strongest held-out permutation importance features are surface, provisional wilaya, source location tier, source type code and condition score. These are predictive relations within the CSV; an unknown or synthetic generation process could explain the high predictive fit. The selected model and pipeline are persisted locally and excluded from Git. The API rejects unsupported/out-of-domain values and identifies the target scope; the frontend displays estimated amount and numeric amount/surface ratio, not a validated sale price or official valuation.

See [analysis report](analysis_report.md), [ML results](../results/ml_metrics.json), [feature importance](../results/feature_importance.json) and [audit](../results/verification.json).

## End-to-end verification

- Both root original CSVs match the SHA-256 hashes of their raw snapshots.
- Independent reconciliation of raw, cleaned and MySQL rows confirmed 10,000 house_prices, 9,863 real_estate and 22 Lkeria records, with identical counts of unique MySQL record IDs and the source-specific removal audit above.
- Phase 2 processing validation and Phase 3 repeat loading, foreign key and rollback validation succeeded.
- Phase 4 independent verification passed eight cohorts, eight exploratory tests (four exact with sensitivity and four original-source tests), 332 correlation cells, three regression populations, 30 adjusted regression coefficients and five figures. The eight report/result artifacts reproduced byte-for-byte.
- All **55 tests passed in 83.53 seconds**: 44 REST integration checks, four ML tests and seven real Chrome tests. Chrome exercised the primary DZD and raw modes, dynamic full-population surface fit, maps, filtering, empty results, hypotheses, explorer/export, source counts, mobile layout, and a successful AJAX prediction. The stored selected model's held-out predictions and metrics were independently compared against the API and actual test data.
- The local trained model is 47,458 bytes and ignored by Git. The original files, local database and logs remain ignored. The repository contains reproducible code and aggregate result files.

## Provisional interface labels

At the user’s request, code 0 is displayed as presumed apartment (92.1 m², 3 rooms, median floor 5), code 1 as presumed duplex (154.6 m², 5 rooms, median floor 2), and code 2 as presumed villa (275.9 m², 10 rooms, median floor 0). Garden/terrace prevalence is 19.6%, 65.5% and 87.2%, respectively. These are interpretations, not verified definitions. Original IDs remain distinct from named scraped categories.
