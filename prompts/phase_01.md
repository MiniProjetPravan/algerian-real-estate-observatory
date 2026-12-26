# Prompt record

- LLM name and version: GPT-6 (Codex)
- Date: 26 December 2026 (local project session)
- Prompt recorded verbatim below.

---

# Phase 1 — Data Acquisition

## Project context

We are developing an interactive data observatory for the Algerian real estate market as part of a university mini-project.



**Problématique :**\
Quels sont les facteurs qui déterminent les prix de l'immobilier en Algérie, et comment varient-ils selon la localisation géographique, la superficie et les caractéristiques des biens immobiliers sur le marché immobilier algérien ?



The complete project will use Python, Flask, MySQL, HTML, CSS, JavaScript, REST APIs and AJAX, with an optional machine learning model for price prediction.



For now, implement **only Phase 1: Data Acquisition**.

## 1. Existing dataset (Open Data)

I already have a real estate dataset.

- Inspect the existing repository and locate the dataset.
- Analyse its structure, columns, data types, size and geographic coverage.
- Identify missing values, duplicates and potentially invalid records.
- Identify which relevant property characteristics are missing.
- Document the dataset's source and limitations. Do not invent provenance.
- Preserve the original dataset without modifying it.

## 2. Web scraping

Develop a Python scraper to collect additional Algerian real estate listings from Ouedkniss, Lkeria or another relevant source.



Collect the following attributes whenever available:

- Listing ID
- Price and currency
- Surface area
- Wilaya and commune
- Property type
- Transaction type (sale/rental)
- Number of rooms
- Property condition
- Floor
- Publication date
- Collection date
- Source URL

Requirements:

- Inspect the website before implementing the scraper.
- Respect its terms of service, robots.txt and rate limits.
- Implement pagination, error handling, logging and configurable collection limits.
- Do not bypass access restrictions or CAPTCHA.
- Save collected data in CSV or JSON format.
- Test the scraper on a small sample before larger collection.
- If a source is inaccessible, document the issue and investigate permitted alternatives.

## 3. API consumption

Identify and use a reliable API providing complementary information about Algeria, such as:

- Wilaya and commune identifiers.
- Geographic coordinates.
- Population and population density.
- Other relevant geographic or socioeconomic indicators.

Prioritise information that can be linked to the existing property dataset and used to explain geographic price differences.



Implement API requests, pagination where applicable, error handling, logging and local data export.



Verify that the API actually works. Do not invent endpoints or generate fictional data.

## 4. Project structure

Adapt the existing repository structure where necessary:
```kotlin
acquisition/
    inspect_dataset.py
    scraper.py
    api_collection.py
    run_collection.py
data/
    raw/
    external/
    processed/
logs/
prompts/
    phase_01.md
reports/
    acquisition_report.md
requirements.txt
.gitignore
README.md
```

## 5. Documentation

Generate an acquisition report containing:

- Description of each data source.
- Acquisition methods used.
- Number of records collected per source.
- Available attributes.
- Geographic coverage.
- Missing values and duplicates.
- Data quality issues.
- Collection limitations.
- Recommendations for Phase 2.

Update the README with the acquisition pipeline and instructions for reproducing it.



The teacher requires all AI prompts to be documented. Save this complete prompt in `prompts/phase_01.md`, mentioning the actual LLM name and version used.

## 6. Constraints

- The Git repository must not exceed 20 MB.
- Exclude large datasets, logs, credentials and virtual environments from Git where appropriate.
- Do not collect unnecessary personal information.
- Preserve raw data for reproducibility.
- Write modular, readable and commented Python code.
- Do not fabricate data or successful execution results.
- Do not implement MySQL, Flask, the dashboard, hypothesis testing or machine learning yet.

## 7. Expected outcome

At the end of Phase 1, we must have:

- An inspected existing dataset.
- A functional and tested web scraper.
- A functional and tested API collection script.
- Raw data from the three acquisition methods.
- A preliminary data quality report.
- Updated documentation and recorded AI prompts.

Start by inspecting the existing repository and dataset. Then implement and test each acquisition method sequentially.



At the end, provide a concise summary of completed tasks, files created or modified, actual collection results, unresolved issues and readiness for Phase 2.



Stop after completing Phase 1.
