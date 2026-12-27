# Prompt record

- LLM name and version: GPT-6 (Codex)
- Date: 27 December 2026

---

# Pause Phase 8 — Expand and Improve the Dataset

Stop working on Phase 8 for now. Preserve all completed work and do not delete or overwrite existing functionality.



Before finalising the project, we need to significantly improve the quantity, diversity and quality of our real estate data.

## 1. Integrate the new CSV datasets

I have added new CSV files to the project directory.

- Locate and inspect all newly added CSV files.
- Analyse their columns, record counts, geographic coverage and data quality.
- Integrate all relevant records into the existing data pipeline.
- Harmonise schemas, prices, currencies, surface areas and geographic identifiers.
- Detect duplicates within and across datasets.
- Do not exclude records simply because optional attributes are missing.
- Preserve all original datasets and source attribution.
- Document any excluded records and justify their exclusion.

## 2. Expand Ouedkniss web scraping

Investigate the current Ouedkniss real estate section and improve the existing scraper.



The objective is to collect as many unique, relevant and valid property listings as reasonably possible.

- Inspect the current website structure and permitted data access methods.
- Investigate why the previous scraper collected so few listings.
- Implement reliable pagination and geographic coverage across available wilayas.
- Collect different property types and characteristics.
- Prioritise residential properties for sale.
- Extract prices, surface areas, locations, property types, number of rooms and other available characteristics.
- Implement checkpointing so interrupted collection can resume.
- Implement duplicate detection, logging, retry handling and configurable collection limits.
- Respect the website's terms of service, robots.txt and rate limits.
- Do not bypass CAPTCHA, authentication or access restrictions.

Do not stop after collecting a small demonstration sample if further permitted collection is available. Aim for thousands of usable listings where feasible, without compromising data quality or violating access restrictions.

## 3. Rebuild the data pipeline

After integrating the new CSV files and scraped listings:

- Rerun data cleaning, transformation and integration.
- Preserve all previously collected valid data.
- Enrich new records using the existing API data.
- Regenerate the unified processed dataset.
- Update the MySQL database.
- Verify record counts and geographic coverage by source.

## 4. Update the entire application

Ensure the expanded dataset is used throughout the application:

- Dashboard KPIs.
- Interactive charts and maps.
- Property explorer.
- Filters and geographic comparisons.
- Descriptive statistics.
- Hypothesis testing.
- Correlation and regression analysis.
- Statistical interpretations.

Replace all outdated results with newly calculated results.

## 5. Retrain the machine learning models

- Retrain all existing ML models using the expanded eligible dataset.
- Reevaluate feature selection and preprocessing.
- Prevent data leakage and duplicate listings across training and testing sets.
- Recalculate MAE, RMSE, R² and other existing evaluation metrics.
- Compare previous and new model performance.
- Select and save the best-performing model.
- Update the price estimation API and frontend.

Do not assume that additional data automatically improves prediction accuracy. Verify improvement through proper evaluation.

## 6. Verification and reporting

Provide a before-and-after comparison containing:

- Records per original dataset.
- Records per newly added CSV file.
- Newly scraped Ouedkniss listings.
- Duplicate and invalid records removed.
- Total cleaned records.
- Total MySQL records.
- ML-eligible records.
- Geographic coverage.
- Previous and updated ML performance.
- Remaining data quality limitations.

Execute the complete pipeline and verify that the dashboard, statistical analysis and ML estimation actually use the expanded dataset.

## 7. Constraints

- Do not rebuild the project from scratch.
- Preserve the existing dashboard design and architecture.
- Do not fabricate data, collection results or model metrics.
- Keep the Git repository below 20 MB.
- Preserve raw datasets locally.
- Update all affected documentation.
- Save this prompt in `prompts/dataset_expansion.md`, mentioning the actual LLM name and version used.

Commit and push the changes using exactly this commit message:



git commit -m "new dataset "



Stop after completing and verifying the dataset expansion. Do not resume Phase 8 until I explicitly instruct you to do so.

---

## Clarification

Yes, the file contains sale prices in DZD and surfaces in m²
