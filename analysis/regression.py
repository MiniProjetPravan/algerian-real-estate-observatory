"""Descriptive log-log fits for positive prices and surfaces."""

import numpy as np
from scipy.stats import linregress


def fit(frame, price):
    pairs = frame[["surface_m2", price]].dropna()
    pairs = pairs[(pairs > 0).all(axis=1)]
    if len(pairs) < 3 or pairs.surface_m2.nunique() < 2:
        return None
    result = linregress(np.log(pairs.surface_m2), np.log(pairs[price]))
    # Sparse heterogeneous groups do not justify model-based significance or confidence intervals.
    return {"n": len(pairs), "log_intercept": result.intercept, "log_slope": result.slope, "r_squared": result.rvalue ** 2}
