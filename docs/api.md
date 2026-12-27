# Algerian Real Estate Observatory — REST API

## Connection and conventions

Run `python app.py` from the project root after configuring the MySQL `.env`, with Python dependencies installed and the Phase 3 database loaded. The default development base URL is `http://127.0.0.1:5000`. `APP_HOST` and `APP_PORT` configure the listener. The API reads the database and serves predictions from pre-trained models. It uses the same origin as the SPA at `/`.

Send `GET` requests with URL-encoded query parameters. Except for `/` (HTML), the figure endpoint (PNG) and the export endpoint (CSV), responses use `application/json` and this envelope.

```json
{
  "data": {"backend": "ok", "database": "ok"},
  "meta": {"filters": {}, "mode": "dynamic"},
  "error": null
}
```

`meta.filters` echoes validated, normalized filters. `meta.mode` is `dynamic` for live MySQL results or `precomputed` for the audited Phase 4 snapshot. Additional metadata describes pagination, price scope, population or output limits as applicable. An empty successful collection returns HTTP 200 with an empty array or zero counts. Unknown/missing values are JSON `null`; dates are ISO 8601 UTC strings (e.g. `2026-12-26T13:37:27Z`). Decimal statistical amounts are JSON numbers, with normal floating-point precision; the individual property `raw_price` field is a decimal string when present to avoid losing precision on undocumented source amounts. Listing and administrative identifiers are opaque strings. Quality flags on individual listings are booleans or `null` if unassessed.

## Shared dynamic filters

These query parameters are supported consistently by `/api/properties`, `/api/statistics`, `/api/map` and all live descriptive `/api/analysis/*` routes. They are combined with AND. Catalog and precomputed-only routes use only their documented parameters.

| Parameter | Meaning / accepted format |
|---|---|
| `wilaya` | Provider ID, catalog English/romanized name or Arabic name, e.g. `DZ016`, `Alger` |
| `commune` | Provider ID or catalog English/Arabic name, e.g. `Ain Benian`; combine with wilaya for ambiguous names |
| `property_type` | Canonical code or French label, e.g. `apartment`, `Appartement`, `villa`; `unknown` selects missing standardized type |
| `transaction_type` | `sale`, `rental`, `unknown`; French `vente` and `location` are accepted |
| `price_basis` | `total_sale`, `per_m2`, `per_month`, `per_day`, `per_night`, `per_year`, `per_week`, `unknown` (NULL basis) |
| `source` | Source code from `/api/sources`, e.g. `lkeria`, `house_prices`, `real_estate` |
| `geo_match_status` | `candidate_code`, `unique_commune_name`, `unmatched`, `ambiguous_commune`, `commune_with_wilaya`, `wilaya_only_commune_unmatched` |
| `min_price`, `max_price` | Inclusive range of `price_dzd`; nonnegative decimal, up to six decimal places and the MySQL supported precision |
| `min_surface`, `max_surface` | Inclusive range of `surface_m2`; nonnegative decimal, up to six decimal places |
| `rooms` | Exact count, integer 0–32767 |
| `condition` | Canonical code or French label, e.g. `good`, `bon état`; `unknown` selects NULL standardized condition |
| `publication_from`, `publication_to` | Inclusive calendar dates `YYYY-MM-DD` (UTC), filtering on the original publication date |
| `q` | Optional text search (up to 180 characters) across record/listing IDs, source/type, raw location strings and reference wilaya/commune names. The explorer uses this locally alongside the global filters. |

Missing prices, surfaces, rooms and dates fail the corresponding numeric/date comparisons. The API preserves unknown categories and provisional geographic matches, and does not infer units or dates. Name matching uses the MySQL accent-insensitive collation on catalog labels. Well-formed unmatched names or codes may return zero records. Unsupported parameters, duplicates, reversed ranges, invalid dates, invalid numerics and out-of-range pagination are HTTP 400.

Price filters operate on the stored standardized advertised DZD amount with its original price basis. For a comparable total-price filter, also use `transaction_type=sale&price_basis=total_sale`; for monthly rent, use `transaction_type=rental&price_basis=per_month`. They do not filter by the separate derived per-square-metre rate. Unknown transaction or price-basis rows may be included in property counts and price filters when a DZD amount exists, but are excluded from marketed price summaries. Source real_estate retains original undocumented units. The 6,683 rows matched to the user-confirmed sale export have standardized DZD/m² fields and sale provenance; the remaining 3,180 rows retain NULL normalized units and unknown transaction. Numeric filters include only available normalized fields.

## REST endpoints

The routes in this table are GET. POST /api/predict and the model endpoints are described below. Examples are excerpts from the expanded snapshot, so counts may change on future imports. Dynamic endpoints accept all shared filters unless indicated otherwise.

| Endpoint | Extra parameters / example | Response data |
|---|---|---|
| `/api/health` | None | `{ "backend": "ok", "database": "ok" }` |
| `/api/properties` | `page`, `limit`, `sort`, `order`; `/api/properties?wilaya=Alger&property_type=Villa&transaction_type=sale` | Array of property records; pagination and sort in `meta` |
| `/api/properties/{record_id}` | None; follow `detail_url` from listings | One property record including source values and extra features; 404 if absent |
| `/api/properties/export.csv` | All shared filters, `sort`, `order`; `/api/properties/export.csv?transaction_type=sale` | Download UTF-8 BOM CSV containing every matching listing (no page/limit); errors are JSON |
| `/api/statistics` | `/api/statistics?wilaya=Alger&transaction_type=sale` | `{ "counts": {...}, "prices": [...], "surface": {...}, "histogram": [...] }` |
| `/api/wilayas` | None | Array of wilaya identifiers, names, administrative coordinates and commune counts |
| `/api/communes` | Optional `wilaya` only; `/api/communes?wilaya=DZ016` | Array of communes with parent wilaya, names, postal code and coordinates |
| `/api/property-types` | None | Array of `{ "type_code": "apartment", "label_fr": "Appartement", "observations": ... }`; `meta.unknown_count` covers missing types |
| `/api/analysis/geographic` | `level=wilaya` (default) or `commune`; `/api/analysis/geographic?level=commune&transaction_type=sale` | `{ "level": "commune", "groups": [...] }` |
| `/api/analysis/surface` | `point_limit=200` by default (1–500); `/api/analysis/surface?transaction_type=rental&point_limit=20` | `{ "groups": [...], "points": [...] }`; point sampling metadata in `meta.points` |
| `/api/analysis/property-types` | `/api/analysis/property-types?source=lkeria` | `{ "groups": [...] }` grouped by type code |
| `/api/analysis/characteristics` | `characteristic=rooms` by default; `/api/analysis/characteristics?transaction_type=rental&characteristic=rooms` | `{ "characteristic": "rooms", "groups": [...] }` |
| `/api/analysis/correlations` | Optional `population`; `/api/analysis/correlations?population=rent_monthly` | `{ "correlations": {...}, "population_counts": {...} }`; mode depends on whether shared filters are supplied |
| `/api/hypotheses` | None | Three active sale hypotheses `{ "alpha": 0.05, "correction": "Holm", "tests": [...] }` |
| `/api/map` | `level=wilaya` (default) or `commune`; `/api/map?level=commune&transaction_type=sale` | `{ "level": "commune", "locations": [...], "unmapped_observations": ... }` |
| `/api/sources` | None | Array of source catalog rows, imported counts and collection date ranges |
| `/api/analysis/summary` | None | `{ "statistics": {...}, "figures": [...], "verification": {...} }`, full Phase 4 descriptive, regression and correlation outputs |
| `/api/analysis/figures/{name}` | None; `/api/analysis/figures/regressions.png` | Approved PNG figure (binary); errors are JSON |

### Properties and pagination

`GET /api/properties?source=lkeria&wilaya=Alger&commune=Ain%20Benian&property_type=Villa&transaction_type=sale&min_surface=80&limit=1` returns one observation (excerpt):

```json
{
  "data": [{"record_id": "data/raw/lkeria_20261226T133723906454Z/listings.csv:23", "transaction_type": "sale", "price_dzd": 120000000.0, "price_basis": "total_sale", "surface_m2": 340.0, "detail_url": "/api/properties/data/raw/lkeria_20261226T133723906454Z/listings.csv:23"}],
  "meta": {"filters": {"commune": "Ain Benian", "min_surface": 80.0, "property_type": "villa", "source": "lkeria", "transaction_type": "sale", "wilaya": "Alger"}, "pagination": {"page": 1, "limit": 1, "total": 1, "pages": 1, "has_next": false, "has_previous": false}, "mode": "dynamic"},
  "error": null
}
```

The record ID in a response is the stable source observation identifier, distinct from a platform-specific listing ID. Follow the returned `detail_url` to fetch the corresponding record even when the opaque record ID contains `/` and `:`.

`page` defaults to 1 and ranges from 1 to 1,000,000; `limit` defaults to 20 and ranges from 1 to the configured `API_MAX_LIMIT` (maximum 100). `sort` defaults to `record_id`; allowed names are `record_id`, `price`/`price_dzd`, `surface`/`surface_m2`, `rooms`, `publication_date`, `collection_date`. `order` is `asc` (default) or `desc`. Nulls sort last in either direction, with stable record-ID tie breaking. An out-of-range page returns an empty array with the true `total` and `pages`.

`/api/properties/export.csv` uses the same search, filters and ordering as the explorer, without page or limit. It returns the listing fields as CSV, preserving missing values as empty cells and prefixing formula-like source text for safe spreadsheet handling. A no-match export returns the header row. The backend uses an unbuffered MySQL cursor and bounded temporary spool, allowing full filtered exports without hundreds of pagination requests.

| Property field(s) | Type and meaning |
|---|---|
| `record_id`, `listing_id`, `source_code`, `source_url`, `detail_url` | Opaque record ID, optional platform ID, provenance source and link |
| `transaction_type`, `type_code`, `property_condition` | Standardized categories; unknown/missing as documented |
| `wilaya_id`, `wilaya_name`, `commune_id`, `commune_name`, `geo_match_status` | Reference and matching confidence; may be provisional or null |
| `latitude`, `longitude`, `coordinate_level` | Administrative commune or wilaya reference point, not exact property location |
| `price_dzd`, `price_basis`, `price_per_m2_dzd`, `monthly_rent_per_m2_dzd` | Advertised DZD amount and basis, separate sale and rental rates (nullable) |
| `surface_m2`, `rooms` | Verified surface and room count if available |
| `publication_date`, `collection_date` | Original publication and collection dates, UTC; may be NULL |
| `price_placeholder`, `extreme_price_screen`, `price_outlier` | Phase 2 quality flags; NULL if not assessed |

The detail response provides all listing fields plus `raw_price` (decimal string), `raw_currency`, `raw_price_unit`, `price_text`, `raw_area`, `raw_area_unit`, `property_type_raw`, `wilaya_code_raw`, `wilaya_raw`, `commune_raw`, `condition_raw`, `price_type`, `proximity_to_public_facilities`, `last_updated_date`, `bathrooms`, `floor`, `building_age_years`, `condition_score`, `location_tier`, `has_elevator`, `has_parking`, `has_garden_or_terrace`, `has_legal_deed`, `distance_to_center_km`, `inconsistent_land_rooms`, `invalid_characteristics`, `area_outlier` and `cross_source_duplicate_candidate`. Raw units and coded attributes are as supplied and remain unverified where documented.

### General statistics and grouped analysis

The common `counts` object contains integer fields:

- `observations`, `sales`, `rentals`, `unknown_transactions`
- `known_prices`, `known_surfaces`, `comparable_prices`, `sale_rates`, `rental_rates`
- `price_placeholders`, `extreme_prices`, `candidate_geography`
- `without_wilaya`, `without_commune`, `distinct_wilayas`, `distinct_communes`

Every `prices` array contains distinct `transaction_type`, `basis`, `metric` groups. Each entry includes `observations`, `mean_dzd`, `median_dzd`, `std_dzd`, `min_dzd`, `max_dzd`, `q1_dzd` and `q3_dzd`. Standard deviation is sample standard deviation (NULL for one observation); quantiles use linear interpolation as in Phase 4. The monetary units are determined by `metric` and `basis`: `advertised_dzd` (original advertised basis), `sale_dzd_per_m2` (`per_m2`), `rent_dzd_per_m2_month` (`per_m2_month`). Never pool sale, rent, total and per-area amounts. `observations` is the denominator for that statistic. Advertised-price and rate summaries can overlap; summing their counts would double-count properties. A group with no comparable prices has an empty `prices` array. Extreme values remain included; `extreme_prices` reports the pre-existing quality flags.

The additional Phase 6 `surface` object is `{ "observations": n, "mean_m2": number_or_null }`, calculated across verified normalized surface values in the filtered population. `histogram` includes only nonempty logarithmic bins for each `transaction_type`, `basis`, `metric`, with `bin = floor(4*log10(amount))`, `lower_dzd = 10^(bin/4)`, `upper_dzd = 10^((bin+1)/4)` and `observations`. These bins cover all comparable rows, not only surface scatter points. The SPA fills intermediate empty bins with zero for plotting; each group retains its own price unit.

Example excerpt for `/api/statistics` on the current snapshot:

```json
{
  "data": {
    "counts": {"observations": 20393, "sales": 7206, "rentals": 7, "unknown_transactions": 13180, "comparable_prices": 7144},
    "prices": [{"transaction_type": "sale", "basis": "total_sale", "metric": "advertised_dzd", "observations": 7087, "mean_dzd": 84780914.79920982, "median_dzd": 35500000.0}]
  },
  "meta": {"filters": {}, "mode": "dynamic"},
  "error": null
}
```

The geographic, surface, property-type and characteristic group endpoints return `groups` whose entries have `id`, `label`, `counts`, `prices` using the same structure. NULL group IDs explicitly represent unresolved/missing categories. Group counts sum to the filtered listing total and price summaries retain their separate bases. Geographic groups include the count of provisional code matches; use `geo_match_status` to restrict matching confidence if necessary. By default geographic grouping is at wilaya level; `level=commune` groups by commune ID.

- Surface groups use `under_80`, `80_to_149` (80–<150), `150_to_299` (150–<300), `300_and_above`, `unknown`. When a population is selected, surface points use positive paired amounts and surfaces in that cohort, including a separately labelled raw source mode. Large responses use a stable hash ordering and a full-population descriptive fit. Each point has `record_id`, `source_code`, `transaction_type`, `price_basis`, `type_code`, `wilaya_id`, `surface_m2`, `price_dzd`, `price_per_m2_dzd`, `monthly_rent_per_m2_dzd`, `extreme_price_screen`. `meta.points` gives `total`, `returned`, `limit`, `truncated`, `order`; the points are a bounded deterministic subset, not a random sample. Group counts and aggregates always use all matching observations.
- Property-type groups use canonical type codes; `/api/property-types` maps codes to French labels.
- Characteristic grouping accepts `rooms`, `bathrooms`, `condition`, `condition_score`, `floor`, `building_age_years`, `has_elevator`, `has_parking`, `has_garden_or_terrace`, `has_legal_deed`, `distance_to_center_km`. Group IDs are the corresponding values (including NULL). Some fields are undocumented coded attributes from the supplied CSV; counts do not imply verified market effects.

### Correlations, hypotheses and Phase 4 snapshot

`/api/analysis/correlations` without shared filters serves the latest audited expanded correlation matrices. An optional `population` restricts the response to one of sale_total, sale_per_m2, sale_advertised_rate, sale_land_rate, rent_monthly, rent_per_m2_month, supplied_unknown_basis, supplied_ratio, real_estate_raw. `data.correlations` maps population names to `spearman` matrices and `pair_counts` matrices. Null correlations indicate unavailable/insufficient pairs or constant variables. `data.population_counts` contains `rows` and `valid_prices` for each named cohort.

Example excerpt for `/api/analysis/correlations?population=rent_monthly`:

```json
{
  "data": {"correlations": {"rent_monthly": {"spearman": {"price_dzd": {"surface_m2": 0.5555555555555556}}, "pair_counts": {"price_dzd": {"surface_m2": 7}}}}, "population_counts": {"rent_monthly": {"rows": 7, "valid_prices": 7}}},
  "meta": {"filters": {}, "mode": "precomputed", "population": "rent_monthly"},
  "error": null
}
```

If any shared filter is supplied, correlations are computed from the filtered live MySQL observations using the existing Phase 4 cohort definitions and pairwise Spearman method, requiring at least three complete observations. The real_estate source contributes to sale cohorts for matched confirmed rows and to a separate unverified raw cohort. Empty/constant cohorts return empty matrices. For efficiency, only relevant fields and sources are selected, with a configured maximum `API_CORRELATION_LIMIT` (default 40,000); above it, the API returns HTTP 400 and requests narrower filters. This endpoint never runs new hypothesis significance tests.

`/api/hypotheses` returns `results/active_hypotheses.json` with exactly three tests (H1 wilaya, H2 land surface versus advertised rate per square metre, H3 property type). Fields include the population, question, H0/H1, method, sample count, raw and Holm-adjusted p-values, effect size (epsilon squared or Spearman rho), decision, interpretation and figure. H1 and H3 use confirmed total DZD sale prices; H2 reuses historical H1-alt on confirmed advertised land rates. The raw H2 p-value and historical Holm adjustment are unchanged; the active three-test family is adjusted by the same Holm method. The historical eight-test artifact is retained locally for reproducibility. The current SPA exposes four primary navigation sections; property search, export and source/context endpoints are still available. Filters are not accepted for these precomputed tests.

`/api/analysis/summary` returns all Phase 4 `statistics.json` fields (sources, transaction/geo counts, descriptive statistics, group summaries, correlation matrices, regression diagnostics and sensitivity) verbatim, links to the eight PNG figures and the audit status from `verification.json`. The approved figures are `histogrammes.png`, `comparaisons.png`, `couverture.png`, `regressions.png`, `correlations.png`, `hypothesis_H1.png`, `hypothesis_H2.png`, `hypothesis_H3.png`. Both static snapshot endpoints are independent of live database queries and explicitly scoped as precomputed. If live imports change, regenerate Phase 4 separately to refresh those artifacts.

### Geographic map, reference catalogs and sources

`/api/map` returns the chosen administrative level, only resolved locations with matching observations, and the count lacking an ID at the requested level as `unmapped_observations`. Each `locations` entry contains `id`, `name_en`, `name_local`, `wilaya_id`, `latitude`, `longitude`, `counts` and `prices`. This uses the provider's administrative point, not property coordinates or geographic boundary polygons. Location count plus `unmapped_observations` equals the filtered listing count. On the unfiltered snapshot, 824 observations have no wilaya ID; 11,899 have no commune ID, including provisional wilaya-only records.

`/api/wilayas` returns `wilaya_id`, `name_en`, `name_local`, `code_candidate`, `latitude`, `longitude`, `commune_count` for all reference wilayas. `/api/communes` returns `commune_id`, `wilaya_id`, `wilaya_name`, `name_en`, `name_local`, `postal_code`, `latitude`, `longitude`; full or restricted by wilaya name or ID. Example excerpt for `/api/wilayas`: `{"wilaya_id":"DZ016","name_en":"Alger","code_candidate":16}`. Candidate numeric codes and administrative names belong to the provider reference vintage. The property-type catalog returns the 16 standardized or source-coded types in the database, with observation counts and French display labels, and reports missing types in metadata.

`/api/sources` returns `source_code`, `label`, `homepage`, `properties`, `wilayas`, `communes`, `property_collection_from`, `property_collection_to`, `wilaya_collection_from`, `wilaya_collection_to`, `commune_collection_from` and `commune_collection_to`. For example, the current Lkeria row contains `source_code: "lkeria"`, `properties: 386`; the administrative source contains 58 wilayas and 1,541 communes. Collection dates are derived from stored values; the supplied files have undocumented acquisition dates. Counts reflect loaded, cleaned records rather than raw scraped observations. No database credentials are returned.

## Errors and status codes

All JSON endpoints, including errors from the figure route, use the same envelope. Example `/api/properties?limit=101` with the default limit returns 400:

```json
{
  "data": null,
  "meta": {"filters": {}},
  "error": {"code": "invalid_parameter", "message": "limit must be between 1 and 100."}
}
```

| Status | Meaning |
|---|---|
| 200 | Successful live/snapshot response or PNG; an empty collection is still successful |
| 400 | Invalid/unsupported/repeated query parameter, reversed range, invalid ID format or too-broad dynamic correlation |
| 404 | Requested individual record, figure or route does not exist |
| 405 | Unsupported HTTP method (API is read-only) |
| 500 | Unexpected backend error, with a generic message and no internal details |
| 503 | Database connectivity/configuration failure or an unavailable Phase 4 file |

API responses do not expose database exceptions, credential values, SQL errors or local private paths. Parameter values are bound through PyMySQL and dynamic SQL identifiers come from fixed whitelists. No login is needed for the local development SPA and the server listens on loopback by default.

## Corrected source-specific price metrics

The same global filters apply to every source. The statistics, geographic, characteristic, map and price histogram endpoints return independently scoped metrics: unknown/unknown/supplied_dzd (house_prices DZD amount), unknown/unknown/supplied_ratio (house_prices amount divided by m²) and unknown/unknown/raw_source_amount (real_estate raw amount, unit unknown), alongside the integrated known sale/rental metrics. Legacy numeric keys ending in _dzd are used for compatibility by the raw metric only and must be displayed with the unknown-unit label. Property list rows expose the raw amount as a decimal string and raw surface separately. House type codes are house_code_0, house_code_1 and house_code_2, whose meanings are undocumented. The surface endpoint accepts a population identifier, computes an optional full-population descriptive log-log fit, and returns a stable sampled scatter when limited. The default dashboard price mode is sale; supplied_ratio and real_estate_raw are also supported by the correlation endpoint. Raw price and area are never relabelled as DZD or m².

## Phase 7 — Model and prediction endpoints

The original scope (scope=original) predicts the supplied house_prices price_dzd amount, with unknown transaction and price basis. The default sale scope is documented in the expansion section below. The original model is retained as a separate exploratory target, with scope=original on GET and POST requests. The Joblib model is generated locally with `python -m ml.run_training` and loaded once per process/training identifier.

| Method | Route | Purpose |
|---|---|---|
| GET | `/api/model/metrics` | Eligibility, CV/test metrics, selected model and limitations |
| GET | `/api/model/features` | Selected features and observed training domain |
| GET | `/api/model/importance` | Held-out permutation importance |
| POST | `/api/predict` | Estimated CSV amount, numerical amount/surface ratio and target scope |

Example JSON input:

```json
{"wilaya_id":"DZ016","type_code":"house_code_0","surface_m2":120,"rooms":4}
```

Required fields are wilaya_id, type_code and surface_m2; commune is not required. Optional features are listed in the features endpoint. Input categories must be valid original source codes and within the observed training domain. The endpoint returns estimated_price_dzd, estimated_price_per_m2_dzd (numeric ratio with unverified price basis), model, target_scope and warnings. HTTP 400 indicates invalid input or values outside the supported domain. HTTP 503 indicates absent or insufficient locally trained model artifacts. No official valuation or verified sale estimate is provided.

## Dataset expansion

The expanded database includes residential total sale amounts confirmed by the supplier of annonces_final.csv, original source-code links, and historical context. Source filters for annonces_kaggle and annonces_lkeria include properties linked through property_source_links. These linked records count once in unfiltered totals. /api/sources also reports linked_properties. The listing detail includes source_links, population_2008, commune_distance_km, schools and stops when available.

GET /api/context provides the supplied historical wilaya population, matched commune indicators, and annual national economic values. Provenance is unverified; population refers to 2008. The characteristic endpoint can group by population_2008, schools, stops and commune_distance_km. The sale analytics populations now include all integrated known sale-basis sources, and sale_advertised_rate covers all explicitly advertised DZD/m² rates.

The model endpoints accept scope=sale (default) or scope=original. The original model remains separately accessible. An example expanded sale request to POST /api/predict?scope=sale is:

~~~json
{"wilaya_id":"DZ016","type_code":"apartment","surface_m2":120}
~~~

The supported categories and optional inputs are returned by /api/model/features?scope=sale. Commune is optional. The sale model is evaluated on distinct groups of actual residential sale asking prices. The original model estimates the unverified CSV DZD amount. Their evaluation metrics characterize different targets and must not be compared as an improvement claim.
