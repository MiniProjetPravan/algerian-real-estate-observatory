# Prompt record

- LLM name and version: GPT-6 (Codex)
- Date: 26 December 2026

---

# Phase 2 — Data Cleaning, Transformation and Integration

Continue developing the Algerian real estate data observatory.



Phase 1 (Data Acquisition) has been completed successfully, including the existing dataset, web scraping and API consumption.



Inspect the existing repository, acquisition scripts, collected datasets and documentation before starting. Reuse the existing architecture.



Implement only Phase 2.

## 1. Data cleaning

- Inspect all collected datasets.
- Detect and remove duplicate property listings, including duplicates across sources.
- Handle missing values appropriately without inventing information.
- Detect invalid prices, surface areas and inconsistent records.
- Identify outliers using appropriate statistical methods. Do not automatically remove legitimate expensive properties.
- Preserve all original raw datasets.

## 2. Data standardisation

- Convert property prices to Algerian dinars (DZD), accounting for centimes where the original unit can be verified.
- Standardise surface areas in square metres.
- Standardise wilaya and commune names.
- Harmonise property types, conditions and transaction types.
- Standardise dates and numeric data types.
- Separate sale and rental listings.

## 3. Data integration

- Harmonise the schemas of the existing dataset and scraped listings.
- Combine property records into a unified dataset.
- Enrich property records with relevant information collected through APIs.
- Match geographic information using reliable administrative identifiers or standardised location names.
- Preserve source information for traceability.
- Report unmatched records and geographic inconsistencies.

## 4. Feature engineering

Create relevant derived variables when sufficient information is available:

- Price per square metre.
- Standardised geographic identifiers.
- Property age, if construction dates are available.
- Population density, if supported by the collected data.
- Other justified variables relevant to the research question.

Do not introduce fabricated values.

## 5. Data validation

Generate a before-and-after comparison containing:

- Number of records.
- Number of duplicates.
- Missing values per column.
- Invalid records removed.
- Geographic coverage.
- Property type distribution.
- Successful and unsuccessful data joins.
- Remaining data quality issues.

Implement validation checks to ensure the final dataset is consistent and suitable for subsequent analysis.

## 6. Deliverables

Adapt the existing project structure to include:

- `processing/cleaning.py`
- `processing/transformation.py`
- `processing/integration.py`
- `processing/validation.py`
- `processing/run_processing.py`
- `data/processed/properties_cleaned.csv`
- `reports/processing_report.md`
- `prompts/phase_02.md`

The processing pipeline must be reproducible through a single command.



Update `README.md`, `requirements.txt` and `.gitignore` where necessary.



Save this complete prompt in `prompts/phase_02.md` and mention the actual LLM name and version used.

## 7. Constraints

- Use Python, Pandas and NumPy where appropriate.
- Preserve raw datasets.
- Keep the Git repository below 20 MB.
- Write modular, readable and commented code.
- Test the complete pipeline using the actual collected data.
- Do not fabricate execution results.
- Do not implement MySQL, Flask, hypothesis testing, the dashboard or machine learning yet.
- Commit and push the completed phase using the team's configured repository.

At the end, provide a concise summary of the implemented functionality, files created or modified, actual processing results, remaining limitations and readiness for Phase 3.



Stop after completing Phase 2.

when you push phase 2 just commit "phase 2"
