# Prompt record

- LLM name and version: GPT-6 (Codex)
- Date: 26 December 2026

---

# Phase 5 — Flask Backend and REST API

Continue developing the Algerian real estate data observatory.

Previous phases have been completed:
- Phase 1: Data acquisition.
- Phase 2: Data cleaning, transformation and integration.
- Phase 3: MySQL database design and storage.
- Phase 4: Statistical analysis and hypothesis testing.

Inspect the existing repository, database schema, SQL queries, statistical results and documentation before starting.

Implement only Phase 5.

## 1. Flask backend

Develop a modular Flask application that:
- Connects to the existing MySQL database.
- Reuses existing database connections and analytical functions.
- Exposes data through REST Web Services.
- Returns structured JSON responses.
- Uses Flask Blueprints to organise routes.
- Handles configuration through environment variables.
- Serves the future SPA entry point.

## 2. REST API endpoints

Implement the following endpoints, adapting them to the actual database schema:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/health | Backend and database health |
| GET | /api/properties | Paginated property listings |
| GET | /api/properties/{id} | Individual property details |
| GET | /api/statistics | General market KPIs |
| GET | /api/wilayas | Available wilayas |
| GET | /api/communes | Available communes |
| GET | /api/property-types | Available property types |
| GET | /api/analysis/geographic | Geographic price comparisons |
| GET | /api/analysis/surface | Surface and price relationship |
| GET | /api/analysis/property-types | Analysis by property type |
| GET | /api/analysis/characteristics | Analysis of property characteristics |
| GET | /api/analysis/correlations | Correlation results |
| GET | /api/hypotheses | Hypothesis testing results |
| GET | /api/map | Geographic data and aggregated prices |
| GET | /api/sources | Data sources and collection information |

Expose all relevant statistical results produced during Phase 4, including any additional hypotheses.

## 3. Dynamic filtering

Support relevant query parameters:
- Wilaya.
- Commune.
- Property type.
- Transaction type.
- Minimum and maximum price.
- Minimum and maximum surface area.
- Number of rooms.
- Property condition.
- Publication date range, if available.
- Pagination.
- Sorting.

Example:

GET /api/properties?wilaya=Alger&property_type=Appartement&min_surface=80&page=1&limit=20

Ensure relevant analytical endpoints and KPI calculations respond consistently to filters.

Clearly distinguish precomputed hypothesis results from dynamically filtered descriptive statistics.

## 4. API response format

Use consistent JSON structures containing:
- Requested data.
- Metadata.
- Pagination information where applicable.
- Applied filters.
- Meaningful error messages.

Handle missing values and JSON serialisation of dates, decimal numbers and statistical values correctly.

Use appropriate HTTP status codes, including 200, 400, 404 and 500.

## 5. Security and performance

- Use parameterised SQL queries.
- Validate and sanitise input parameters.
- Prevent SQL injection.
- Restrict pagination limits.
- Whitelist sortable columns.
- Protect database credentials.
- Reuse database indexes and efficient aggregation queries.
- Avoid loading the entire dataset into memory unnecessarily.
- Configure logging and error handling.
- Do not expose internal errors or sensitive information.

Do not introduce unnecessary authentication or user management features.

## 6. API testing

Test every implemented endpoint using actual data.

Verify:
- Successful requests.
- Invalid parameters.
- Missing resources.
- Empty results.
- Combined filters.
- Pagination and sorting.
- Database connection errors.
- Accuracy of statistical responses compared with Phase 4.
- Consistency between filtered KPIs and property listings.

Use Flask's test client and pytest where appropriate.

## 7. API documentation

Document every endpoint, including:
- HTTP method and URL.
- Supported query parameters.
- Example requests and responses.
- Response fields.
- Possible error codes.

The documentation must allow the future frontend developer to consume the API without inspecting backend implementation details.

## 8. Deliverables

Adapt the existing project structure to include:

- `app.py`
- `backend/routes/`
- `backend/services/`
- `backend/utils/`
- `tests/test_api.py`
- `docs/api.md`
- `reports/backend_report.md`
- `prompts/phase_05.md`

Reuse existing modules rather than duplicating functionality.

Update the README, requirements.txt and .gitignore where necessary.

Save this complete prompt in `prompts/phase_05.md`, mentioning the actual LLM name and version used.

## 9. Constraints

- Use Python, Flask, MySQL, REST and JSON.
- Preserve all previous work.
- Keep the Git repository below 20 MB.
- Write modular, readable and commented code.
- Do not fabricate data or test results.
- Do not hardcode statistical results.
- Do not implement the interactive frontend, dashboard or ML prediction feature yet.

## 10. Completion

Provide a concise summary containing:
- Implemented endpoints.
- Supported filters.
- Files created or modified.
- Actual API test results.
- Instructions for launching the Flask server.
- Remaining limitations.
- Readiness for Phase 6.

Commit all Phase 5 changes using exactly this commit message:

git commit -m "phase 5"

Push the changes to the team's configured GitHub repository.

Stop after completing Phase 5.

---

Follow-up during implementation:

keep going
