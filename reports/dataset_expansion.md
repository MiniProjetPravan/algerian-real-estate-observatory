# Dataset expansion — verification report

## Scope and source inspection

Phase 8 was paused at the user's request. The original verification outputs and draft report remain preserved locally. The four new CSVs are kept unchanged at the project root and copied to ignored raw/context snapshot directories.

| New input | Rows | Columns | Findings |
|---|---:|---:|---|
| annonces_final.csv | 7,106 | 13 | 7,106 unique IDs, 22 reported wilayas, 143 commune strings, 5 categories. All prices and surfaces positive. 6,720 Kaggle-labelled, 242 Lkeria-labelled and 144 Darrna-labelled. |
| communes.csv | 141 | 7 | Coordinate and centre-distance fields complete. 91 missing schools and stops values. After matching, 115 unique communes; 7 duplicate aliases and 19 unmatched rows audited. |
| population.csv | 48 | 3 | Historical population_2008 for 48 wilaya codes; no missing or duplicate rows. All 48 codes joined to reference IDs provisionally. |
| economie.csv | 48 | 3 | Annual values 2010–2025 for inflation_pct, pib_par_habitant_usd and population_urbaine_pct. Unique indicator/year pairs; no missing values. |

The sale export includes id, type, url, wilaya, nom_wilaya, commune, surface, pieces, promotion, prix_total, prix_m2, source and proximite. Types are 2,579 apartments, 2,316 villas, 1,635 land parcels, 377 duplexes and 199 studios. The user confirmed all rows are sales, total prices in DZD and surfaces in m². The provided price/m² agrees with total/surface within DZD 1 for all 7,106 rows. URL and promotion are missing in 6,720 rows, rooms in 6,827 and proximity in 386. Promotion is retained in the raw file for review and omitted from model inputs because of its sparsity. The original price/m² values are preserved in raw data; standardized rates are derived consistently from compatible totals and surfaces. The export is heavily concentrated in Alger (6,784 rows). The source labels and embedded URLs are retained; collection method, dates, distribution rights and full provenance remain unverified. Population and national indicators are separate historical/contextual records. No individual listing date or population density is inferred. Source commune coordinates remain separate from Open Admin Data reference coordinates.

## Permitted acquisition

Ouedkniss presents a JavaScript-based real-estate section with sale/rental categories. The current robots.txt allows paths, but Article 9 of its terms prohibits reuse/extraction without prior written permission. No such permission was provided. Therefore zero Ouedkniss records were collected and no undocumented/private access method was used. [Terms](https://www.ouedkniss.com/legals?lang=en) · [robots.txt](https://www.ouedkniss.com/robots.txt) · [Real estate section](https://www.ouedkniss.com/immobilier/1).

The existing Lkeria scraper had been bounded to 22 records in Phase 1. The expanded scraper uses its public listing-card pages, a declared academic user-agent, robots.txt checks, at least three seconds between requests, sale-only and card-only modes, per-page CSV/checkpoints, resume support, deduplication and bounded retries for transient failures. It stops on access denial/rate limiting or unexpected page layouts. Lkeria's [legal notice](https://www.lkeria.com/Mentions-Legales.html) was reviewed, and actual robots.txt permitted the declared agent. No CAPTCHA, authentication or contact details were used.

| Snapshot | Pages with cards | Sale rows | New distinct IDs beyond earlier snapshots |
|---|---:|---:|---:|
| General listings, 20261227T093418586873Z | 30 | 379 | 364 |
| Apartment sales, 20261227T094307529289Z | 10 | 192 | 0 |
| Villa sales, 20261227T094341538756Z | 5 | 86 | 0 |
| **New collection** | **45** | **657** | **364** |

The general collection reached an empty/unexpected page 31 and stopped with its 379 records saved. Both residential category sequences exhausted their pagination. All 278 category rows already appeared in general collection. The 379 unique sale IDs (9 wilayas) across the new three captures include 15 previously collected listings. The 386 total distinct Lkeria records include seven prior rentals. No thousands of new unique records are claimed. Preserve the raw captures, including their manifests and checkpoints.

Reproduce the policy-compliant capture with these commands, for a fresh snapshot which may differ:

~~~powershell
python -m acquisition.scraper --limit 1000 --max-pages 100 --delay 3 --cards-only --sale-only
python -m acquisition.scraper --limit 1000 --max-pages 50 --delay 3 --cards-only --sale-only --start-url https://www.lkeria.com/annonces/immobilier/vente/appartement
python -m acquisition.scraper --limit 1000 --max-pages 50 --delay 3 --cards-only --sale-only --start-url https://www.lkeria.com/annonces/immobilier/vente/villa
~~~

Resume with --resume data/raw/lkeria_<run> and matching card-only/sale-only modes. Do not retry a policy/access stop. Use the exact preserved snapshots to reproduce this audit.

## Reconciliation and integration decisions

| Property source | Raw before | Raw after | Cleaned before | Cleaned after | Result |
|---|---:|---:|---:|---:|---|
| house_prices | 10,000 | 10,000 | 10,000 | 10,000 | All retained |
| real_estate | 10,305 | 10,305 | 9,863 | 9,863 | 6,683 linked and standardized as sales |
| Lkeria captures | 25 | 682 | 22 | 386 | 364 additional distinct listings |
| annonces_final Kaggle | 0 | 6,720 | 0 | 0 separate | 6,683 links, 37 ambiguous candidates audited |
| annonces_final Lkeria | 0 | 242 | 0 | 0 separate | All 242 matched by listing ID |
| annonces_final Darrna | 0 | 144 | 0 | 144 | All retained |
| **Total** | **20,330** | **28,093** | **19,885** | **20,393** | **+508 unique records** |

The Kaggle derivative is matched against existing real_estate records by normalized type/place, original price, proximity and surface within 1 m²; exact area is preferred. The 6,683 unambiguous matches retain their original record ID and raw attributes, and gain standardized DZD/m² values, sale/total basis and supplied geographic information. The 37 ambiguous matches are retained in the raw/exclusion audit without arbitrarily assigning them or treating them as new properties. The 242 Lkeria rows match already collected stable listing IDs; the collected price basis remains authoritative and missing fields may be enriched. Source attribution remains accessible through 6,925 property_source_links records. Repeated captures keep stable earlier record IDs, preserving all 19,885 previous property records. Optional missing prices, surfaces and characteristics are retained; price-dependent analyses use available comparable values only.

Exclusions: 431 same-source repeated attribute rows, 296 repeated Lkeria IDs, 6,683 matched Kaggle copies, 242 matched Lkeria copies, 37 ambiguous signatures and 11 invalid nonpositive rows. Total 7,700, of which 7,689 duplicates/overlaps/ambiguous candidates. Raw source copies and all exclusion reasons remain local.

| Measure | Before | After |
|---|---:|---:|
| Integrated and MySQL property rows | 19,885 | 20,393 |
| Known sale transactions | 15 | 7,206 |
| Known rental transactions | 7 | 7 |
| Unknown transactions | 19,863 | 13,180 |
| DZD amount available | 10,016 | 17,144 |
| Surface in m² available | 10,022 | 17,165 |
| Distinct joined wilayas | 16 | 25 |
| Distinct joined communes | 50 | 117 |
| Original exploratory ML eligibility | 10,000 | 10,000 |
| Comparable residential sale ML eligibility | 2 candidates previously insufficient | 5,403 |
| Total distinct eligible across the two model scopes | 10,000 trained | 15,403 |

The MySQL schema now contains the geographic context tables wilaya_population (48), commune_context (115), economic_indicators (48), and property_source_links (6,925) in addition to the original tables. The 2008 population data applies only to the historical 48 code candidates. Commune names are matched by wilaya and normalized name; aliases are deduplicated by completeness, with the seven excluded context rows and 19 unmatched rows archived. The original administrative API remains authoritative for reference coordinates. No contextual value is invented or used as an undocumented property-level fact.

## Updated analytical results

The underlying original house-price cohort is unchanged (10,000 rows, median 20,405,000 DZD). The expanded comparable sale-total population has 7,150 rows, of which 7,087 have usable price, with median 35,500,000 DZD and mean 84,780,915 DZD. The combined sale-per-m² population has 7,128 usable rates and median 214,977 DZD/m². Nonpositive, missing and placeholder amounts are excluded only from the relevant calculation. Original raw amounts and known monetary units remain separate.

The sale-total surface correlation uses 7,078 paired values, Spearman rho 0.796793. Its asymptotic p-value underflows double precision and the Holm-adjusted null is rejected in the secondary test family. The land-rate correlation (n=37) has rho −0.273375 and adjusted p=0.304762; the null is not rejected. The rental tests remain small. The expanded descriptive log-log sale regression has slope 0.888354 and R² 0.555973. The four original CSV hypotheses and their adjusted regression are reproducible on the unchanged source. Overall eight hypotheses were recalculated. No causal claim or market-wide generalization is supported. The reported prices represent asking/source amounts and are not documented completed transactions.

## ML evaluation

Two separate targets avoid mixing incompatible units and transaction definitions. The original exploratory model on price_dzd remains available, with its previous independent split and scores. The new default sale model uses 5,403 eligible residential listings (5,101 standardized original real_estate rows, 177 Lkeria and 125 Darrna rows). There are 1,503 location/type/surface groups; 4,542 training and 861 independent test rows. Four cross-source candidate records, 63 invalid/missing required numeric values and 30 missing wilayas were excluded from the eligible sale cohort; land/commercial and incompatible price bases are also excluded. Optional missing rooms are not grounds for property deletion. Commune is optional at inference. Features are wilaya, type, surface and commune (no price-derived input). Categorical preprocessing and imputation are fitted within each training cross-validation fold. The group split is deterministic.

| Model | Sale CV MAE (DZD) | Sale test MAE (DZD) | Sale test RMSE (DZD) | Sale test R² | Sale median absolute error (DZD) |
|---|---:|---:|---:|---:|---:|
| Dummy | 41,262,164 | 45,192,990 | 79,198,943 | -0.225639 | 20,000,000 |
| Linear Regression | 24,320,343 | 24,976,751 | 41,338,015 | 0.666095 | 14,666,009 |
| Random Forest | 20,567,215 | 21,437,579 | 37,102,918 | 0.731008 | 10,861,635 |
| Gradient Boosting | 18,925,216 | 19,925,778 | 35,762,265 | 0.750096 | 9,424,290 |

Gradient Boosting is selected by training-only CV MAE. Sale permutation importance on the held-out sample ranks surface, commune, property type and wilaya. The previous original CSV model also selects Gradient Boosting (test MAE 2,097,488 DZD, RMSE 3,529,121 DZD, R² 0.975635). The scores remain unchanged for that target. The new sale model's larger errors reflect a different population with a wider price distribution and more limited attributes. This is a new, compatible sale prediction target, not demonstrated accuracy improvement. The estimations are indicative and are not official valuations.

## Application and reproducibility

The dashboard defaults to integrated sale prices while retaining the original CSV, raw CSV and rental modes. Source filtering follows provenance links, context indicators are available on the sources page, properties and characteristic charts, and the two price-model options retain the old and new workflows. The REST API supports /api/context and scope=sale or scope=original on model and prediction endpoints. Both Joblib artifacts are generated locally and ignored by Git.

To reproduce this dataset, restore the original two CSVs and four new files, all five Lkeria capture directories, and the existing Open Admin Data snapshot. Copy annonces_final.csv into data/raw/open_data and the three context CSVs into data/external/supplied_context. Run processing.run_processing, database.run_database, analysis.run_analysis, analysis.verify_analysis --reproduce, and ml.run_training. The Phase 8 drafts are preserved and remain paused.

The final independent reconciliation confirmed 20,393 distinct MySQL property IDs, 25 linked wilayas and 117 linked communes, and that every one of the 19,885 previously retained IDs still exists. Each of the six root CSV files is byte-identical to its local snapshot. Both transactional imports and the nine table checks passed. The statistical audit verified nine populations, eight hypotheses, 346 correlation cells, regression outputs and five figures with byte-identical reproduction. Full retraining reproduced all four original and all four sale CV/test metrics exactly.

A verified API request for an apartment in Alger, 120 m², commune omitted, returns indicative sale total 24,714,062 DZD and ratio 205,951 DZD/m². The original exploratory scope remains available and has a 47,458-byte local artifact; the confirmed-sale model is 43,947 bytes. Both are ignored by Git.

## Final targeted verification

The [final verification](dataset_expansion_verification.md) independently matched all 20,393 distinct cleaned IDs to MySQL and the unfiltered REST CSV export, confirmed the transaction classifications and model scopes, and reran the full suite (60 passed in 117.67 seconds). The 13,180 unknown rows comprise 10,000 house_prices and 3,180 unmatched real_estate observations. They remain unknown because the source schemas and available documentation do not establish sale/rental status. No additional scraping or training was necessary for this audit.
