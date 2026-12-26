"""Descriptive log-log fits for positive prices and surfaces."""

import numpy as np
from scipy.stats import linregress


def fit(frame, price):
    pairs = frame[["surface_m2", price]].dropna()
    pairs = pairs[(pairs > 0).all(axis=1)]
    if len(pairs) < 3 or pairs.surface_m2.nunique() < 2:
        return None
    x = np.log(pairs.surface_m2.to_numpy())
    y = np.log(pairs[price].to_numpy())
    result = linregress(x, y)
    residuals = y - (result.intercept + result.slope * x)
    centered = x - x.mean()
    leverage = 1 / len(x) + centered ** 2 / np.sum(centered ** 2)
    # Closed-form leave-one-out slopes avoid repeatedly fitting thousands of rows.
    n = len(x)-1
    xx = np.sum(x*x)-x*x-(np.sum(x)-x)**2/n
    xy = np.sum(x*y)-x*y-(np.sum(x)-x)*(np.sum(y)-y)/n
    leave_one_out = (xy[xx>1e-12]/xx[xx>1e-12]).tolist()
    # Sparse heterogeneous groups do not justify model-based significance or confidence intervals.
    return {"n": len(pairs), "log_intercept": result.intercept, "log_slope": result.slope, "r_squared": result.rvalue ** 2,
            "residual_df": len(x) - 2, "residual_std_error_log": np.sqrt(np.sum(residuals ** 2) / (len(x) - 2)),
            "max_leverage": float(leverage.max()), "leave_one_out_n": len(leave_one_out),
            "leave_one_out_slope_min": min(leave_one_out) if leave_one_out else None,
            "leave_one_out_slope_max": max(leave_one_out) if leave_one_out else None,
            "slope_confidence_interval_95": None}
