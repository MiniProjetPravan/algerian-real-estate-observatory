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
    leave_one_out = []
    for i in range(len(x)):
        remaining_x, remaining_y = np.delete(x, i), np.delete(y, i)
        if np.ptp(remaining_x) > 0:
            leave_one_out.append(linregress(remaining_x, remaining_y).slope)
    # Sparse heterogeneous groups do not justify model-based significance or confidence intervals.
    return {"n": len(pairs), "log_intercept": result.intercept, "log_slope": result.slope, "r_squared": result.rvalue ** 2,
            "residual_df": len(x) - 2, "residual_std_error_log": np.sqrt(np.sum(residuals ** 2) / (len(x) - 2)),
            "max_leverage": float(leverage.max()), "leave_one_out_n": len(leave_one_out),
            "leave_one_out_slope_min": min(leave_one_out) if leave_one_out else None,
            "leave_one_out_slope_max": max(leave_one_out) if leave_one_out else None,
            "slope_confidence_interval_95": None}
