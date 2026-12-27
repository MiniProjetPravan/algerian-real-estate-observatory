# Prompt record

- LLM name and version: GPT-6 (Codex)
- Date: 26 December 2026

---

# Phase 3 — MySQL Database Design and Storage

Continue developing the Algerian real estate data observatory.



Previous phases have been completed:

- Phase 1: Data acquisition (existing dataset, web scraping and API consumption).
- Phase 2: Data cleaning, transformation, integration and validation.

Inspect the existing repository, processed datasets, scripts and documentation before starting.



Implement only Phase 3.

## 1. Database design

Design a normalised MySQL relational database based on the actual processed dataset.



Include appropriate tables for:

- Properties.
- Wilayas and communes.
- Property types.
- Data sources.
- Geographic and demographic information.

Adapt the schema to the actual available data rather than introducing unnecessary tables.



Define:

- Primary and foreign keys.
- Appropriate data types.
- Integrity constraints.
- Unique constraints to prevent duplicates.
- Indexes to optimise filtering, joins and analytical queries.

## 2. Database implementation

- Create a SQL script to initialise the database and its tables.
- Implement a reusable Python database connection module.
- Store database credentials securely using environment variables.
- Provide a `.env.example` file without actual credentials.
- Implement proper connection management and error handling.

## 3. Data loading

Develop a Python script that imports the cleaned and integrated datasets into MySQL.



Requirements:

- Respect foreign key dependencies.
- Use batch inserts for efficiency.
- Use parameterised SQL queries.
- Handle missing values correctly.
- Prevent duplicate records when rerunning the import.
- Use transactions and rollback on failure.
- Log successful and failed imports.

## 4. Database queries

Implement and test SQL queries for:

- Total number of properties.
- Average and median property prices.
- Average and median prices per square metre.
- Property distribution by wilaya and commune.
- Property distribution by type.
- Price comparisons by surface area and property characteristics.
- Filtering by location, property type and price range.

These queries will support the future statistical analysis and dashboard.

## 5. Testing and validation

- Verify database connectivity.
- Compare imported record counts with the processed datasets.
- Verify referential integrity.
- Test duplicate prevention.
- Test analytical queries against actual data.
- Report any rejected or missing records.

## 6. Deliverables

Adapt the existing project structure to include:

- `database/schema.sql`
- `database/connection.py`
- `database/load_data.py`
- `database/queries.sql`
- `database/validate.py`
- `database/run_database.py`
- `reports/database_report.md`
- `prompts/phase_03.md`
- `.env.example`

Provide a reproducible database initialisation and loading process.



Update the README, requirements.txt and .gitignore where necessary.



Save this complete prompt in `prompts/phase_03.md`, mentioning the actual LLM name and version used.

## 7. Constraints

- Use MySQL, not SQLite or PostgreSQL.
- Preserve all previous work.
- Do not expose database credentials.
- Keep the Git repository below 20 MB.
- Write modular, readable and commented code.
- Do not fabricate data or test results.
- Do not implement Flask, REST APIs, the dashboard, hypothesis testing or machine learning yet.
- If MySQL is unavailable or credentials are missing, report the blocker instead of claiming successful execution.

## 8. Completion

Provide a concise summary containing:

- Database schema.
- Files created or modified.
- Actual imported record counts.
- Validation and query results.
- Remaining issues.
- Readiness for Phase 4.

Commit all Phase 3 changes using exactly this commit message:



git commit -m "phase 3"



Push the changes to the team's configured GitHub repository.



Stop after completing Phase 3.

## Follow-up user prompt

show me the db
