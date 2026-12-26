"""Evaluate the fixed model selection on unseen groups and export diagnostics."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, median_absolute_error, root_mean_squared_error, r2_score

from ml.prepare_data import TARGET
from ml.train import SEED


def metrics(actual, predicted):
    return {"mae": float(mean_absolute_error(actual, predicted)),
            "rmse": float(root_mean_squared_error(actual, predicted)),
            "r2": float(r2_score(actual, predicted)) if len(actual) > 1 and np.ptp(actual) > 0 else None,
            "median_absolute_error": float(median_absolute_error(actual, predicted))}


def evaluate(training, testing, features, models, scores, selected):
    actual = testing[TARGET].to_numpy()
    predictions = {name: model.predict(testing[features]) for name, model in models.items()}
    for name, prediction in predictions.items():
        scores[name]["test"] = metrics(actual, prediction)
    predicted = predictions[selected]
    errors = testing[["wilaya_id", "type_code", TARGET]].copy()
    errors["prediction"] = predicted
    thresholds = sorted(set(training[TARGET].quantile([.25, .5, .75]).tolist()))
    errors["price_range"] = pd.cut(errors[TARGET], [-np.inf, *thresholds, np.inf]).astype(str)
    groups = {}
    for dimension in ["wilaya_id", "type_code", "price_range"]:
        groups[dimension] = [{"group": str(label), "n": len(rows),
                              "metrics": metrics(rows[TARGET], rows.prediction) if len(rows) >= 10 else None}
                             for label, rows in errors.groupby(dimension)]
    result = permutation_importance(models[selected], testing[features], actual,
                                    scoring="neg_mean_absolute_error", n_repeats=15, random_state=SEED)
    importance = [{"feature": name, "mean_mae_increase": float(mean), "std": float(std)}
                  for name, mean, std in zip(features, result.importances_mean, result.importances_std)]
    return scores, groups, importance, actual, predicted


def figures(folder, scores, importance, actual, predicted):
    folder.mkdir(parents=True, exist_ok=True)
    def save(fig, name):
        fig.tight_layout()
        fig.savefig(folder / name, dpi=130)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.scatter(actual, predicted, color="#14877e")
    bounds = [min(actual.min(), predicted.min()), max(actual.max(), predicted.max())]
    ax.plot(bounds, bounds, "--", color="#73858a")
    ax.set(xlabel="Prix réel (DZD)", ylabel="Prix estimé (DZD)", title="Prix observés et estimés — test")
    save(fig, "ml_actual_predicted.png")
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(actual - predicted, color="#14877e", bins="auto")
    ax.axvline(0, color="#73858a", linestyle="--")
    ax.set(xlabel="Résidu (DZD)", ylabel="Effectif", title="Distribution des résidus — test")
    save(fig, "ml_residuals.png")
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(list(scores), [row["test"]["mae"] for row in scores.values()], color="#14877e")
    ax.set(xlabel="MAE (DZD)", title="Comparaison des modèles — test")
    save(fig, "ml_comparison.png")
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh([row["feature"] for row in importance], [row["mean_mae_increase"] for row in importance],
            xerr=[row["std"] for row in importance], color="#14877e")
    ax.set(xlabel="Augmentation de MAE (DZD)", title="Importance par permutation — test")
    save(fig, "ml_importance.png")


def eligibility_figure(folder, audit):
    folder.mkdir(parents=True, exist_ok=True)
    labels = ["MySQL", "Vente", "Prix total", "Résidentiel admissible"]
    counts = [audit["mysql_rows"], audit["transactions"].get("sale", 0),
              audit["transactions"].get("sale", 0) - audit["excluded_sequentially"]["base_prix_incompatible"],
              audit["eligible_rows"]]
    fig, ax = plt.subplots(figsize=(7, 3.6))
    bars = ax.barh(labels, counts, color=["#8ea5a3", "#8ea5a3", "#8ea5a3", "#14877e"])
    ax.set_xscale("symlog", linthresh=1)
    ax.bar_label(bars, padding=4)
    ax.set_xlim(0, max(counts + [1]) * 3)
    ax.invert_yaxis()
    ax.set(xlabel="Nombre de lignes (échelle logarithmique)", title="Éligibilité pour la prédiction résidentielle")
    fig.tight_layout()
    fig.savefig(folder / "ml_eligibility.png", dpi=130)
    plt.close(fig)
