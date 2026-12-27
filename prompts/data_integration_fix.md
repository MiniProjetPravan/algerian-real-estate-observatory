# Prompt record

- LLM name and version: GPT-6 (Codex)
- Date: 26 December 2026

---

# Critical Fix — Original Dataset Integration

All seven development phases are functional. However, there is a critical issue: the application is only using the scraped property listings, which contain approximately 10 records or fewer, instead of using the original real estate datasets I provided.



The original datasets must become the primary data source for the entire application.

## 1. Investigate the issue

- Locate all original datasets I provided in the project directory.
- Inspect their structure, columns and actual record counts.
- Trace the entire data pipeline from acquisition to the dashboard and ML model.
- Identify exactly why the original datasets were excluded.
- Check whether the issue originates from acquisition, cleaning, integration, MySQL loading, backend queries or filtering.

## 2. Correct the data pipeline

- Use the original datasets as the primary source of real estate records.
- Integrate scraped property listings as supplementary data.
- Use external API data for geographic and demographic enrichment.
- Harmonise schemas, column names, units and data types across sources.
- Handle missing values and duplicates appropriately.
- Do not discard original records simply because they lack optional attributes available in scraped listings.
- Preserve source attribution and all original raw datasets.
- Document and justify every significant record exclusion.

Regenerate the cleaned and integrated datasets.

## 3. Update MySQL

- Load the complete corrected dataset into MySQL.
- Ensure the database contains records from the original datasets and scraped sources.
- Prevent duplicate records.
- Verify record counts by source.
- Ensure the backend is connected to the correct database and tables.

## 4. Recalculate statistical analysis

Rerun the entire Phase 4 analysis using the corrected dataset.



Update:

- Descriptive statistics.
- Correlations.
- Hypothesis testing.
- Regression analysis.
- P-values and confidence intervals.
- Visualisations.
- Statistical interpretations and conclusions.

Remove or replace outdated analytical results calculated using only the scraped records.

## 5. Correct the dashboard

Ensure every dashboard section uses the complete corrected dataset through the REST API.



Verify:

- KPI cards.
- Geographic maps.
- Property explorer.
- Charts.
- Filters.
- Statistical results.
- Hypothesis testing results.
- Data source information.

Ensure no unintended default filter restricts the application to scraped records.

## 6. Retrain the ML model

Retrain and evaluate all ML models using the eligible records from the complete corrected dataset.

- Use the original datasets as the primary training data.
- Include compatible scraped records as supplementary training data.
- Do not require optional features that would unnecessarily exclude most original records.
- Reconsider feature selection based on the actual available data.
- Prevent data leakage.
- Recalculate all evaluation metrics.
- Select and save the best-performing model.
- Update the prediction API and estimation interface.
- Remove or replace outdated model artifacts and evaluation results.

## 7. End-to-end verification

Provide a data reconciliation table showing:

| Data source         | Raw records | Cleaned records | MySQL records | ML-eligible records |
| ------------------- | ----------- | --------------- | ------------- | ------------------- |
| Original dataset(s) |             |                 |               |                     |
| Scraped data        |             |                 |               |                     |
| Total               |             |                 |               |                     |

Use actual counts, not estimates.



Verify that:

- Original datasets are successfully integrated.
- MySQL contains the complete cleaned dataset.
- Dashboard KPIs match the database.
- Statistical analysis uses the appropriate records from the corrected dataset.
- The ML model is trained on the corrected eligible dataset.
- All existing application features remain functional.

## 8. Constraints

- Do not rebuild the project from scratch.
- Preserve the existing architecture, dashboard design and working functionality.
- Fix the root cause rather than applying superficial workarounds.
- Do not fabricate records, statistics or model metrics.
- Do not silently exclude the original datasets.
- If any original dataset cannot be located or accessed, ask me for its location.
- Keep the Git repository below 20 MB.
- Update all affected documentation.
- Save this prompt in `prompts/data_integration_fix.md`, mentioning the actual LLM name and version used.

## 9. Completion

Execute the complete corrected pipeline and test the application end to end.



Report:

- Root cause of the issue.
- Original and corrected record counts.
- Records retained and excluded per source.
- Updated statistical results.
- Updated ML performance metrics.
- Files modified.
- Remaining limitations.

Commit and push the corrections using exactly this commit message:



git commit -m "fix data integration"



Do not start Phase 8 until this issue is fully resolved and verified.

---

## Subsequent user clarification

No documentation available; use the original price_dzd as an explicitly unverified price target

## Follow-up prompt

can you assume what those codes might 0,1,2 and change the interface accordingly

## Follow-up prompt

add them to type de bien drop list
