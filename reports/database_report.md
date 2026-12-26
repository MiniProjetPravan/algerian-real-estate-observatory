# Phase 3 — MySQL database report

## Schema design

The database uses five InnoDB tables and the `property_details` view. `properties` references `data_sources`, `property_types`, `wilayas` and `communes`. A composite commune/wilaya foreign key prevents inconsistent geographic assignments. The source listing ID pair, source file/row pair and processed record ID are unique. Property observations retain source values, verified DZD and m² values, dates, attributes and quality flags. Geographic names and coordinates reside in the reference tables. The input contains no population or density observations, so no fabricated demographic table or values were created.

```mermaid
erDiagram
    DATA_SOURCES ||--o{ PROPERTIES : supplies
    DATA_SOURCES ||--o{ WILAYAS : references
    DATA_SOURCES ||--o{ COMMUNES : references
    WILAYAS ||--o{ COMMUNES : contains
    WILAYAS o|--o{ PROPERTIES : locates
    COMMUNES o|--o{ PROPERTIES : locates
    PROPERTY_TYPES o|--o{ PROPERTIES : classifies
```

Keys use provider IDs or processed record IDs; monetary and surface values use fixed precision DECIMAL, flags use nullable booleans, and dates use UTC DATETIME. Filtering indexes cover location/type/price, commune/type, transaction/basis/price and type/surface. Unknown values are stored as SQL NULL, including unknown property types and foreign keys. No extra daira table is needed because only the provider parent reference is used for commune traceability.

## Execution results

- MySQL version: 8.0.46.
- Database: `algerian_real_estate`; credentials supplied through local environment configuration (port 3307).
- Geographic source: `open_admin_data_20261226T133653918178Z`.
- Initialization and both full imports completed successfully in separate transactions.
- Every persisted column compared successfully against the input values at schema precision.

| Table | First import input | Reimport input | Actual stored rows | Missing or rejected |
|---|---:|---:|---:|---:|
| data_sources | 4 | 4 | 4 | 0 |
| property_types | 15 | 15 | 15 | 0 |
| wilayas | 58 | 58 | 58 | 0 |
| communes | 1,541 | 1,541 | 1,541 | 0 |
| properties | 19,885 | 19,885 | 19,885 | 0 |

## Constraint and transaction checks

- orphan properties — 0.
- duplicate listing groups — 0.
- unique key — rejected as expected.
- foreign key — rejected as expected.
- positive price check — rejected as expected.
- transaction rollback — previous value restored.

Unique, foreign-key and CHECK constraint tests attempted invalid changes inside transactions and rolled them back. A deliberate failure after a valid temporary update confirmed rollback restored its original value.

## Analytical queries

Both averages and medians use only records with a known price basis and transaction type. Asking prices are grouped by basis and transaction before aggregation. Unknown-unit inputs and placeholders do not enter price summaries. Sale DZD/m² and monthly rent DZD/m² remain distinct.

### Total Properties

Returned 1 result row(s).

| total |
|---|
| 19,885 |

### Price Summary

Returned 3 result row(s).

| transaction_type | price_basis | observations | average_dzd | median_dzd |
|---|---|---|---|---|
| sale | per_m2 | 6 | 305,092,500.00 | 160,000.00 |
| sale | total_sale | 3 | 73,666,666.67 | 85,000,000.00 |
| rental | per_month | 7 | 285,969,285.71 | 150,000.00 |

### Price Per M2 Summary

Returned 2 result row(s).

| basis | observations | average_dzd | median_dzd |
|---|---|---|---|
| rent_DZD_per_m2_month | 7 | 2,198,697.73 | 1,117.02 |
| sale_DZD_per_m2 | 9 | 203,541,226.27 | 352,941.18 |

### By Wilaya

Returned 23 result row(s).

Ten largest result groups are shown below; all groups were executed and their counts validated.

| wilaya_id | name_en | geo_match_status | observations |
|---|---|---|---|
| DZ016 | Alger | unique_commune_name | 7,460 |
| DZ016 | Alger | candidate_code | 2,424 |
| Unknown / NULL | Unknown / NULL | unmatched | 1,754 |
| DZ031 | Oran | candidate_code | 1,410 |
| DZ025 | Constantine | candidate_code | 904 |
| Unknown / NULL | Unknown / NULL | ambiguous_commune | 649 |
| DZ009 | Blida | candidate_code | 614 |
| DZ023 | Annaba | candidate_code | 596 |
| DZ019 | Sétif | candidate_code | 595 |
| DZ006 | Béjaïa | candidate_code | 515 |

### By Commune

Returned 60 result row(s).

Ten largest result groups are shown below; all groups were executed and their counts validated.

| commune_id | name_en | geo_match_status | observations |
|---|---|---|---|
| Unknown / NULL | Unknown / NULL | candidate_code | 10,000 |
| Unknown / NULL | Unknown / NULL | unmatched | 1,754 |
| Unknown / NULL | Unknown / NULL | ambiguous_commune | 649 |
| DZ016_dar-el-beida_bordj-el-kiffan | Bordj El Kiffan | unique_commune_name | 349 |
| DZ016_cheraga_cheraga | Cheraga | unique_commune_name | 308 |
| DZ016_sidi-mhamed_alger-centre | Alger Centre | unique_commune_name | 284 |
| DZ016_bir-mourad-rais_birkhadem | Birkhadem | unique_commune_name | 272 |
| DZ016_draria_el-achour | El Achour | unique_commune_name | 263 |
| DZ016_hussein-dey_kouba | Kouba | unique_commune_name | 255 |
| DZ016_dar-el-beida_bordj-el-bahri | Bordj El Bahri | unique_commune_name | 254 |

### By Type

Returned 15 result row(s).

| type_code | observations |
|---|---|
| house_code_0 | 6,944 |
| apartment | 2,866 |
| villa | 2,565 |
| land | 2,051 |
| house_code_1 | 1,559 |
| house_code_2 | 1,497 |
| commercial | 1,107 |
| duplex | 432 |
| unfinished_building | 361 |
| studio | 235 |
| building | 150 |
| warehouse | 100 |
| bungalow | 7 |
| factory | 7 |
| villa_floor | 4 |

### By Surface

Returned 9 result row(s).

| transaction_type | price_basis | surface_band_m2 | observations | average_dzd |
|---|---|---|---|---|
| sale | per_m2 | 150 to under 300 | 2 | 700,075,000.00 |
| sale | per_m2 | 300 and above | 3 | 135,000.00 |
| sale | per_m2 | 80 to under 150 | 1 | 430,000,000.00 |
| sale | total_sale | 150 to under 300 | 1 | 85,000,000.00 |
| sale | total_sale | 300 and above | 1 | 120,000,000.00 |
| sale | total_sale | under 80 | 1 | 16,000,000.00 |
| rental | per_month | 150 to under 300 | 1 | 105,000.00 |
| rental | per_month | 300 and above | 2 | 675,000.00 |
| rental | per_month | 80 to under 150 | 4 | 500,082,500.00 |

### By Characteristics

Returned 10 result row(s).

| transaction_type | price_basis | type_code | rooms | property_condition | observations | average_dzd |
|---|---|---|---|---|---|---|
| sale | per_m2 | land | Unknown / NULL | Unknown / NULL | 6 | 305,092,500.00 |
| sale | total_sale | commercial | Unknown / NULL | Unknown / NULL | 1 | 16,000,000.00 |
| sale | total_sale | duplex | 5 | Unknown / NULL | 1 | 85,000,000.00 |
| sale | total_sale | villa | 7 | Unknown / NULL | 1 | 120,000,000.00 |
| rental | per_month | apartment | 1 | Unknown / NULL | 1 | 150,000.00 |
| rental | per_month | building | 10 | Unknown / NULL | 1 | 1,200,000.00 |
| rental | per_month | commercial | 3 | Unknown / NULL | 1 | 2,000,000,000.00 |
| rental | per_month | villa_floor | 3 | Unknown / NULL | 1 | 75,000.00 |
| rental | per_month | villa_floor | 4 | Unknown / NULL | 2 | 105,000.00 |
| rental | per_month | villa_floor | 5 | Unknown / NULL | 1 | 150,000.00 |

### Filter Properties

Returned 1 result row(s).

The parameterized query used an existing sale record's wilaya, type and price basis with a ±10% price range; the result set was compared with the source CSV.

## Remaining missing values

| Property column | SQL NULL records |
|---|---:|
| listing_id | 19,863 |
| source_url | 19,863 |
| raw_currency | 9,863 |
| raw_price_unit | 19,866 |
| price_text | 19,863 |
| price_dzd | 9,869 |
| price_basis | 19,863 |
| raw_area_unit | 9,863 |
| surface_m2 | 9,863 |
| wilaya_code_raw | 9,885 |
| wilaya_raw | 19,863 |
| commune_raw | 10,000 |
| condition_raw | 19,885 |
| property_condition | 19,885 |
| price_type | 10,022 |
| proximity_to_public_facilities | 10,022 |
| publication_date | 19,885 |
| last_updated_date | 19,863 |
| collection_date | 19,863 |
| rooms | 9,876 |
| bathrooms | 9,885 |
| floor | 9,885 |
| building_age_years | 9,885 |
| condition_score | 9,885 |
| location_tier | 9,885 |
| has_elevator | 9,885 |
| has_parking | 9,885 |
| has_garden_or_terrace | 9,885 |
| has_legal_deed | 9,885 |
| distance_to_center_km | 9,885 |
| inconsistent_land_rooms | 2,050 |
| price_outlier | 36 |
| area_outlier | 36 |
| wilaya_id | 2,403 |
| commune_id | 12,403 |
| price_per_m2_dzd | 19,876 |
| monthly_rent_per_m2_dzd | 19,878 |

## Limitations and Phase 4 readiness

The 19,863 unknown-transaction observations, uncertain units in a supplied dataset, unresolved geographic matches and provisional wilaya code matches remain as documented in Phase 2. Population and population density are unavailable. Aggregated price statistics describe a small asking-price subset with known basis and currency. Extreme advertised values remain flagged, and the means are particularly sensitive to them. The schema and SQL queries support the next phase once analytical populations and geographic confidence are selected.
