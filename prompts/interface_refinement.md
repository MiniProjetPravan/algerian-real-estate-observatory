# Recorded AI prompt

LLM: GPT-6 (Codex).

# Dashboard Redesign, Algerian Price Formatting and Data Correction

The dataset expansion has been successfully completed, verified and pushed. The application is functional, but several improvements are required before final submission.

Keep Phase 8 paused. Implement the following changes without rebuilding the application from scratch.

## 1. Algerian price formatting

The current price presentation is difficult to read for Algerian users.

Implement a centralised price formatting function using Algerian colloquial monetary conventions:

- 10,000 DA = 1 million.
- 100,000 DA = 10 millions.
- 1,000,000 DA = 100 millions.
- 10,000,000 DA = 1 milliard.
- 25,000,000 DA = 2,5 milliards.

These expressions refer to centimes.

Apply this formatting consistently to:
- Dashboard KPI cards.
- Chart axes and tooltips.
- Property listings.
- Geographic maps.
- Price filters.
- Statistical results involving monetary values.
- ML price predictions.
- Model error metrics where appropriate.

Display the equivalent DZD amount as secondary information or in a tooltip.

Clearly indicate that millions and milliards refer to centimes to avoid ambiguity.

Keep all internal database values, API calculations, statistical calculations and ML targets in DZD. This is primarily a presentation-layer change.

Verify that all price inputs and filters correctly convert between displayed and internal units.

## 2. Simplify and modernise the dashboard

The current dashboard is too cluttered and difficult to understand.

Inspect every existing section, chart, KPI, table and filter. Identify redundant, overly technical or low-value information.

Redesign the interface with the following principles:

- Clean, modern and professional appearance.
- French interface.
- Clear visual hierarchy.
- Consistent typography and spacing.
- Restrained colour palette.
- Responsive layout.
- Simple navigation.
- Readable charts.
- Minimal unnecessary text.
- Clear explanations of important findings.
- No redundant charts or repeated statistics.
- No excessive cards, badges or decorative elements.

Prioritise usability and analytical value over the number of visualisations.

## 3. Simplify the navigation

Use the following five main sections as the proposed structure.

### Vue d'ensemble

Keep only the most relevant indicators:
- Nombre de biens.
- Prix médian.
- Prix médian au m².
- Nombre de wilayas couvertes.

Include a geographic overview and property-type distribution if useful.

### Analyse du marché

Present the essential analytical visualisations:
- Geographic price differences.
- Relationship between surface area and price.
- Price differences by property type.

Use meaningful filters and concise interpretations.

### Hypothèses

Display exactly three hypotheses, their results and simple interpretations.

### Exploration des biens

Provide a clean, searchable and filterable property table.

### Estimation du prix

Provide a simple property estimation form, a clearly formatted estimated price and a concise explanation of model reliability.

Keep sources, methodology, technical metrics and detailed limitations in a secondary information section rather than cluttering the main dashboard.

Adapt this structure to the existing architecture if necessary, but maintain simplicity.

## 4. Keep exactly three hypotheses

The current application contains eight hypotheses, which is unnecessarily complex for this project.

Retain the following three hypotheses because they directly address our problématique:

H1 — La localisation géographique influence significativement les prix immobiliers.

H2 — La superficie d'un bien immobilier est significativement associée à son prix.

H3 — Les prix immobiliers diffèrent significativement selon le type de bien.

For each hypothesis, display:
- The research question.
- H0 and H1.
- Statistical method used.
- Relevant p-value.
- Effect size where appropriate.
- Statistical decision.
- A short interpretation in accessible French.
- One relevant visualisation.

Verify that the statistical methods and populations are appropriate.

Do not mix known rental prices with sale prices. Do not interpret unknown transaction types as confirmed sales.

Use association-based interpretations rather than claiming causality from observational data.

Remove the other five hypotheses from the active dashboard, API results and final project documentation. Preserve their historical analysis files if needed for reproducibility.

## 5. Correct missing property types — Terrain

The application currently displays mainly:
- Appartement.
- Villa.
- Duplex.

However, the provided Kaggle dataset also contains Terrain records.

Investigate why Terrain is missing.

Trace the records through:
- Original CSV files.
- Raw data snapshots.
- Property-type normalisation.
- Cleaning and validation rules.
- Integrated dataset.
- MySQL database.
- REST API.
- Frontend filters and visualisations.

Determine whether Terrain records are being incorrectly excluded, misclassified or hidden by frontend filters.

Correct the root cause.

Ensure that all valid property categories present in the original datasets are properly represented.

Do not restrict the application to hardcoded property categories.

Update:
- Property-type normalisation.
- Database categories.
- API responses.
- Dashboard filters.
- Property explorer.
- Property-type distribution charts.
- Relevant statistical analyses.

Report actual record counts for each property type before and after the correction.

### Terrain and machine learning

Do not automatically apply the residential building prediction model to land.

Terrain has different characteristics and pricing determinants.

If sufficient reliable land data exists, evaluate whether a dedicated terrain estimation model is justified.

Otherwise, include Terrain in the dashboard and relevant statistical analyses, but clearly indicate that price estimation is unavailable for this property type.

Do not fabricate predictions or unnecessarily exclude Terrain from the main database.

## 6. Verify the teacher's mandatory technologies

Audit the actual implementation against the teacher's technical requirements.

The project must use:

- HTML — Interface structure.
- CSS — Interface styling and responsive design.
- JavaScript — Client-side logic and interactivity.
- Python — Data processing, statistical analysis and backend logic.
- Flask — Backend web framework.
- MySQL — Database management and persistent storage.
- REST Web Services — Communication between frontend and backend.
- AJAX — Asynchronous client-server communication.
- SPA — Single Page Application architecture.

Verify that each technology is genuinely implemented and functional, not merely mentioned in the documentation.

Verify that JavaScript uses asynchronous requests to Flask REST endpoints and dynamically updates the interface without full page reloads.

Do not replace the mandatory technologies with alternative frameworks.

Additional libraries such as Chart.js, Leaflet, Pandas, SciPy and scikit-learn may remain where appropriate.

Produce a compliance table identifying each required technology, its purpose, relevant implementation files and verification evidence.

## 7. Preserve data integrity

The verified baseline contains:
- 20,393 cleaned property records.
- 7,206 confirmed sales.
- 7 confirmed rentals.
- 13,180 unknown transactions.

Preserve all valid existing records.

If correcting Terrain integration changes these counts, explain and reconcile every difference.

Do not silently delete records or assign unsupported transaction types.

Recalculate affected statistics and retrain affected ML models only where necessary.

## 8. Testing

Test the redesigned application in a real browser.

Verify:
- All navigation sections.
- Responsive layouts.
- Algerian price formatting and conversions.
- Dynamic filters.
- Chart readability.
- Terrain visibility.
- Exactly three active hypotheses.
- AJAX requests.
- REST API functionality.
- Price estimation.
- Database consistency.
- Absence of JavaScript console errors.

Update outdated tests to reflect the new requirements without weakening meaningful validation.

Run the complete test suite.

## 9. Documentation and completion

Update all affected documentation.

Create `reports/interface_refinement_report.md` containing:
- Interface changes.
- Removed or consolidated elements.
- Price formatting implementation.
- Root cause of missing Terrain records.
- Property counts before and after correction.
- Three retained hypotheses and their results.
- Mandatory technology compliance table.
- Test results.
- Remaining limitations.

Save this prompt in `prompts/interface_refinement.md` with the actual LLM name and version.

Keep the repository below 20 MB.

Commit and push using exactly:

git commit -m "interface refinement"

Do not resume Phase 8 until I explicitly instruct you to do so.

Follow-up: execute all requested changes autonomously, optimise token consumption, test, commit and push; keep Phase 8 paused.

Optimise token consumption. Inspect only relevant files, avoid redundant repository-wide analysis, preserve existing verified functionality, reuse existing scripts and tests, and keep terminal output and progress summaries concise. Do not repeat previously completed verification unless affected by new changes.

Do not just acknowledge my instructions or describe what you intend to do.

Start implementing the entire dashboard refinement task from my previous prompt immediately.

Execute all requested changes:

1. Implement Algerian price formatting in millions and milliards of centimes.
2. Simplify and modernise the dashboard.
3. Remove unnecessary and redundant interface elements.
4. Retain exactly three hypotheses.
5. Investigate and correct the missing Terrain records from the Kaggle dataset.
6. Verify compliance with all mandatory technologies required by the teacher.
7. Update affected statistics, documentation and tests.
8. Test the application, commit and push the changes.

Use your terminal and file-editing tools to perform the actual implementation.

Work autonomously through all steps without waiting for confirmation unless you encounter a genuine blocker.

Do not stop after planning, inspecting files or acknowledging instructions.

Optimise token consumption, but do not sacrifice correctness or omit requested features.

Keep Phase 8 paused.

Start executing now.
