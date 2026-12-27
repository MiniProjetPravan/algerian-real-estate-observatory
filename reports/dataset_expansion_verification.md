# Dataset expansion — targeted final verification

**Date:** 27 December 2026
**LLM:** GPT-6 (Codex)
**Scope:** Final verification of existing expansion, without restarting acquisition or model training. Phase 8 remains paused. See the [original expansion](dataset_expansion.md), [Gemini continuation](dataset_expansion_progress.md) and [verification prompt](../prompts/dataset_expansion_verification.md).

## Reconciliation and application

All six original root CSV files are byte-identical to the corresponding local raw/context snapshots. The 28,093 raw property rows yield 20,393 unique cleaned records and 7,700 excluded/reconciled records. All 19,885 pre-expansion IDs remain in the integrated snapshot. Independently compared every cleaned record_id with live MySQL 8.0.46 and the complete unfiltered REST CSV export. Each contains precisely the same 20,393 unique IDs. The dashboard API counts match the database.

| Primary stored source | Unknown | Sale | Rental | Total |
|---|---:|---:|---:|---:|
| house_prices | 10,000 | 0 | 0 | 10,000 |
| real_estate | 3,180 | 6,683 | 0 | 9,863 |
| Lkeria | 0 | 379 | 7 | 386 |
| annonces_darrna | 0 | 144 | 0 | 144 |
| **Total** | **13,180** | **7,206** | **7** | **20,393** |

The supplied annonce export has 7,106 rows. Its 6,683 uniquely matched Kaggle rows and 242 matching Lkeria listing IDs are represented through 6,925 relational source links. Its 144 Darrna rows are stored as distinct properties; the 37 ambiguous Kaggle signature candidates are audited rather than counted as new properties. The source filters follow links so overlapping source observations appear once in the unfiltered inventory. The context endpoint exposes 48 historical population rows, 115 matched commune rows and 48 national economic indicator rows. Geographic coverage is 25 linked wilayas and 117 communes; 824 property rows lack wilaya IDs and 11,899 lack commune IDs.

The unfiltered API carries 17,144 DZD amounts, 17,165 standardized surfaces and 7,144 comparable known-transaction price amounts. The median total asking sale price is 35,500,000 DZD (7,087 usable prices). The source-specific raw and exploratory views remain accessible.

## Investigation of unknown transactions

The original algeria_house_prices.csv has 10,000 rows and columns for wilaya_code, location_tier, property_type, surface_m2, rooms, bathrooms, floor, building_age_years, condition_score, amenities, distance_to_center_km and price_dzd. There is no transaction, price basis, year, period or listing URL. The supplied file name and price_dzd column establish neither a sale nor a rent. The original source documentation and data dictionary remain unavailable. The user authorized an exploratory DZD target earlier, and the three property type code meanings remain provisional.

The original algeria_realEstate_dataset.csv has 10,305 raw rows with asset_type, location, area, proximity_to_public_facilities, price_type and price (plus index). It has no transaction field, currency/period marker or listing identity. In the remaining 3,180 unknown records, price_type is NEGOTIABLE (2,642), FIXED (373) or OFFERED (165), indicating negotiation terms rather than sale/rental. Property categories include commercial (1,105), apartment (528), land (459), unfinished building (361), villa (352), building (149), warehouse (100), duplex (70), studio (42), factory (7) and bungalow (7). None identify tenure. The user confirmed the sale basis, DZD and m² units of annonces_final.csv. This supports the 6,683 unique linked originals, which are all stored as sales. There is no reliable matching evidence for the remaining 3,180 individual records; 37 ambiguous new signatures remain in the exclusion audit. Price magnitude, property type, negotiation category and location alone do not establish transaction status.

No classification was invented. Unknown records remain available to the explorer, filters, counts and appropriate raw/source-specific statistics. No unknown record has a non-null standardized sale/rental price basis or derived sale/rental rate. Zero sale rows have rental rates and zero rental rows have sale rates.

## Statistics and machine learning

The sale-total, sale-unit and rental cohorts explicitly filter by transaction and compatible price basis. Unknown records are separate. The raw source descriptive cohort includes raw original amounts, whose units/transaction meanings remain partly undocumented; it cannot establish sale/rental comparisons. The original 10,000-row exploratory cohort is not treated as a verified sale or rental cohort.

Re-executed analysis.verify_analysis --reproduce against MySQL. It passed with 20,393 property records, nine cohorts, eight hypotheses, 346 correlation cells and five figures. The generated artifacts reproduced byte-for-byte.

Both saved Joblib models were loaded and directly evaluated on their independent grouped held-out rows. The observed metrics matched the reported JSON to numerical precision. Split groups were disjoint, all sale-model eligible records have transaction_type=sale and total-sale basis; the original model's eligible population contains only unknown labels, and neither model includes the seven known rental listings. The sale model inputs are wilaya, type, surface and optional commune. The original model uses the 14 documented/coded input features in its metadata. No price-derived input is used in either.

| Scope / model | Eligible | Train | Test | Test MAE (DZD) | Test RMSE (DZD) | Test R² | Median absolute error (DZD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original exploratory, Gradient Boosting | 10,000 | 7,999 | 2,001 | 2,097,488 | 3,529,121 | 0.975635 | 1,271,633 |
| Residential sale, Gradient Boosting | 5,403 | 4,542 | 861 | 19,925,778 | 35,762,265 | 0.750096 | 9,424,290 |

The original model estimates the supplied unverified DZD target. Without documented transaction labels, its true sale/rental composition cannot be established, so its output and metrics cannot be interpreted as a verified asking-sale model. The sale scope is the default and estimates residential asking-sale amounts. Neither scope represents completed sales or official valuations. The different targets make cross-scope accuracy-improvement claims inappropriate. The previous full retraining reproduced all four metrics for both scopes; this targeted audit directly checked the saved selected estimators.

## Automated checks and repository

The full current test suite ran against live MySQL and real Chrome: **60 passed in 117.67 seconds**. This independently confirms the previous Codex and Gemini results. The suite includes acquisition checkpoint and retry tests, API filters and export, context/provenance links and both ML scopes, browser charts/maps, navigation, AJAX estimation, empty and error states and mobile layout. Reviewed the sale estimation screenshot; its feature-importance chart rendered all four features.

The staged expansion and valid unstaged wording change have been preserved. Documentation examples and currently labelled metrics were reconciled to the expanded results; prior phase reports are explicitly historical where applicable. Raw CSVs, local database files, credentials, logs and both models remain excluded from Git. The pre-commit object storage was approximately 5.09 MiB, below 20 MB. The paused Phase 8 prompt, report draft and backup were left outside the expansion commit.

Ouedkniss Article 9 requires prior written permission for extraction. No permission was provided; no further Ouedkniss scraping was attempted. Other remaining limits include uncertain original source provenance and rights, unknown transaction/units, historical population, unresolved geo matches, highly concentrated Alger coverage and small rental sample. See [Ouedkniss terms](https://www.ouedkniss.com/legals?lang=en).
