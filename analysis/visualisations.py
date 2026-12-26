"""Export static, French-labelled figures for the report and future UI."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .regression import fit

COLOR = "#176b72"


def save(fig, folder, name):
    fig.tight_layout()
    fig.savefig(folder / name, dpi=140, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def charts(groups, correlation_results, folder):
    folder.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    for ax, name, label in zip(axes.flat, ["sale_total", "rent_monthly", "sale_per_m2", "rent_per_m2_month"], ["Vente — prix total (DA)", "Location — DA/mois", "Vente — DA/m²", "Location — DA/m²/mois"]):
        frame, metric = groups[name]
        values = frame[metric].dropna()
        ax.hist(np.log10(values), bins=min(8, len(values)), color=COLOR, edgecolor="white")
        ax.set(title=f"{label} · n={len(values)}", xlabel="log₁₀ du prix affiché", ylabel="Effectif")
    save(fig, folder, "histogrammes.png")

    fig, axes = plt.subplots(2, 2, figsize=(11, 8))
    for ax, population, dimension in zip(axes.flat, ["sale_per_m2", "sale_per_m2", "rent_per_m2_month", "rent_per_m2_month"], ["wilaya_name", "type_code", "wilaya_name", "type_code"]):
        frame, metric = groups[population]
        labels, values = [], []
        for label, group in frame.dropna(subset=[metric]).groupby(dimension, dropna=False):
            labels.append(f"{label}\n(n={len(group)})")
            values.append(group[metric].to_numpy())
        ax.boxplot(values, tick_labels=labels, patch_artist=True, boxprops={"facecolor": "#a9d3d2"})
        ax.set_yscale("log")
        ax.set(title=f"{'Vente' if population.startswith('sale') else 'Location'} — {'wilaya' if dimension == 'wilaya_name' else 'type'}", ylabel="DA/m²" if population.startswith('sale') else "DA/m²/mois")
        ax.tick_params(axis="x", labelrotation=20)
    save(fig, folder, "comparaisons.png")

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, name, label in zip(axes, ["sale_per_m2", "rent_monthly"], ["Ventes (toutes annonces)", "Locations (toutes annonces)"]):
        frame, _ = groups[name]
        counts = frame.wilaya_name.fillna("Non identifié").value_counts()
        counts.sort_values().plot.barh(ax=ax, color=COLOR)
        ax.set(title=label, xlabel="Nombre d'annonces")
    save(fig, folder, "couverture.png")

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, name, label in zip(axes, ["sale_total", "rent_monthly"], ["Prix total de vente (DA)", "Loyer mensuel (DA)"]):
        frame, metric = groups[name]
        pairs = frame[["surface_m2", metric, "extreme_price_screen"]].dropna(subset=["surface_m2", metric])
        ax.scatter(pairs.surface_m2, pairs[metric], c=np.where(pairs.extreme_price_screen.eq(1), "#b45b30", COLOR), s=45)
        model = fit(frame, metric)
        if model:
            grid = np.geomspace(pairs.surface_m2.min(), pairs.surface_m2.max(), 100)
            ax.plot(grid, np.exp(model["log_intercept"]) * grid ** model["log_slope"], color="#555555", linestyle="--")
        ax.set(xscale="log", yscale="log", xlabel="Superficie (m²)", ylabel=label, title=f"n={len(pairs)} · ajustement log-log descriptif")
    save(fig, folder, "regressions.png")

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, name, title in zip(axes, ["sale_per_m2", "rent_monthly"], ["Vente", "Location"]):
        data = pd.DataFrame(correlation_results[name]["spearman"])
        image = ax.imshow(data, cmap="RdBu_r", vmin=-1, vmax=1)
        ax.set(xticks=range(len(data.columns)), yticks=range(len(data.index)), xticklabels=data.columns, yticklabels=data.index, title=title)
        ax.tick_params(axis="x", labelrotation=35)
        for y in range(len(data.index)):
            for x in range(len(data.columns)):
                value = data.iloc[y, x]
                if pd.notna(value):
                    ax.text(x, y, f"{value:.2f}", ha="center", va="center", fontsize=8)
        fig.colorbar(image, ax=ax, shrink=.75)
    save(fig, folder, "correlations.png")
