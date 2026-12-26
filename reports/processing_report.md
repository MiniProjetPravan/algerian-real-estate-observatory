# Phase 2 — Data processing report

## Actual execution results

| Metric | Before | After |
|---|---:|---:|
| Property observations | 20,330 | 19,885 |
| Repeated observations under deduplication rules | 434 | 0 |
| Nonpositive price/area after duplicate filtering | 11 | 0 |
| Distinct raw wilaya codes | 16 | 16 |
| Distinct raw commune labels | 74 | 74 |
| Reference wilaya IDs (including candidate codes) | 0 | 16 |
| Reference commune IDs | 0 | 50 |

All validation checks passed. Source row references are retained in both accepted and removed records. Raw input files remain intact.

## Source counts and distinct types

| Source | Before | After |
|---|---:|---:|
| house_prices | 10,000 | 10,000 |
| real_estate | 10,305 | 9,863 |
| lkeria | 25 | 22 |

| Raw property type | Before | After |
|---|---:|---:|
| 0 | 6,944 | 6,944 |
| 1 | 1,559 | 1,559 |
| 2 | 1,497 | 1,497 |
| Appartement | 1 | 1 |
| Duplex | 1 | 1 |
| Immeuble | 2 | 1 |
| Local | 3 | 2 |
| Niveau de villa | 5 | 4 |
| Terrain | 12 | 12 |
| Villa | 1 | 1 |
| appartement | 2,996 | 2,865 |
| bungalow | 7 | 7 |
| carcasse | 369 | 361 |
| duplex | 480 | 431 |
| hangar | 108 | 100 |
| immeuble | 153 | 149 |
| local | 1,137 | 1,105 |
| studio | 265 | 235 |
| terrain | 2,127 | 2,039 |
| usine | 7 | 7 |
| villa | 2,656 | 2,564 |

### Standardized property types

| Category | Records |
|---|---:|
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

### Removed records by reason

| Category | Records |
|---|---:|
| identical_source_attributes_candidate | 431 |
| nonpositive_price_or_area | 11 |
| repeated_listing_identity | 3 |

### Transaction groups

| Category | Records |
|---|---:|
| unknown | 19,863 |
| sale | 15 |
| rental | 7 |

### Geographic join status

| Category | Records |
|---|---:|
| candidate_code | 10,000 |
| unique_commune_name | 7,460 |
| unmatched | 1,754 |
| ambiguous_commune | 649 |
| commune_with_wilaya | 22 |

### Geographic coverage by wilaya

| Category | Records |
|---|---:|
| Alger | 9,902 |
| unmatched | 2,403 |
| Oran | 1,410 |
| Constantine | 904 |
| Blida | 616 |
| Annaba | 596 |
| Sétif | 595 |
| Béjaïa | 516 |
| Tipaza | 501 |
| Boumerdès | 488 |
| Tlemcen | 401 |
| Tizi Ouzou | 386 |
| Sidi Bel Abbès | 291 |
| Mostaganem | 280 |
| El Tarf | 207 |
| Biskra | 197 |
| Jijel | 192 |

## Missing values

Before counts below refer to the aligned input schema before deduplication/cleaning and geographic enrichment. `—` means the output field did not exist at that stage.

| Column | Before | After |
|---|---:|---:|
| record_id | 0 | 0 |
| source | 0 | 0 |
| source_file | 0 | 0 |
| source_row | 0 | 0 |
| listing_id | 20,305 | 19,863 |
| source_url | 20,305 | 19,863 |
| raw_price | 0 | 0 |
| raw_currency | 10,305 | 9,863 |
| raw_price_unit | 20,308 | 19,866 |
| price_text | 20,305 | 19,863 |
| price_dzd | 10,305 | 9,869 |
| price_basis | 20,305 | 19,863 |
| raw_area | 0 | 0 |
| raw_area_unit | 10,305 | 9,863 |
| surface_m2 | 10,305 | 9,863 |
| wilaya_code_raw | 10,330 | 9,885 |
| wilaya_raw | 20,305 | 19,863 |
| commune_raw | 10,000 | 10,000 |
| property_type_raw | 0 | 0 |
| property_type | 0 | 0 |
| transaction_type | 0 | 0 |
| condition_raw | 20,330 | 19,885 |
| condition | 20,330 | 19,885 |
| price_type | 10,025 | 10,022 |
| proximity_to_public_facilities | 10,025 | 10,022 |
| publication_date | 20,330 | 19,885 |
| last_updated_date | 20,305 | 19,863 |
| collection_date | 20,305 | 19,863 |
| rooms | 10,317 | 9,876 |
| bathrooms | 10,330 | 9,885 |
| floor | 10,330 | 9,885 |
| building_age_years | 10,330 | 9,885 |
| condition_score | 10,330 | 9,885 |
| location_tier | 10,330 | 9,885 |
| has_elevator | 10,330 | 9,885 |
| has_parking | 10,330 | 9,885 |
| has_garden_or_terrace | 10,330 | 9,885 |
| has_legal_deed | 10,330 | 9,885 |
| distance_to_center_km | 10,330 | 9,885 |
| price_placeholder | — | 0 |
| inconsistent_land_rooms | — | 2,050 |
| invalid_characteristics | — | 0 |
| price_outlier | — | 36 |
| area_outlier | — | 36 |
| extreme_price_screen | — | 0 |
| wilaya_id | — | 2,403 |
| wilaya_name | — | 2,403 |
| wilaya_code_candidate | — | 2,403 |
| commune_id | — | 12,403 |
| commune_name | — | 12,403 |
| latitude | — | 2,403 |
| longitude | — | 2,403 |
| coordinate_level | — | 2,403 |
| geo_source_url | — | 2,403 |
| geo_match_status | — | 0 |
| price_per_m2_dzd | — | 19,876 |
| monthly_rent_per_m2_dzd | — | 19,878 |
| cross_source_duplicate_candidate | — | 0 |

### Native inputs

- `data/raw/open_data/algeria_house_prices.csv` — 10,000 records. Missing by column: wilaya_code=0, location_tier=0, property_type=0, surface_m2=0, rooms=0, bathrooms=0, floor=0, building_age_years=0, condition_score=0, has_elevator=0, has_parking=0, has_garden_or_terrace=0, has_legal_deed=0, distance_to_center_km=0, price_dzd=0.
- `data/raw/open_data/algeria_realEstate_dataset.csv` — 10,305 records. Missing by column: Unnamed: 0=0, asset_type=0, location=0, area=0, proximity_to_public_facilities=0, price_type=0, price=0.
- `data/raw/lkeria_20261226T133640192727Z/listings.csv` — 3 records. Missing by column: listing_id=0, price=0, currency=0, price_unit=0, price_text=0, surface_m2=0, wilaya=0, commune=0, property_type=0, transaction_type=0, rooms=0, condition=3, floor=3, publication_date=3, last_updated_date=0, collection_date=0, source_url=0.
- `data/raw/lkeria_20261226T133723906454Z/listings.csv` — 22 records. Missing by column: listing_id=0, price=0, currency=0, price_unit=3, price_text=0, surface_m2=0, wilaya=0, commune=0, property_type=0, transaction_type=0, rooms=12, condition=22, floor=22, publication_date=22, last_updated_date=0, collection_date=0, source_url=0.

## Flags and derived variables

- `price_outlier` — 919 flagged, 36 unassessed.
- `area_outlier` — 581 flagged, 36 unassessed.
- `extreme_price_screen` — 208 flagged, 0 unassessed.
- `price_placeholder` — 6 flagged, 0 unassessed.
- `inconsistent_land_rooms` — 1 flagged, 2,050 unassessed.
- `invalid_characteristics` — 0 flagged, 0 unassessed.
- `cross_source_duplicate_candidate` — 0 flagged, 0 unassessed.
- Sale price per square metre available for 9 records.
- Monthly rent per square metre available for 7 records.

## Decisions and remaining limitations

- Exact repeated source attributes are treated as duplicate candidates and collapsed, with excluded rows retained in the audit CSV. Lkeria observations share a stable listing ID across snapshots and the newest observation is retained. Cross-source matching screens exact commune/type/raw price/raw area candidates, but there are no common reliable listing identifiers between the supplied files and Lkeria. Candidate matches are flagged rather than deleted. The supplied files may represent different or synthetic populations.
- House prices use the documented column units (DZD and m²), but the price basis, transaction type, coded property types, score definitions and geographic code semantics are undocumented. Their provider code joins are marked `candidate_code`; use those only provisionally. The second CSV has unknown price and area units, so normalized values remain empty. Original numeric amounts are available for review. No centime conversion was needed for the observed inputs; explicitly labeled centimes would be divided by 100.
- Lkeria sale cards without a suffix are interpreted as total asking prices, per-m² amounts are preserved as rates, and monthly rental amounts retain their month basis. A literal 1 DZD asking value is flagged as a potential placeholder and excluded from derived prices. Land room counts are flagged and nulled where inconsistent. No expensive record was removed for price magnitude alone.
- Log-scale 1.5×IQR flags are calculated within source, raw property type, transaction type, basis and units, with at least ten positive values and nonzero IQR. Sparse groups are unassessed. An additional numerical screen above one billion identifies possible extreme values, including amounts in unknown units.
- Geographic joins use normalized exact names, verified parent relationships, unique global commune matches when no wilaya is given, and two explicit Lkeria Alger spelling variants (Haraoua/Herraoua and Douera/Douira). Unmatched or ambiguous locations are retained. Coordinates describe administrative reference entities. The reference vintage is 58 wilayas. There is no population, density or construction-date data; observed building age is preserved.
- Sale, rental and unknown transactions have separate local exports. The unknown group and records with unresolved price/area units need provenance verification before quantitative price comparisons.
- Geographic source snapshot: `open_admin_data_20261226T133653918178Z` (Open Admin Data, see the Phase 1 acquisition report for attribution).

## Phase 3 readiness

The structured, validated dataset and traceable source/audit records are available. Analyses must select verified units, comparable price bases and suitable geographic match confidence. Confirm the supplied files' provenance before relying on them for market inference.
