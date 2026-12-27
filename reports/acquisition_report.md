# Phase 1 — Acquisition report

Historical Phase 1 acquisition baseline. The current expanded inventory and capture audit are in [dataset expansion report](dataset_expansion.md).

**Project** — Algerian real estate observatory  
**Collection date** — 26 December 2026 (UTC)  
**Problématique** — Quels sont les facteurs qui déterminent les prix de l'immobilier en Algérie, et comment varient-ils selon la localisation géographique, la superficie et les caractéristiques des biens immobiliers sur le marché immobilier algérien ?

## 1. Acquisition results

| Source | Method | Records obtained | Geographic coverage |
|---|---|---:|---|
| `algeria_house_prices.csv` | Supplied CSV inspection | 10,000 | 16 distinct wilaya codes |
| `algeria_realEstate_dataset.csv` | Supplied CSV inspection | 10,305 | 60 location strings, predominantly Alger-area places |
| Lkeria | Small live scraper test | 3 | 1 wilaya, 3 communes |
| Lkeria | Larger live collection | 22 | 4 wilayas, 14 communes |
| Open Admin Data | Live REST JSON request | 2,147 | 58 wilayas, 548 dairas, 1,541 communes |

There are 20,305 supplied rows, 22 unique listing IDs across the two Lkeria snapshots and 2,147 geographic records. The three test listings also occur in the larger snapshot. The original property files may overlap or represent different populations, so their row total should not be interpreted as distinct properties. The administrative records are geographic reference entities.

## 2. Supplied datasets

### Source, preservation and method

The two CSV files were present in the project folder at the start of Phase 1. There was no accompanying source documentation, URL, license, data dictionary, collection date or method. Their authenticity and legal reuse permissions are unverified. In particular, the structured house-price file could contain modeled or synthetic observations. The project cannot establish that either contains observed completed transactions.

The profiler reads the CSVs using Python's `csv` module, infers numeric or text types from present values, counts blanks and common null markers, records duplicate rows and screens selected numeric domains. It writes full column summaries and geographic frequencies to [dataset_profile.json](dataset_profile.json). Numeric fields with whole-valued numbers are classified as integer, including source strings such as `100000.0`; decimal denotes a field with at least one fractional value. Each file is preserved at the project root, with a byte-identical copy in `data/raw/open_data/`. Pre- and post-inspection SHA-256 values matched.

| File | Size | Rows × columns | SHA-256 |
|---|---:|---:|---|
| `algeria_house_prices.csv` | 442,698 bytes | 10,000 × 15 | `971dfc633759b0be1bd5fd758de30ca0965853a52ffdd9150fbc3da84ffd76a5` |
| `algeria_realEstate_dataset.csv` | 583,599 bytes | 10,305 × 7 | `f411633d8b6315d22c8515b2433312e4a3e9df8c0c97416e9413c3d44593ac62` |

### Dataset A — house prices

| Column | Inferred type | Observed domain |
|---|---|---|
| `wilaya_code` | Integer | 16 distinct codes from 6 to 42 |
| `location_tier` | Integer | 1–5 |
| `property_type` | Integer | 0–2 |
| `surface_m2` | Decimal | 42–550 |
| `rooms` | Integer | 1–10 |
| `bathrooms` | Integer | 1–5 |
| `floor` | Integer | 0–10 |
| `building_age_years` | Integer | 0–55 |
| `condition_score` | Integer | 1–5 |
| `has_elevator` | Integer | 0, 1 |
| `has_parking` | Integer | 0, 1 |
| `has_garden_or_terrace` | Integer | 0, 1 |
| `has_legal_deed` | Integer | 0, 1 |
| `distance_to_center_km` | Decimal | 0.5–19.9 |
| `price_dzd` | Integer | 3,800,000–184,090,000 |

Geographic coverage by code, descending record count:

| Code | Records | Code | Records |
|---:|---:|---:|---:|
| 16 | 2,424 | 35 | 488 |
| 31 | 1,410 | 13 | 401 |
| 25 | 904 | 15 | 386 |
| 9 | 614 | 22 | 291 |
| 23 | 596 | 27 | 280 |
| 19 | 595 | 36 | 207 |
| 6 | 515 | 7 | 197 |
| 42 | 500 | 18 | 192 |

The API provider's numeric ID suffix corresponds to all 16 observed codes, including candidate code 16 (Alger), 31 (Oran), and 25 (Constantine). Confirm code meanings against the original dataset documentation or an authoritative reference before joining. There is substantial representation imbalance: codes 16 and 31 together account for 38.34% of the sample.

There are zero missing cells, malformed rows, full duplicate rows, nonpositive prices, nonpositive surfaces, negative values for the checked attributes, binary flags outside 0–1 or wilaya codes outside 1–58. The observed category and score domains still require definitions and independent validation. The file lacks a listing ID, commune, precise location, transaction category, publication and collection dates, source URL and rent/price-period indicator. It also lacks detailed amenity and neighborhood definitions. Currency is implied by the `price_dzd` column name.

### Dataset B — real estate records

| Column | Inferred type | Observed domain |
|---|---|---|
| Unnamed index | Integer | 0–10,313; 10,305 distinct values |
| `asset_type` | Text | 11 property types |
| `location` | Text | 60 unique strings |
| `area` | Decimal | 0–600,000 |
| `proximity_to_public_facilities` | Text | LOW, MEDIUM, HIGH |
| `price_type` | Text | FIXED, NEGOTIABLE, OFFERED |
| `price` | Integer | 100,000–approximately 1.1111111111111 × 10¹⁸ |

The top location labels are `bordj el kiffan` (416), `cheraga` (323), `alger centre` (296), `birkhadem` (282) and `draria` (277). Labels also include neighborhood names and spelling variants. A preliminary normalized name comparison against the API commune English/romanized names (case-, accent- and punctuation-insensitive) yielded 43 uniquely matched labels, 5 ambiguous labels and 12 unmatched labels. All 48 labels that matched at least once have an Alger candidate, but several also have matches elsewhere. No location assignment is committed until names and official identifiers are verified.

The main asset types are apartment (2,996), villa (2,656), terrain (2,127), local (1,137) and duplex (480); smaller categories are carcasse, studio, immeuble, hangar, bungalow and usine. `price_type` appears to describe negotiation status and cannot be used as a sale/rental category.

Quality findings:

- No blank/null-marker cells, malformed rows or exact full-row duplicates.
- Excluding the unique unnamed index, there are 431 repeated rows beyond the first occurrence, in 359 duplicate groups. Treat these as duplicate candidates until identities can be established.
- There are 12 zero areas (5 apartments, 4 terrain, 2 local, 1 hangar), 172 areas above 10,000 and 11 above 100,000. Large land parcels may legitimately exceed these screening thresholds.
- Every price is positive. However, 214 prices exceed 1 billion, 106 exceed 10 billion, and 36 exceed 1 trillion in the source's unspecified unit. The extreme maximum requires investigation for unit errors or placeholders.
- Currency, area unit and transaction type are undocumented, and public-facility proximity categories have no definition.
- Listing ID, wilaya code, validated commune identifiers, rooms, bathrooms, condition, floor, building age, amenities, legal deed, distance to center, transaction type, date fields and source URL are missing.

## 3. Web scraping — Lkeria

### Source selection and compliance checks

Ouedkniss was investigated first. Its robots file allows general access, but the published terms require prior written permission for extraction/reuse of protected site content. No such permission was established, so the collector selected Lkeria. [Ouedkniss terms](https://www.ouedkniss.com.dz/terms?lang=fr) · [Ouedkniss robots policy](https://www.ouedkniss.com/robots.txt)

Lkeria is an Algerian property-advertisement portal. Its legal notice describes user-supplied listings and the associated limits on accuracy and responsibility. The reviewed notice did not contain an explicit ban on the limited public-page extraction used in this project. Its live robots policy on 26 December 2026 returned HTTP 200, blocked named automated agents including Scrapy, and allowed general user agents. The collector identifies itself transparently as an academic project, uses its own requests-based implementation, checks the policy at runtime, and honors any applicable rate directives. There was no numerical site limit published in the observed policy, so the scraper used a conservative three-second delay between requests. [Lkeria legal notice](https://www.lkeria.com/Mentions-Legales.html) · [Lkeria robots policy](https://www.lkeria.com/robots.txt)

### Method and testing

The live index returned HTTP 200 and 20 listing cards. Before coding, the public HTML was inspected to identify `.lk-card`, `.lk-card-tag`, `.lk-card-price`, `.lk-card-title`, `.lk-card-facts`, `.lk-card-loc`, `.lk-card-link` and `.pagination` elements. Detail pages exposed `.property-feature-content` and `.lk-ref-date`. The scraper uses those observed fields, follows the visible numbered pagination links, visits each listing detail for available structured characteristics, and excludes advertiser names, contact information and free-text descriptions from its output. Dates marked as updated are stored as `last_updated_date`. [Lkeria listing index](https://www.lkeria.com/annonces/immobilier/)

| Run | UTC output directory | Listing pages | Records | Status |
|---|---|---:|---:|---|
| Initial test | `data/raw/lkeria_20261226T133640192727Z` | 1 | 3 | Complete |
| Larger test | `data/raw/lkeria_20261226T133723906454Z` | 2 | 22 | Complete |

The second run successfully followed the index to `bien-P2`, confirming live pagination. Both jobs exited successfully. Within-run duplicate IDs skipped: zero. The first three IDs occur in both runs, giving 22 unique IDs across the 25 saved observations. Each output includes a CSV, run manifest, and the observed robots policy. No access restrictions or CAPTCHA were encountered during the tests.

### Larger-run attributes and quality

| Attribute | Missing (of 22) |
|---|---:|
| Listing ID, price, currency, displayed price text | 0 each |
| Surface, wilaya, commune, property type, transaction type | 0 each |
| Price unit | 3 |
| Rooms | 12 |
| Condition | 22 |
| Floor | 22 |
| Original publication date | 22 |
| Last-updated date, collection date, source URL | 0 each |

The larger sample has 15 sales and 7 rentals, with 18 listings in Alger, 2 in Blida, 1 in Béjaïa (source spelling `Bejaia`) and 1 in Tipaza. The 14 distinct commune labels and seven property types are concentrated in the capital region. Land represents 12 of 22 listings. The initial three-listing test contained three rental listings in Alger; condition, floor and publication date were absent from all three.

All 22 prices were expressed in DZD. Twelve were advertised per square metre and seven per month; three sale prices had no explicit unit suffix. The sample has no nonpositive price or area, but six prices are explicitly 1 DA/m² and should be treated as possible placeholders. One rental displays 2 billion DA/month, a suspicious amount that may reflect a unit error or advertising convention. One terrain listing reports two rooms. Original advertised values are retained for validation. None of these listings establish realized transaction prices.

The sample is intentionally small, current and unstratified. Geographic and property-type selection bias, unknown listing accuracy, repeated properties under different IDs, irregular price units, and absent publication dates, floors and conditions limit analysis. Attributes absent from structured listing fields remain blank. Future collection should reconfirm current terms, robots policy and field layout and expand sampling deliberately by geography and transaction type.

## 4. API collection — Open Admin Data

### Source, endpoint and methodology

The API's documented bulk endpoint `https://api.openadmindata.org/api/v1/countries/dz.json` returned HTTP 200 and valid JSON on 26 December 2026. The response reports dataset version `1.0.0` and the upstream sources OCHA COD-AB (HDX) and `algeria-cities`. Its exact response bytes were saved locally, then validated against the country and declared level counts. The bulk endpoint returns all three levels in one request and has no pagination requirement. [API documentation](https://openadmindata.org/api/dz/) · [Actual endpoint](https://api.openadmindata.org/api/v1/countries/dz.json) · [Upstream repository identified in the response](https://github.com/othmanus/algeria-cities)

The API documentation footer states CC BY 4.0 for data and the response metadata labels its source license CC BY-IGO. Retain attribution to the provider and cited upstream sources, and verify those terms before publishing any derivative dataset. This API's administrative vintage contains 58 wilayas; date and coverage of newer territorial reforms need verification prior to joins.

### Export and quality

Output directory: `data/external/open_admin_data_20261226T133653918178Z`.

| Export | Records | Repeated IDs after first | Missing coordinates | Out-of-range coordinate pairs | Unresolved wilaya references |
|---|---:|---:|---:|---:|---:|
| `wilaya.csv` | 58 | 0 | 0 | 0 | 0 |
| `daira.csv` | 548 | 0 | 0 | 0 | 0 |
| `commune.csv` | 1,541 | 0 | 0 | 0 | 0 |

The exact JSON response is `algeria_response.json`. The exports include provider ID, Arabic and romanized name, slug, WGS84 latitude and longitude, parent entity ID and names, postal code when present, derived wilaya ID, candidate numeric code extracted from the provider ID, collection date and source URL. Top-level parent attributes are null by design. Postal codes are absent for the 58 wilayas, 548 dairas and 34 of 1,541 communes. All other exported fields are populated. No duplicate IDs or unresolved hierarchical wilaya relationships were found. Coordinates pass basic world-range checks, but are administrative reference coordinates rather than verified property positions.

The API is suitable for a geographic reference table and eventual map aggregation. It does not include population or population density. A commune- or wilaya-level population dataset with documented census year, area, administrative boundaries and matching identifiers would be needed to derive reliable density indicators. National-level socioeconomic data alone would not explain within-country geographic price variation.

## 5. Reproducibility and repository footprint

The relevant scripts are in `acquisition/`, dependencies in `requirements.txt`, and execution instructions in [README.md](../README.md). Timestamped run manifests retain counts, missing-field statistics and success/failure status. The source CSVs, raw and external snapshots, logs, virtual environments and credentials are excluded from Git. The machine-readable source profile is eligible for Git tracking. The prompt used for this phase is recorded in [prompts/phase_01.md](../prompts/phase_01.md).

The original project directory inherited an unrelated parent Git repository at the Windows user profile, with an object store larger than 1 GB. A separate, empty Git repository was initialized locally with approval. The parent repository was left intact. At initial Phase 1 verification, the local Git object store was empty. In the subsequent Git setup, the teacher's repository was cloned and its history and asset imported, with the teacher remote configured as `upstream`. The teacher's original instructions are preserved in `TEACHER_README.md`.

## 6. Recommendations for Phase 2

1. Establish the provenance, collection period, reuse rights and field dictionary of the supplied CSVs before combining them with live listings. Clearly distinguish observed, advertised and potentially synthetic records.
2. Build a consistent schema and validate the 58-wilaya geographic reference vintage against the dataset dates. Resolve location spellings, subcommune neighborhoods and ambiguous commune names. Verify numeric codes before joining.
3. Standardize property types, DZD versus possible centime conventions, price per square metre versus total price, and rental periods. Keep sales and rentals separate for meaningful comparisons.
4. Audit duplicate groups, suspicious prices, zero areas, implausible property attributes and missing values. Record all cleaning decisions and retain raw snapshots.
5. Expand coverage using a permitted, geographically stratified source. Obtain authoritative population and area indicators with dates and stable geographic identifiers if required for the hypotheses.
6. Define an analytical population and establish appropriate price measures once provenance, units and geographic matches are resolved.

Phase 1 provides the acquisition scripts, verified small and larger collection snapshots, geographic reference data, profiling outputs, and reproducibility documentation. Phase 2 can begin with data validation and harmonization.
