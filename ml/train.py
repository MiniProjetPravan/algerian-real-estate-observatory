"""Group-aware model selection using only training data."""
import time

import numpy as np
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from ml.prepare_data import CATEGORICAL, MIN_GROUPS, MIN_ROWS, TARGET, select_features

SEED = 42
MODELS = ["Dummy Regressor", "Linear Regression", "Random Forest Regressor", "Gradient Boosting Regressor"]


def split(frame):
    if len(frame) < MIN_ROWS or frame.group.nunique() < MIN_GROUPS:
        return None
    train, test = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=SEED)
                       .split(frame, groups=frame.group))
    training, testing = frame.iloc[train], frame.iloc[test]
    if len(training) < 30 or len(testing) < 10 or testing.group.nunique() < 5:
        return None
    return training, testing


def pipeline(features, estimator):
    categories = [name for name in features if name in CATEGORICAL]
    numbers = [name for name in features if name not in CATEGORICAL]
    preprocess = ColumnTransformer([
        ("cat", Pipeline([("impute", SimpleImputer(strategy="constant", fill_value="__missing__")),
                          ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), categories),
        ("num", Pipeline([("impute", SimpleImputer(strategy="median", keep_empty_features=True)),
                          ("scale", StandardScaler())]), numbers),
    ])
    return TransformedTargetRegressor(regressor=Pipeline([("preprocess", preprocess), ("model", estimator)]))


def train(training):
    features = select_features(training)
    candidates = [
        (MODELS[0], DummyRegressor(strategy="median"), {}),
        (MODELS[1], LinearRegression(), {}),
        (MODELS[2], RandomForestRegressor(n_estimators=100, random_state=SEED, n_jobs=1),
         {"regressor__model__max_depth": [4, None], "regressor__model__min_samples_leaf": [2, 5]}),
        (MODELS[3], GradientBoostingRegressor(random_state=SEED, n_estimators=100),
         {"regressor__model__max_depth": [2, 3], "regressor__model__learning_rate": [.05, .1]}),
    ]
    fitted, scores = {}, {}
    cv = GroupKFold(n_splits=5)
    for name, estimator, params in candidates:
        if name == MODELS[0]:
            grids = [params]
        else:
            grids = [{**params, "func": [None], "inverse_func": [None]},
                     {**params, "func": [np.log1p], "inverse_func": [np.expm1]}]
        search = GridSearchCV(pipeline(features, estimator), grids, cv=cv,
                              scoring="neg_mean_absolute_error", error_score="raise", n_jobs=1)
        started = time.perf_counter()
        search.fit(training[features], training[TARGET], groups=training.group)
        fitted[name] = search.best_estimator_
        scores[name] = {"cv_mae": float(-search.best_score_), "training_seconds": time.perf_counter() - started,
                        "parameters": {key: (value.__name__ if callable(value) else value)
                                       for key, value in search.best_params_.items()}}
    # Select before evaluating the test set. Prefer the simpler model within 1% of minimum CV MAE.
    best_mae = min(value["cv_mae"] for value in scores.values())
    selected = next(name for name in MODELS if scores[name]["cv_mae"] <= best_mae * 1.01)
    return features, fitted, scores, selected
