# Prompt record

- LLM name and version: GPT-6 (Codex)
- Date: 26 December 2026

---

# Phase 8 — Final Verification, Testing and Deliverables

Continue developing the Algerian real estate data observatory.

Previous phases have been completed:
- Phase 1: Data acquisition.
- Phase 2: Data cleaning, transformation and integration.
- Phase 3: MySQL database design and storage.
- Phase 4: Statistical analysis and hypothesis testing.
- Phase 5: Flask backend and REST API.
- Phase 6: Interactive SPA dashboard.
- Phase 7: Machine learning and property price prediction.
- Data integration correction: Original datasets integrated as the primary data source.

Implement Phase 8, the final phase of the project.

Do not rebuild the application or introduce unnecessary features. Focus on verification, corrections, documentation and submission readiness.

## 1. Complete data pipeline verification

Verify the entire pipeline from data acquisition to the dashboard and ML model.

- Verify that all three acquisition methods are implemented: Web scraping, API consumption and Open Data.
- Confirm that the original datasets are the primary data source.
- Verify that scraped listings and API data are properly integrated.
- Verify raw, cleaned, integrated and MySQL record counts.
- Check data cleaning, transformations, geographic joins and duplicate handling.
- Verify that no significant records are silently excluded.
- Confirm that the entire pipeline is reproducible.

Generate a final data reconciliation report with actual record counts.

## 2. Statistical analysis verification

- Verify that at least three valid hypotheses have been formulated and tested.
- Verify statistical methods, assumptions, calculations and p-values.
- Confirm that interpretations correspond to the actual results.
- Ensure that the conclusions answer the project's problématique.
- Verify that all analyses use the corrected integrated dataset.
- Clearly distinguish correlation from causation and advertised prices from actual transaction prices.

## 3. Backend and database testing

- Verify MySQL connectivity and database integrity.
- Test every REST API endpoint.
- Verify filtering, sorting, pagination and aggregation.
- Test invalid inputs, empty results and error handling.
- Verify that database queries use parameterised SQL.
- Confirm that API responses correspond to actual database records.
- Ensure credentials and sensitive information are not exposed.

## 4. Frontend testing

Launch the application and test it in a real browser.

Verify:
- All SPA navigation sections.
- AJAX requests without full page reloads.
- KPI accuracy.
- Interactive filters.
- Chart rendering.
- Geographic maps.
- Property explorer.
- Hypothesis testing results.
- CSV export.
- Responsive layouts.
- Loading, empty and error states.
- French interface consistency.
- Absence of JavaScript console errors.

Correct identified bugs without unnecessarily redesigning the application.

## 5. Machine learning verification

- Confirm that the model was trained using the corrected dataset.
- Verify preprocessing and feature selection.
- Verify the absence of data leakage.
- Confirm evaluation on independent test data.
- Verify saved model loading.
- Test the prediction endpoint and frontend estimation form.
- Verify model metrics and feature importance.
- Clearly document prediction limitations.

Do not present estimated prices as official property valuations.

## 6. Mandatory README.md

Create or update the root README.md in French.

The teacher explicitly requires the following seven sections:

1. Le cadre du projet.
2. Le module concerné.
3. Les noms des étudiants.
4. Les concepts clés utilisés.
5. Les questions d'analyse posées.
6. La chaîne de collecte de données.
7. Les résultats obtenus.

Additionally, include:
- Project problématique.
- Application architecture.
- Technology stack.
- Data sources.
- Installation instructions.
- MySQL configuration.
- Data acquisition and processing commands.
- Statistical analysis commands.
- ML training instructions.
- Application launch instructions.
- Project structure.
- Known limitations.

Use actual project information and results.

If student names or module information are missing, ask me instead of inventing them.

## 7. Mandatory written report (2–3 pages)

Prepare the final written report in French.

Title: Observatoire du marché immobilier algérien.

The teacher requires:
- Le contexte économique choisi.
- Les concepts clés liés aux questions étudiées.
- La motivation derrière chaque question.
- Une brève interprétation des résultats.

Structure the report as follows:
- Introduction et contexte économique.
- Problématique et objectifs.
- Sources et chaîne de traitement des données.
- Questions d'analyse et hypothèses.
- Principaux résultats et interprétations.
- Modèle prédictif.
- Limites et conclusion.

Use actual statistical results and model performance metrics.

Keep the final report strictly between 2 and 3 pages.

Generate an editable report and a PDF version if the necessary tools are available. Verify the final page count.

## 8. Mandatory presentation video (3 minutes)

Prepare a French presentation script and recording plan lasting approximately three minutes.

Suggested structure:
- 00:00–00:25 — Contexte et problématique.
- 00:25–00:45 — Questions d'analyse.
- 00:45–01:15 — Processus de collecte et traitement.
- 01:15–02:10 — Démonstration du tableau de bord.
- 02:10–02:40 — Principaux résultats et estimation ML.
- 02:40–03:00 — Conclusion.

Include:
- Exact narration.
- Dashboard sections to demonstrate.
- Filters to use.
- Charts to highlight.
- Actual statistical results to mention.
- An example property price estimation.

Save the script and recording instructions in the documentation directory.

Do not claim that the video has been recorded unless an actual video file has been produced.

## 9. AI prompts documentation

The teacher explicitly requires all AI prompts to be stored in a directory named `prompts`.

- Verify that prompts from Phases 1–8 are present.
- Include the Git setup prompt, verification prompts, data integration correction and other AI prompts actually used.
- Mention the actual LLM name and version for each prompt.
- Preserve the original prompt content.
- Do not invent missing prompts or model versions.
- Report any missing information and ask me to provide it.

Save this complete prompt in `prompts/phase_08.md`.

## 10. Git repository verification

Verify compliance with the teacher's Git requirements:

- The teacher's repository was cloned, not forked.
- The team's repository is correctly configured.
- Previous development commits are preserved.
- The repository does not exceed 20 MB.
- No credentials, virtual environments or unnecessary generated files are tracked.
- Large datasets and model artifacts are handled appropriately.
- Required project files are present.
- External datasets have documented acquisition or restoration instructions.

Ensure that another team member can clone the repository and reproduce the application.

Do not rewrite Git history or delete existing work without approval.

## 11. Final deliverables

Ensure the following deliverables are ready:

- Complete functional source code.
- Flask backend and REST Web Services.
- Interactive SPA dashboard.
- MySQL database schema and loading scripts.
- Data acquisition and processing scripts.
- Statistical analysis and hypothesis testing.
- Machine learning estimation feature.
- README.md.
- Complete prompts directory.
- Written report (2–3 pages).
- Presentation video script and recording plan.
- Final verification report.

Create:
- `reports/final_verification_report.md`
- `reports/submission_checklist.md`
- `docs/rapport_final.pdf`, if PDF generation is available.
- `docs/presentation_script.md`
- `prompts/phase_08.md`

## 12. Final acceptance criteria

The project is ready for submission only when:

- All mandatory teacher requirements are satisfied.
- At least three hypotheses have been tested.
- All three data acquisition methods are implemented.
- The original datasets are correctly integrated.
- The dashboard and ML model use the appropriate integrated data.
- The application works without critical errors.
- All reported results are genuine and reproducible.
- The repository respects the 20 MB limit.
- All required documentation is complete.

## 13. Completion

Provide a final summary containing:
- Actual dataset sizes and sources.
- Main statistical findings.
- ML model performance.
- API and browser test results.
- Bugs identified and corrected.
- Files created or modified.
- Repository size.
- Compliance with every teacher requirement.
- Remaining manual tasks and blockers.

Commit all Phase 8 changes using exactly this commit message:

git commit -m "phase 8"

Push the changes to the team's configured GitHub repository.

Do not claim the project is fully ready if mandatory deliverables are missing or tests have failed.