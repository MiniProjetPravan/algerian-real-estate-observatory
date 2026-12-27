# Phase 3 — MySQL database report

## Schema design

The database uses normalized InnoDB tables and the `property_details` view. The expansion adds property_source_links, wilaya_population, commune_context and economic_indicators. `properties` references `data_sources`, `property_types`, `wilayas` and `communes`. A composite commune/wilaya foreign key prevents inconsistent geographic assignments. The source listing ID pair, source file/row pair and processed record ID are unique. Property observations retain source values, verified DZD and m² values, dates, attributes and quality flags. Geographic names and coordinates reside in the reference tables. The supplied population table describes 2008, and commune/economic files provide separate contextual indicators with unverified provenance. No population density is fabricated.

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
| data_sources | 7 | 7 | 7 | 0 |
| property_types | 16 | 16 | 16 | 0 |
| wilayas | 58 | 58 | 58 | 0 |
| communes | 1,541 | 1,541 | 1,541 | 0 |
| properties | 20,393 | 20,393 | 20,393 | 0 |
| property_source_links | 6,925 | 6,925 | 6,925 | 0 |
| wilaya_population | 48 | 48 | 48 | 0 |
| commune_context | 115 | 115 | 115 | 0 |
| economic_indicators | 48 | 48 | 48 | 0 |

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
| 20,393 |

### Price Summary

Returned 3 result row(s).

| transaction_type | price_basis | observations | average_dzd | median_dzd |
|---|---|---|---|---|
| sale | per_m2 | 50 | 39,275,570.00 | 82,500.00 |
| sale | total_sale | 7,087 | 84,780,914.80 | 35,500,000.00 |
| rental | per_month | 7 | 285,969,285.71 | 150,000.00 |

### Price Per M2 Summary

Returned 2 result row(s).

| basis | observations | average_dzd | median_dzd |
|---|---|---|---|
| rent_DZD_per_m2_month | 7 | 2,198,697.73 | 1,117.02 |
| sale_DZD_per_m2 | 7,128 | 526,058.63 | 214,976.64 |

### By Wilaya

Returned 45 result row(s).

Ten largest result groups are shown below; all groups were executed and their counts validated.

| wilaya_id | name_en | geo_match_status | observations |
|---|---|---|---|
| DZ016 | Alger | commune_with_wilaya | 5,752 |
| DZ016 | Alger | candidate_code | 2,424 |
| DZ016 | Alger | unique_commune_name | 2,409 |
| DZ031 | Oran | candidate_code | 1,410 |
| DZ016 | Alger | wilaya_only_commune_unmatched | 1,052 |
| DZ025 | Constantine | candidate_code | 904 |
| DZ009 | Blida | candidate_code | 614 |
| Unknown / NULL | Unknown / NULL | unmatched | 606 |
| DZ023 | Annaba | candidate_code | 596 |
| DZ019 | Sétif | candidate_code | 595 |

### By Commune

Returned 164 result row(s).

Ten largest result groups are shown below; all groups were executed and their counts validated.

| commune_id | name_en | geo_match_status | observations |
|---|---|---|---|
| Unknown / NULL | Unknown / NULL | candidate_code | 10,000 |
| Unknown / NULL | Unknown / NULL | wilaya_only_commune_unmatched | 1,075 |
| Unknown / NULL | Unknown / NULL | unmatched | 606 |
| Unknown / NULL | Unknown / NULL | ambiguous_commune | 218 |
| DZ016_cheraga_cheraga | Cheraga | commune_with_wilaya | 208 |
| DZ016_draria_el-achour | El Achour | commune_with_wilaya | 202 |
| DZ016_dar-el-beida_bordj-el-kiffan | Bordj El Kiffan | commune_with_wilaya | 199 |
| DZ016_sidi-mhamed_alger-centre | Alger Centre | commune_with_wilaya | 196 |
| DZ016_cheraga_ouled-fayet | Ouled Fayet | commune_with_wilaya | 193 |
| DZ006_bejaia_bejaia | Bejaia | commune_with_wilaya | 190 |

### By Type

Returned 17 result row(s).

| type_code | observations |
|---|---|
| house_code_0 | 6,944 |
| apartment | 3,129 |
| villa | 2,686 |
| land | 2,105 |
| house_code_1 | 1,559 |
| house_code_2 | 1,497 |
| commercial | 1,133 |
| duplex | 447 |
| unfinished_building | 362 |
| studio | 238 |
| building | 152 |
| warehouse | 100 |
| Unknown / NULL | 16 |
| bungalow | 7 |
| factory | 7 |
| villa_floor | 6 |
| office | 5 |

### By Surface

Returned 11 result row(s).

| transaction_type | price_basis | surface_band_m2 | observations | average_dzd |
|---|---|---|---|---|
| sale | per_m2 | 150 to under 300 | 15 | 96,411,466.67 |
| sale | per_m2 | 300 and above | 23 | 3,449,260.87 |
| sale | per_m2 | 80 to under 150 | 6 | 72,910,000.00 |
| sale | per_m2 | under 80 | 2 | 235,000.00 |
| sale | total_sale | 150 to under 300 | 1,750 | 55,532,478.34 |
| sale | total_sale | 300 and above | 2,267 | 192,907,033.75 |
| sale | total_sale | 80 to under 150 | 1,767 | 28,150,356.87 |
| sale | total_sale | under 80 | 1,294 | 12,629,119.01 |
| rental | per_month | 150 to under 300 | 1 | 105,000.00 |
| rental | per_month | 300 and above | 2 | 675,000.00 |
| rental | per_month | 80 to under 150 | 4 | 500,082,500.00 |

### By Characteristics

Returned 48 result row(s).

| transaction_type | price_basis | type_code | rooms | property_condition | observations | average_dzd |
|---|---|---|---|---|---|---|
| sale | per_m2 | apartment | Unknown / NULL | Unknown / NULL | 3 | 105,000.00 |
| sale | per_m2 | apartment | 3 | Unknown / NULL | 2 | 230,000.00 |
| sale | per_m2 | apartment | 4 | Unknown / NULL | 3 | 243,333.33 |
| sale | per_m2 | duplex | 4 | Unknown / NULL | 1 | 135,000.00 |
| sale | per_m2 | land | Unknown / NULL | Unknown / NULL | 39 | 50,301,500.00 |
| sale | per_m2 | office | Unknown / NULL | Unknown / NULL | 2 | 190,000.00 |
| sale | total_sale | Unknown / NULL | Unknown / NULL | Unknown / NULL | 2 | 165,000,000.00 |
| sale | total_sale | Unknown / NULL | 1 | Unknown / NULL | 1 | 14,000,000.00 |
| sale | total_sale | Unknown / NULL | 3 | Unknown / NULL | 5 | 20,800,000.00 |
| sale | total_sale | Unknown / NULL | 4 | Unknown / NULL | 7 | 374,714,285.71 |
| sale | total_sale | apartment | Unknown / NULL | Unknown / NULL | 2,348 | 21,547,484.83 |
| sale | total_sale | apartment | 2 | Unknown / NULL | 30 | 11,742,666.67 |
| sale | total_sale | apartment | 3 | Unknown / NULL | 98 | 14,177,448.98 |
| sale | total_sale | apartment | 4 | Unknown / NULL | 64 | 20,439,218.75 |
| sale | total_sale | apartment | 5 | Unknown / NULL | 16 | 21,612,500.00 |
| sale | total_sale | apartment | 6 | Unknown / NULL | 3 | 46,666,666.67 |
| sale | total_sale | commercial | Unknown / NULL | Unknown / NULL | 13 | 13,269,230.77 |
| sale | total_sale | commercial | 1 | Unknown / NULL | 6 | 10,383,333.33 |
| sale | total_sale | commercial | 2 | Unknown / NULL | 6 | 10,500,000.00 |
| sale | total_sale | duplex | Unknown / NULL | Unknown / NULL | 362 | 47,887,486.19 |
| sale | total_sale | duplex | 4 | Unknown / NULL | 7 | 18,846,428.57 |
| sale | total_sale | duplex | 5 | Unknown / NULL | 6 | 35,583,333.33 |
| sale | total_sale | duplex | 6 | Unknown / NULL | 1 | 62,000,000.00 |
| sale | total_sale | land | Unknown / NULL | Unknown / NULL | 1,598 | 179,038,177.79 |
| sale | total_sale | office | Unknown / NULL | Unknown / NULL | 2 | 10,600,000.00 |
| sale | total_sale | office | 3 | Unknown / NULL | 1 | 9,500,000.00 |
| sale | total_sale | studio | Unknown / NULL | Unknown / NULL | 195 | 8,951,820.51 |
| sale | total_sale | studio | 1 | Unknown / NULL | 1 | 12,000,000.00 |
| sale | total_sale | unfinished_building | Unknown / NULL | Unknown / NULL | 1 | 35,000,000.00 |
| sale | total_sale | villa | Unknown / NULL | Unknown / NULL | 2,259 | 103,743,860.42 |
| sale | total_sale | villa | 1 | Unknown / NULL | 2 | 102,500,000.00 |
| sale | total_sale | villa | 3 | Unknown / NULL | 9 | 49,268,888.89 |
| sale | total_sale | villa | 4 | Unknown / NULL | 6 | 27,666,666.67 |
| sale | total_sale | villa | 5 | Unknown / NULL | 1 | 10,260,000.00 |
| sale | total_sale | villa | 6 | Unknown / NULL | 22 | 69,813,636.36 |
| sale | total_sale | villa | 7 | Unknown / NULL | 8 | 74,812,500.00 |
| sale | total_sale | villa | 8 | Unknown / NULL | 1 | 57,000,000.00 |
| sale | total_sale | villa | 11 | Unknown / NULL | 1 | 36,000,000.00 |
| sale | total_sale | villa | 13 | Unknown / NULL | 2 | 61,500,000.00 |
| sale | total_sale | villa | 14 | Unknown / NULL | 1 | 35,000,000.00 |
| sale | total_sale | villa | 19 | Unknown / NULL | 1 | 90,000,000.00 |
| sale | total_sale | villa_floor | 5 | Unknown / NULL | 1 | 18,000,000.00 |
| rental | per_month | apartment | 1 | Unknown / NULL | 1 | 150,000.00 |
| rental | per_month | building | 10 | Unknown / NULL | 1 | 1,200,000.00 |
| rental | per_month | commercial | 3 | Unknown / NULL | 1 | 2,000,000,000.00 |
| rental | per_month | villa_floor | 3 | Unknown / NULL | 1 | 75,000.00 |
| rental | per_month | villa_floor | 4 | Unknown / NULL | 2 | 105,000.00 |
| rental | per_month | villa_floor | 5 | Unknown / NULL | 1 | 150,000.00 |

### Filter Properties

Returned 105 result row(s).

The parameterized query used an existing sale record's wilaya, type and price basis with a ±10% price range; the result set was compared with the source CSV.

## Remaining missing values

| Property column | SQL NULL records |
|---|---:|
| listing_id | 19,863 |
| source_url | 19,863 |
| raw_price | 62 |
| raw_currency | 9,925 |
| raw_price_unit | 20,330 |
| price_text | 20,007 |
| price_dzd | 3,249 |
| price_basis | 13,180 |
| raw_area | 48 |
| raw_area_unit | 9,863 |
| surface_m2 | 3,228 |
| wilaya_code_raw | 3,566 |
| wilaya_raw | 13,233 |
| commune_raw | 10,053 |
| type_code | 16 |
| condition_raw | 20,393 |
| property_condition | 20,393 |
| price_type | 10,530 |
| proximity_to_public_facilities | 10,530 |
| publication_date | 20,393 |
| last_updated_date | 20,371 |
| collection_date | 20,007 |
| rooms | 10,050 |
| bathrooms | 10,393 |
| floor | 10,393 |
| building_age_years | 10,393 |
| condition_score | 10,393 |
| location_tier | 10,393 |
| has_elevator | 10,393 |
| has_parking | 10,393 |
| has_garden_or_terrace | 10,393 |
| has_legal_deed | 10,393 |
| distance_to_center_km | 10,393 |
| inconsistent_land_rooms | 2,118 |
| price_outlier | 126 |
| area_outlier | 115 |
| wilaya_id | 824 |
| commune_id | 11,899 |
| price_per_m2_dzd | 13,265 |
| monthly_rent_per_m2_dzd | 20,386 |

## Limitations and Phase 4 readiness

The remaining unknown-transaction observations, unverified raw units, unresolved locations and provisional wilaya code matches are documented. Matched rows from the supplied sale export have confirmed DZD/m² units and source links. Population is historical 2008, density is unavailable. Price summaries separate bases and transaction types. Extreme advertised values remain flagged, and the means are particularly sensitive to them. The schema and SQL queries support the next phase once analytical populations and geographic confidence are selected.
