"""Export static, French-labelled figures for the report and future UI."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd

from .regression import fit

COLOR = "#176b72"
EXTREME_COLOR = "#b45b30"


def save(fig, folder, name):
    fig.tight_layout()
    fig.savefig(folder / name, dpi=140, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def charts(groups, correlation_results, folder):
    folder.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    for ax, name, label in zip(axes.flat, ["supplied_unknown_basis", "real_estate_raw", "sale_total", "rent_monthly"], ["CSV logements — DZD, base inconnue", "CSV immobilier — unité brute", "Vente — prix total (DA)", "Location — DA/mois"]):
        frame, metric = groups[name]
        values = frame[metric].dropna()
        ax.hist(np.log10(values), bins=min(30, len(values)), color=COLOR, edgecolor="white")
        ax.set(title=f"{label} · n={len(values)}", xlabel="log₁₀ du montant source", ylabel="Effectif")
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    save(fig, folder, "histogrammes.png")

    fig, axes = plt.subplots(2, 2, figsize=(11, 8))
    for ax, population, dimension in zip(axes.flat, ["supplied_unknown_basis", "supplied_unknown_basis", "real_estate_raw", "real_estate_raw"], ["wilaya_name", "type_code", "wilaya_name", "type_code"]):
        frame, metric = groups[population]
        labels, values = [], []
        for label, group in frame.dropna(subset=[metric]).groupby(dimension, dropna=False):
            labels.append(f"{label}\n(n={len(group)})")
            values.append(group[metric].to_numpy())
        ax.boxplot(values, tick_labels=labels, patch_artist=True, boxprops={"facecolor": "#a9d3d2"})
        # With one observation there is no meaningful box. Plot the actual point, including singletons.
        for position, observations in enumerate(values, start=1):
            ax.scatter(np.full(len(observations), position), observations, s=19, color=COLOR, alpha=.8, zorder=3)
        ax.set_yscale("log")
        ax.set(title=f"{'Vente' if population.startswith('sale') else 'Location'} — {'wilaya' if dimension == 'wilaya_name' else 'type'}", ylabel="DA/m²" if population.startswith('sale') else "DA/m²/mois")
        ax.tick_params(axis="x", labelrotation=20)
    save(fig, folder, "comparaisons.png")

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, name, label in zip(axes, ["supplied_unknown_basis", "real_estate_raw"], ["CSV logements (codes provisoires)", "CSV immobilier (communes appariées)"]):
        frame, _ = groups[name]
        counts = frame.wilaya_name.fillna("Non identifié").value_counts()
        counts.sort_values().plot.barh(ax=ax, color=COLOR)
        ax.set(title=label, xlabel="Nombre d'annonces", ylabel="Wilaya")
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    save(fig, folder, "couverture.png")

    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    for ax, residual_ax, name, label in zip(axes[0], axes[1], ["supplied_unknown_basis", "sale_total"], ["Montant CSV (DZD, base inconnue)", "Prix total de vente (DA)"]):
        frame, metric = groups[name]
        pairs = frame[["surface_m2", metric, "extreme_price_screen"]].dropna(subset=["surface_m2", metric])
        colors = np.where(pairs.extreme_price_screen.eq(1), EXTREME_COLOR, COLOR)
        for flag, color, legend in [(False, COLOR, "Prix affiché"), (True, EXTREME_COLOR, "Drapeau Phase 2 > 1 Md DA")]:
            selected = pairs[pairs.extreme_price_screen.eq(1).eq(flag)]
            if not selected.empty:
                ax.scatter(selected.surface_m2, selected[metric], color=color, s=45, label=legend)
        model = fit(frame, metric)
        if model:
            grid = np.geomspace(pairs.surface_m2.min(), pairs.surface_m2.max(), 100)
            ax.plot(grid, np.exp(model["log_intercept"]) * grid ** model["log_slope"], color="#555555", linestyle="--", label="Ajustement log-log")
            fitted = model["log_intercept"] + model["log_slope"] * np.log(pairs.surface_m2)
            residual_ax.scatter(fitted, np.log(pairs[metric]) - fitted, c=colors, s=38)
            residual_ax.axhline(0, color="#777777", linestyle="--", linewidth=1)
        ax.set(xscale="log", yscale="log", xlabel="Superficie (m²)", ylabel=label, title=f"n={len(pairs)} · ajustement log-log descriptif")
        ax.legend(fontsize=8, loc="best")
        residual_ax.set(title="Résidus de l'ajustement", xlabel="log(prix) ajusté", ylabel="Résidu en log(prix)")
    save(fig, folder, "regressions.png")

    fig, axes = plt.subplots(1, 2, figsize=(16, 8))
    labels = {"price_per_m2_dzd": "Prix (DA/m²)", "price_dzd": "Montant DZD", "raw_price": "Montant brut", "raw_area": "Surface brute", "surface_m2": "Superficie (m²)", "rooms": "Pièces"}
    for ax, name, title in zip(axes, ["supplied_unknown_basis", "real_estate_raw"], ["CSV logements", "CSV immobilier (brut)"]):
        data = pd.DataFrame(correlation_results[name]["spearman"])
        counts = pd.DataFrame(correlation_results[name]["pair_counts"]).reindex(index=data.index, columns=data.columns)
        cmap = matplotlib.colormaps["RdBu_r"].copy()
        cmap.set_bad("#e3e5e8")
        image = ax.imshow(data, cmap=cmap, vmin=-1, vmax=1)
        ax.set(xticks=range(len(data.columns)), yticks=range(len(data.index)), xticklabels=[labels.get(key, key) for key in data.columns], yticklabels=[labels.get(key, key) for key in data.index], title=title)
        ax.tick_params(axis="x", labelrotation=35)
        for y in range(len(data.index)):
            for x in range(len(data.columns)):
                value = data.iloc[y, x]
                label = f"{value:.2f}" if pd.notna(value) else "—"
                text_color = "white" if pd.notna(value) and abs(value) > .65 else "black"
                ax.text(x, y, f"{label}\nn={counts.iloc[y, x]}", ha="center", va="center", fontsize=8, color=text_color)
        fig.colorbar(image, ax=ax, shrink=.75)
    save(fig, folder, "correlations.png")
