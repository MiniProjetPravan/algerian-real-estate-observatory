# Prompt record

- LLM name and version: GPT-6 (Codex)
- Date: 26 December 2026

---

# Phase 6 — Interactive SPA Dashboard

Continue developing the Algerian real estate data observatory.

Previous phases have been completed:
- Phase 1: Data acquisition.
- Phase 2: Data cleaning, transformation and integration.
- Phase 3: MySQL database design and storage.
- Phase 4: Statistical analysis and hypothesis testing.
- Phase 5: Flask backend and REST API.

Inspect the existing repository, API documentation, available endpoints, statistical results and database structure before starting.

Implement only Phase 6.

## 1. Frontend architecture

Develop a responsive Single Page Application (SPA) using:
- HTML5.
- CSS3.
- Vanilla JavaScript.
- AJAX using the Fetch API.
- Chart.js for interactive charts.
- Leaflet.js for geographic visualisations.

All navigation, filtering and data updates must occur dynamically without full page reloads.

Use French for the entire user interface.

Do not introduce React, Angular or Vue.js. Use the technologies studied during the module.

## 2. Dashboard design

Create a modern, professional data analytics dashboard with:
- Sidebar navigation.
- Header containing the observatory name.
- Global interactive filters.
- KPI cards.
- Interactive charts.
- Geographic map.
- Property data explorer.
- Hypothesis testing results.
- Data sources and methodology section.

Prioritise readability, consistent spacing, responsive layouts and clear information hierarchy.

Avoid unnecessary animations, excessive decorative elements and generic landing-page designs.

## 3. Dashboard sections

### A. Vue d'ensemble

Display:
- Total number of properties.
- Median and average property prices.
- Median price per square metre.
- Average surface area.
- Number of wilayas covered.
- Property type distribution.
- Geographic price comparison.
- Price distribution.

### B. Analyse géographique

Display:
- Interactive map of Algeria.
- Property prices per square metre by wilaya.
- Geographic distribution of listings.
- Comparison between wilayas and communes.
- Population density analysis, if available.

Use actual geographic boundaries and existing geographic data.

### C. Analyse des superficies

Display:
- Scatter plot of surface area versus property price.
- Regression line.
- Correlation coefficient.
- Price comparisons by surface area ranges.
- Relevant statistical interpretations.

### D. Caractéristiques des biens

Display:
- Price comparison by property type.
- Price comparison by number of rooms.
- Price comparison by property condition.
- Other relevant characteristics supported by the dataset.

### E. Hypothèses et résultats

Present every hypothesis tested during Phase 4.

For each hypothesis, display:
- Research question.
- Null and alternative hypotheses.
- Motivation.
- Statistical method.
- Test statistic.
- P-value.
- Statistical decision.
- Relevant visualisation.
- Interpretation in simple French.
- Limitations.

Clearly distinguish statistical significance from practical importance.

### F. Explorateur de données

Create an interactive property table supporting:
- Search.
- Filtering.
- Sorting.
- Pagination.
- Property details.
- CSV export of filtered results.

### G. Sources et méthodologie

Present:
- Existing dataset source.
- Web scraping sources.
- External APIs.
- Data acquisition pipeline.
- Data cleaning methodology.
- Dataset coverage.
- Data quality limitations.
- Statistical methodology.

Clearly explain that advertised prices are not necessarily actual transaction prices.

## 4. Interactive filters

Implement global filters for:
- Wilaya.
- Commune.
- Property type.
- Transaction type.
- Minimum and maximum price.
- Minimum and maximum surface area.
- Number of rooms.
- Property condition.
- Publication date, if available.

Requirements:
- Update relevant charts, tables and KPIs asynchronously.
- Implement dependent wilaya and commune filters.
- Provide a reset filters button.
- Display active filters.
- Handle empty results correctly.
- Keep sales and rentals analytically separate.

Do not present precomputed hypothesis results as dynamically recalculated unless the backend actually supports this functionality.

## 5. REST API integration

Consume the existing Phase 5 endpoints using JavaScript Fetch API.

- Do not hardcode property data or statistical results.
- Reuse existing API endpoints.
- Implement loading indicators.
- Handle failed requests gracefully.
- Prevent unnecessary duplicate requests.
- Handle missing and null values.
- Destroy or update existing Chart.js instances correctly.
- Ensure consistent formatting of prices in DZD and surfaces in m².

If an essential endpoint is missing, implement only the necessary backend extension and document the modification.

## 6. Data visualisation quality

Select appropriate visualisations for each analytical question:
- Bar charts for geographic and categorical comparisons.
- Scatter plots for relationships between variables.
- Histograms for distributions.
- Box plots for statistical group comparisons.
- Heatmaps for correlations.
- Choropleth maps for geographic price differences.

Every chart must include meaningful titles, labels, units, legends and tooltips where applicable.

Avoid misleading scales and unsupported conclusions.

The dashboard must tell a coherent story that answers the project's problématique rather than simply displaying numbers.

## 7. Testing

Test the application in a browser using actual backend data.

Verify:
- SPA navigation.
- AJAX requests.
- All filters.
- Dynamic KPI updates.
- Chart rendering and updates.
- Map interactions.
- Property table pagination and sorting.
- CSV export.
- Responsive layouts.
- Loading, error and empty states.
- Consistency with Phase 4 statistical results.
- Absence of JavaScript console errors.

## 8. Deliverables

Adapt the existing project structure to include:

- `templates/index.html`
- `static/css/style.css`
- `static/js/app.js`
- `static/js/api.js`
- `static/js/charts.js`
- `static/js/filters.js`
- `static/js/map.js`
- `static/js/table.js`
- `static/js/navigation.js`
- `reports/frontend_report.md`
- `prompts/phase_06.md`

Reuse existing modules and assets where appropriate.

Update the README with application launch instructions and dashboard features.

Save this complete prompt in `prompts/phase_06.md`, mentioning the actual LLM name and version used.

## 9. Constraints

- Use HTML, CSS, JavaScript, AJAX, Flask and REST APIs.
- Use actual data from MySQL and Phase 4.
- Preserve all previous work.
- Keep the Git repository below 20 MB.
- Write modular, readable and commented code.
- Do not fabricate data or statistical results.
- Do not introduce unnecessary authentication or user management.
- Do not implement machine learning yet.

## 10. Completion

Provide a concise summary containing:
- Implemented dashboard sections.
- Interactive features.
- API endpoints consumed.
- Files created or modified.
- Actual browser testing results.
- Instructions for launching the application.
- Remaining limitations.
- Readiness for Phase 7.

Commit all Phase 6 changes using exactly this commit message:

git commit -m "phase 6"

Push the changes to the team's configured GitHub repository.

Stop after completing Phase 6.