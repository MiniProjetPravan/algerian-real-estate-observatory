# Prompt record

- LLM name and version: GPT-6 (Codex)
- Date: 26 December 2026

---

# Phase 4 — Statistical Analysis and Hypothesis Testing

Continue developing the Algerian real estate data observatory.

Previous phases have been completed:
- Phase 1: Data acquisition.
- Phase 2: Data cleaning, transformation and integration.
- Phase 3: MySQL database design and storage.

Inspect the existing repository, database schema, processed data and previous reports before starting.

**Problématique :**

Quels sont les facteurs qui déterminent les prix de l'immobilier en Algérie, et comment varient-ils selon la localisation géographique, la superficie et les caractéristiques des biens immobiliers sur le marché immobilier algérien ?

Implement only Phase 4.

## 1. Exploratory Data Analysis (EDA)

Retrieve the cleaned data from MySQL and perform descriptive statistical analysis:

- Mean, median, standard deviation and quartiles of property prices.
- Price per square metre distribution.
- Price distribution by wilaya and commune.
- Price distribution by property type.
- Relationship between surface area and price.
- Relationship between property characteristics and price.
- Correlations between relevant numerical variables.
- Geographic coverage and sample representativeness.

Analyse sale and rental properties separately.

## 2. Hypothesis formulation and testing

Investigate the following proposed hypotheses:

### H1 — Geographic location

Property prices per square metre differ significantly between wilayas.

Methods:
- Descriptive statistics by wilaya.
- ANOVA or Kruskal-Wallis test, depending on statistical assumptions.
- Box plots and geographic comparisons.

### H2 — Surface area

Property surface area is positively associated with total property price.

Methods:
- Pearson or Spearman correlation.
- Simple linear regression.
- Scatter plot with regression line.

### H3 — Property type

Property type significantly influences price per square metre.

Methods:
- Group comparisons.
- ANOVA or Kruskal-Wallis test.
- Box plots.

### H4 — Property characteristics

The number of rooms, property condition and other available characteristics are associated with property prices after accounting for surface area and location.

Methods:
- Multiple linear regression.
- Regression coefficient analysis.
- Statistical significance and confidence intervals.

### H5 — Population density

Population density is associated with higher property prices per square metre.

Methods:
- Pearson or Spearman correlation.
- Regression analysis.
- Geographic comparisons.

H4 and H5 should only be implemented if the collected data provides sufficient reliable information.

Implement at least three valid hypotheses. If a proposed hypothesis cannot be tested reliably, replace it with a justified alternative based on the available data.

## 3. Statistical methodology

For each hypothesis:

- Define the null hypothesis (H0).
- Define the alternative hypothesis (H1).
- Explain its relevance to the problématique.
- Select and justify the statistical method.
- Verify the assumptions of the selected test.
- Use a significance level of 5%.
- Calculate the test statistic and p-value.
- Calculate effect sizes and confidence intervals where appropriate.
- State whether H0 is rejected or not rejected.
- Interpret the results in simple French.
- Discuss limitations and potential confounding variables.

Apply multiple-testing corrections where appropriate.

Do not confuse correlation with causation or statistical significance with practical importance.

## 4. Visualisations

Generate appropriate visualisations using Matplotlib or Seaborn:

- Histograms.
- Box plots.
- Bar charts.
- Scatter plots.
- Correlation heatmaps.
- Regression plots.

Export visualisations and structured analytical results in formats that can be reused by the future REST API and interactive dashboard.

## 5. Analysis report

Generate a report in French containing:

- Questions d'analyse.
- Motivation de chaque hypothèse.
- Méthodologie statistique.
- Résultats obtenus.
- Visualisations.
- Interprétation des résultats.
- Limites de l'analyse.
- Conclusion répondant à la problématique.

Explicitly distinguish advertised property prices from actual transaction prices.

## 6. Deliverables

Adapt the existing project structure to include:

- `analysis/descriptive_statistics.py`
- `analysis/hypotheses.py`
- `analysis/correlation.py`
- `analysis/regression.py`
- `analysis/visualisations.py`
- `analysis/run_analysis.py`
- `results/statistics.json`
- `results/hypotheses.json`
- `results/figures/`
- `reports/analysis_report.md`
- `prompts/phase_04.md`

The entire analysis must be reproducible through a single command.

Update the README, requirements.txt and .gitignore where necessary.

Save this complete prompt in `prompts/phase_04.md`, mentioning the actual LLM name and version used.

## 7. Constraints

- Use Python, Pandas, NumPy, SciPy, Statsmodels, Matplotlib and Seaborn where appropriate.
- Retrieve data from the existing MySQL database.
- Do not fabricate statistical results.
- Do not manipulate data to confirm hypotheses.
- Preserve all previous work.
- Keep the Git repository below 20 MB.
- Write modular, readable and commented code.
- Do not implement Flask, REST APIs, the interactive dashboard or the ML prediction feature yet.

## 8. Completion

Provide a concise summary containing:

- Hypotheses tested.
- Statistical methods used.
- Actual results and p-values.
- Hypothesis testing decisions.
- Main conclusions.
- Files created or modified.
- Remaining limitations.
- Readiness for Phase 5.

Commit all Phase 4 changes using exactly this commit message:

git commit -m "phase 4"

Push the changes to the team's configured GitHub repository.

Stop after completing Phase 4.