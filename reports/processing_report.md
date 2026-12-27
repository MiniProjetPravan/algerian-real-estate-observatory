# Phase 2 — Data processing report

## Actual execution results

| Metric | Before | After |
|---|---:|---:|
| Property observations | 28,093 | 20,393 |
| Repeated observations under deduplication rules | 7,689 | 0 |
| Nonpositive price/area after duplicate filtering | 11 | 0 |
| Distinct raw wilaya codes | 25 | 24 |
| Distinct raw commune labels | 209 | 170 |
| Reference wilaya IDs (including candidate codes) | 0 | 25 |
| Reference commune IDs | 0 | 117 |

All validation checks passed. Source row references are retained in both accepted and removed records. Raw input files remain intact.

## Source counts and distinct types

| Source | Before | After |
|---|---:|---:|
| house_prices | 10,000 | 10,000 |
| real_estate | 10,305 | 9,863 |
| lkeria | 682 | 386 |
| annonces_kaggle | 6,720 | 0 |
| annonces_lkeria | 242 | 0 |
| annonces_darrna | 144 | 144 |

| Raw property type | Before | After |
|---|---:|---:|
| 0 | 6,944 | 6,944 |
| 1 | 1,559 | 1,559 |
| 2 | 1,497 | 1,497 |
| Appartement | 2,938 | 264 |
| Appartement F3 meublé | 10 | 5 |
| Appartement F4 meublé | 16 | 8 |
| Bureau | 5 | 5 |
| Carcasse | 1 | 1 |
| Commerce | 1 | 1 |
| Duplex | 392 | 16 |
| Immeuble | 4 | 3 |
| Local | 30 | 28 |
| Niveau de villa | 7 | 6 |
| Studio | 200 | 3 |
| Terrain | 1,695 | 66 |
| Villa | 2,485 | 122 |
| Villa meublé | 4 | 2 |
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
| unknown | 16 |
| bungalow | 7 |
| factory | 7 |
| villa_floor | 6 |
| office | 5 |

### Removed records by reason

| Category | Records |
|---|---:|
| matching_source_signature | 6,683 |
| identical_source_attributes_candidate | 431 |
| repeated_listing_identity | 296 |
| matching_lkeria_listing_id | 242 |
| ambiguous_source_signature | 37 |
| nonpositive_price_or_area | 11 |

### Transaction groups

| Category | Records |
|---|---:|
| unknown | 13,180 |
| sale | 7,206 |
| rental | 7 |

### Geographic join status

| Category | Records |
|---|---:|
| candidate_code | 10,000 |
| commune_with_wilaya | 6,085 |
| unique_commune_name | 2,409 |
| wilaya_only_commune_unmatched | 1,075 |
| unmatched | 606 |
| ambiguous_commune | 218 |

### Geographic coverage by wilaya

| Category | Records |
|---|---:|
| Alger | 11,637 |
| Oran | 1,446 |
| Constantine | 908 |
| unmatched | 824 |
| Béjaïa | 733 |
| Blida | 619 |
| Annaba | 599 |
| Sétif | 595 |
| Tipaza | 535 |
| Boumerdès | 495 |
| Tlemcen | 406 |
| Tizi Ouzou | 394 |
| Sidi Bel Abbès | 291 |
| Mostaganem | 284 |
| El Tarf | 208 |
| Biskra | 197 |
| Jijel | 194 |
| Skikda | 16 |
| Chlef | 3 |
| Mascara | 2 |
| Bordj Bou Arreridj | 2 |
| Oum El Bouaghi | 1 |
| Aïn Defla | 1 |
| Ouargla | 1 |
| Batna | 1 |
| Aïn Témouchent | 1 |

## Missing values

Before counts below refer to the aligned input schema before deduplication/cleaning and geographic enrichment. `—` means the output field did not exist at that stage.

| Column | Before | After |
|---|---:|---:|
| record_id | 0 | 0 |
| source | 0 | 0 |
| source_file | 0 | 0 |
| source_row | 0 | 0 |
| listing_id | 20,305 | 19,863 |
| source_url | 27,025 | 19,863 |
| raw_price | 116 | 62 |
| raw_currency | 10,421 | 9,925 |
| raw_price_unit | 28,007 | 20,330 |
| price_text | 27,411 | 20,007 |
| price_dzd | 10,421 | 3,249 |
| price_basis | 20,305 | 13,180 |
| raw_area | 90 | 48 |
| raw_area_unit | 10,305 | 9,863 |
| surface_m2 | 10,395 | 3,228 |
| wilaya_code_raw | 10,987 | 3,566 |
| wilaya_raw | 20,398 | 13,233 |
| commune_raw | 10,093 | 10,053 |
| property_type_raw | 0 | 0 |
| property_type | 31 | 16 |
| transaction_type | 0 | 0 |
| condition_raw | 28,093 | 20,393 |
| condition | 28,093 | 20,393 |
| price_type | 17,788 | 10,530 |
| proximity_to_public_facilities | 11,068 | 10,530 |
| publication_date | 28,093 | 20,393 |
| last_updated_date | 28,068 | 20,371 |
| collection_date | 27,411 | 20,007 |
| rooms | 17,390 | 10,050 |
| bathrooms | 18,093 | 10,393 |
| floor | 18,093 | 10,393 |
| building_age_years | 18,093 | 10,393 |
| condition_score | 18,093 | 10,393 |
| location_tier | 18,093 | 10,393 |
| has_elevator | 18,093 | 10,393 |
| has_parking | 18,093 | 10,393 |
| has_garden_or_terrace | 18,093 | 10,393 |
| has_legal_deed | 18,093 | 10,393 |
| distance_to_center_km | 18,093 | 10,393 |
| price_placeholder | — | 0 |
| inconsistent_land_rooms | — | 2,118 |
| invalid_characteristics | — | 0 |
| price_outlier | — | 126 |
| area_outlier | — | 115 |
| extreme_price_screen | — | 0 |
| wilaya_id | — | 824 |
| wilaya_name | — | 824 |
| wilaya_code_candidate | — | 824 |
| commune_id | — | 11,899 |
| commune_name | — | 11,899 |
| latitude | — | 824 |
| longitude | — | 824 |
| coordinate_level | — | 824 |
| geo_source_url | — | 824 |
| geo_match_status | — | 0 |
| price_per_m2_dzd | — | 13,265 |
| monthly_rent_per_m2_dzd | — | 20,386 |
| cross_source_duplicate_candidate | — | 0 |

### Native inputs

- `data/raw/open_data/algeria_house_prices.csv` — 10,000 records. Missing by column: wilaya_code=0, location_tier=0, property_type=0, surface_m2=0, rooms=0, bathrooms=0, floor=0, building_age_years=0, condition_score=0, has_elevator=0, has_parking=0, has_garden_or_terrace=0, has_legal_deed=0, distance_to_center_km=0, price_dzd=0.
- `data/raw/open_data/algeria_realEstate_dataset.csv` — 10,305 records. Missing by column: Unnamed: 0=0, asset_type=0, location=0, area=0, proximity_to_public_facilities=0, price_type=0, price=0.
- `data/raw/lkeria_20261226T133640192727Z/listings.csv` — 3 records. Missing by column: listing_id=0, price=0, currency=0, price_unit=0, price_text=0, surface_m2=0, wilaya=0, commune=0, property_type=0, transaction_type=0, rooms=0, condition=3, floor=3, publication_date=3, last_updated_date=0, collection_date=0, source_url=0.
- `data/raw/lkeria_20261226T133723906454Z/listings.csv` — 22 records. Missing by column: listing_id=0, price=0, currency=0, price_unit=3, price_text=0, surface_m2=0, wilaya=0, commune=0, property_type=0, transaction_type=0, rooms=12, condition=22, floor=22, publication_date=22, last_updated_date=0, collection_date=0, source_url=0.
- `data/raw/lkeria_20261227T093418586873Z/listings.csv` — 379 records. Missing by column: listing_id=0, price=62, currency=62, price_unit=323, price_text=0, surface_m2=48, wilaya=53, commune=53, property_type=0, transaction_type=0, rooms=158, condition=379, floor=379, publication_date=379, last_updated_date=379, collection_date=0, source_url=0.
- `data/raw/lkeria_20261227T094307529289Z/listings.csv` — 192 records. Missing by column: listing_id=0, price=33, currency=33, price_unit=184, price_text=0, surface_m2=28, wilaya=28, commune=28, property_type=0, transaction_type=0, rooms=32, condition=192, floor=192, publication_date=192, last_updated_date=192, collection_date=0, source_url=0.
- `data/raw/lkeria_20261227T094341538756Z/listings.csv` — 86 records. Missing by column: listing_id=0, price=21, currency=21, price_unit=86, price_text=0, surface_m2=14, wilaya=12, commune=12, property_type=0, transaction_type=0, rooms=56, condition=86, floor=86, publication_date=86, last_updated_date=86, collection_date=0, source_url=0.
- `data/raw/open_data/annonces_final.csv` — 7,106 records. Missing by column: id=0, type=0, url=6720, wilaya=0, nom_wilaya=0, commune=0, surface=0, pieces=6827, promotion=6720, prix_total=0, prix_m2=0, source=0, proximite=386.

## Flags and derived variables

- `price_outlier` — 497 flagged, 126 unassessed.
- `area_outlier` — 559 flagged, 115 unassessed.
- `extreme_price_screen` — 209 flagged, 0 unassessed.
- `price_placeholder` — 7 flagged, 0 unassessed.
- `inconsistent_land_rooms` — 3 flagged, 2,118 unassessed.
- `invalid_characteristics` — 0 flagged, 0 unassessed.
- `cross_source_duplicate_candidate` — 4 flagged, 0 unassessed.
- Sale price per square metre available for 7,128 records.
- Monthly rent per square metre available for 7 records.

## Decisions and remaining limitations

- Exact repeated source attributes are treated as duplicate candidates and collapsed, with excluded rows retained in the audit CSV. Lkeria observations share a stable listing ID across snapshots; the original canonical records and earliest expansion captures are preserved. Matching supplied Kaggle signatures and stable Lkeria IDs are linked without double counting. Ambiguous signatures are audited; other candidates are flagged rather than deleted. The supplied files may represent different or synthetic populations.
- House prices use the documented column units (DZD and m²), but the price basis, transaction type, coded property types, score definitions and geographic code semantics are undocumented. Their provider code joins are marked `candidate_code`; use those only provisionally. The second CSV retains unknown raw units. Rows matched to annonces_final have standardized sale prices and surfaces based on the user-confirmed export and recorded provenance links. Other original amounts remain raw. No centime conversion was needed for the observed inputs; explicitly labeled centimes would be divided by 100.
- Lkeria sale cards without a suffix are interpreted as total asking prices, per-m² amounts are preserved as rates, and monthly rental amounts retain their month basis. A literal 1 DZD asking value is flagged as a potential placeholder and excluded from derived prices. Land room counts are flagged and nulled where inconsistent. No expensive record was removed for price magnitude alone.
- Log-scale 1.5×IQR flags are calculated within source, raw property type, transaction type, basis and units, with at least ten positive values and nonzero IQR. Sparse groups are unassessed. An additional numerical screen above one billion identifies possible extreme values, including amounts in unknown units.
- Geographic joins use normalized exact names, verified parent relationships, unique global commune matches when no wilaya is given, and two explicit Lkeria Alger spelling variants (Haraoua/Herraoua and Douera/Douira). Unmatched or ambiguous locations are retained. Coordinates describe administrative reference entities. The reference vintage is 58 wilayas. The API snapshot has no population or density data. The separate supplied historical population and commune/economic context are matched and audited; construction dates remain unavailable and observed building age is preserved.
- Sale, rental and unknown transactions have separate local exports. The unknown group and records with unresolved price/area units need provenance verification before quantitative price comparisons.
- Geographic source snapshot: `open_admin_data_20261226T133653918178Z` (Open Admin Data, see the Phase 1 acquisition report for attribution).

## Phase 3 readiness

The structured, validated dataset and traceable source/audit records are available. Analyses must select verified units, comparable price bases and suitable geographic match confidence. Confirm the supplied files' provenance before relying on them for market inference.
