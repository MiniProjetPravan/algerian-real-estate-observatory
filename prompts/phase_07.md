# Prompt record

- LLM name and version: GPT-6 (Codex)
- Date: 26 December 2026

---

# Phase 7 — Machine Learning and Property Price Prediction

Continue developing the Algerian real estate data observatory.

Previous phases have been completed:
- Phase 1: Data acquisition.
- Phase 2: Data cleaning, transformation and integration.
- Phase 3: MySQL database design and storage.
- Phase 4: Statistical analysis and hypothesis testing.
- Phase 5: Flask backend and REST API.
- Phase 6: Interactive SPA dashboard.

Inspect the existing repository, database, processed datasets, statistical results, backend and frontend before starting.

Implement only Phase 7.

## 1. Dataset preparation

Retrieve the cleaned property data from MySQL.

Define the target variable:
- Total advertised property sale price in DZD.

Select relevant input features based on actual data availability:
- Wilaya.
- Commune.
- Surface area.
- Property type.
- Number of rooms.
- Property condition.
- Floor.
- Population density.
- Other relevant property characteristics.

Requirements:
- Train the model on residential properties for sale.
- Exclude rental listings and incompatible property categories.
- Handle missing values appropriately.
- Encode categorical variables.
- Investigate skewed price distributions.
- Prevent data leakage, particularly from price per square metre and other variables derived from the target price.
- Prevent duplicate or near-duplicate listings from appearing across training and testing sets.

## 2. Model training

Train and compare the following models:

- Dummy Regressor as a baseline.
- Linear Regression.
- Random Forest Regressor.
- Gradient Boosting Regressor.

Use Scikit-learn pipelines and ColumnTransformer to ensure consistent preprocessing during training and prediction.

Split the dataset into training and testing sets. Use cross-validation on the training data for model selection.

Use reproducible random seeds.

Perform reasonable hyperparameter tuning without unnecessarily increasing training time.

Keep the final test set independent of model selection and hyperparameter tuning.

## 3. Model evaluation

Evaluate the models using:

- MAE (Mean Absolute Error).
- RMSE (Root Mean Squared Error).
- R² (Coefficient of Determination).
- Median Absolute Error.

Generate a model comparison table.

Evaluate prediction errors across different wilayas, property types and price ranges where sample sizes are sufficient.

Generate visualisations:
- Actual versus predicted prices.
- Residual distribution.
- Model performance comparison.
- Feature importance.

Select the best-performing model based on predictive accuracy, generalisation and computational efficiency.

Do not fabricate performance metrics or manipulate the test set to improve results.

## 4. Model interpretability

Identify which property characteristics contribute most to price predictions.

Use appropriate methods such as:
- Regression coefficients.
- Permutation importance.
- Tree-based feature importance where applicable.

Compare the findings with the statistical results obtained during Phase 4.

Explain the results in French.

Do not interpret feature importance as proof of causation.

## 5. Model persistence

Save the selected trained model together with its preprocessing pipeline using Joblib.

Save relevant metadata:
- Model name.
- Training date.
- Training dataset size.
- Input features.
- Supported property categories and locations.
- Evaluation metrics.
- Model limitations.

Provide a reproducible training command.

Ensure the saved model does not cause the Git repository to exceed 20 MB. If necessary, exclude the model artifact from Git and document how to regenerate it.

## 6. Flask REST API integration

Extend the existing Flask backend with:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/predict | Predict property price |
| GET | /api/model/metrics | Retrieve model evaluation metrics |
| GET | /api/model/features | Retrieve supported input features |
| GET | /api/model/importance | Retrieve feature importance |

The prediction endpoint must:
- Validate all input fields.
- Reject invalid surface areas and unsupported property categories.
- Handle unknown categorical values appropriately.
- Detect inputs outside the model's supported training distribution.
- Return the estimated total price in DZD.
- Return the estimated price per square metre.
- Return meaningful warnings and error messages.

Load the trained model once rather than retraining it for every request.

## 7. Frontend integration

Add a new section to the existing SPA dashboard named:

**Estimation du prix immobilier**

Create an interactive prediction form containing the relevant supported features:
- Wilaya.
- Commune.
- Type de bien.
- Superficie.
- Nombre de pièces.
- État du bien.
- Other available characteristics.

Use AJAX to submit the form to the prediction endpoint without reloading the page.

Display:
- Estimated property price.
- Estimated price per square metre.
- Model performance indicators.
- Feature importance chart.
- Model limitations.

If displaying a prediction interval, calculate and validate it using an appropriate statistical method. Do not invent an uncertainty range.

Clearly state that predictions estimate advertised prices and do not constitute an official property valuation.

Maintain the existing dashboard design and French interface.

## 8. Testing

Verify:
- Reproducibility of model training.
- Absence of data leakage.
- Correct preprocessing.
- Model evaluation on unseen data.
- Model saving and loading.
- Prediction endpoint functionality.
- Invalid and missing input handling.
- Unsupported property characteristics.
- Frontend prediction form.
- AJAX integration.
- Consistency between backend predictions and direct model predictions.
- Absence of JavaScript console errors.

Use actual data and execute the tests.

## 9. Deliverables

Adapt the existing project structure to include:

- `ml/prepare_data.py`
- `ml/train.py`
- `ml/evaluate.py`
- `ml/predict.py`
- `ml/run_training.py`
- `models/`
- `results/ml_metrics.json`
- `results/feature_importance.json`
- `results/figures/`
- `reports/ml_report.md`
- `prompts/phase_07.md`

Extend the existing backend and frontend without unnecessarily duplicating functionality.

Update the README, requirements.txt, API documentation and .gitignore.

Save this complete prompt in `prompts/phase_07.md`, mentioning the actual LLM name and version used.

## 10. Constraints

- Use Python, Pandas, NumPy, Scikit-learn and Joblib.
- Use actual data from MySQL.
- Preserve all previous work.
- Keep the Git repository below 20 MB.
- Write modular, readable and commented code.
- Do not fabricate predictions, metrics or test results.
- Do not introduce deep learning or unnecessary infrastructure.
- If the available dataset is insufficient for reliable predictions, explicitly document this limitation.

## 11. Completion

Provide a concise summary containing:
- Training and testing dataset sizes.
- Selected features.
- Models trained.
- Actual model comparison metrics.
- Best-performing model and selection justification.
- Most influential property characteristics.
- Implemented API endpoints.
- Frontend features.
- Actual test results.
- Remaining limitations.
- Readiness for Phase 8.

Commit all Phase 7 changes using exactly this commit message:

git commit -m "phase 7"

Push the changes to the team's configured GitHub repository.

Stop after completing Phase 7.