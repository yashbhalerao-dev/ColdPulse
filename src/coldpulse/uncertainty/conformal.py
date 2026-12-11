"""Split-conformal prediction intervals for a point forecaster (v2.0 item 2, experimental).

The interval half-width is a finite-sample quantile of absolute residuals on the VALIDATION split only; the
test split is used once, to measure coverage. Because residuals of a time series are dependent and door
disturbances are rare, coverage is NOT guaranteed: it is measured and reported per slice, never assumed.
"""
import numpy as np
import pandas as pd


def conformal_halfwidth(residuals: np.ndarray, alpha: float = 0.1) -> float:
    """ceil((n+1)(1-alpha))-th smallest absolute residual (split-conformal quantile)."""
    r = np.sort(np.abs(np.asarray(residuals, float)))
    r = r[~np.isnan(r)]
    if len(r) == 0:
        raise ValueError("No calibration residuals.")
    k = int(np.ceil((len(r) + 1) * (1 - alpha)))
    return float(r[min(k, len(r)) - 1])


def evaluate_intervals(data: pd.DataFrame, preds: pd.DataFrame, model: str, horizons, alpha: float = 0.1) -> pd.DataFrame:
    """Calibrate on split=='val', score on split=='test'. Rows: horizon, slice, n, halfwidth, coverage, mean_width."""
    out = []
    for h in horizons:
        y, p = data[f"y_{h}m"], preds[f"{model}__pred_{h}m"].reindex(data.index)
        ok = y.notna() & p.notna()
        cal, test = ok & (data["split"] == "val"), ok & (data["split"] == "test")
        hw = conformal_halfwidth((y - p)[cal].to_numpy(), alpha)
        dist = data["lbl_disturbance"].astype(bool)
        for name, mask in (("all", test), ("quiet", test & ~dist), ("disturbance", test & dist)):
            if mask.sum() == 0:
                continue
            cover = ((y - p).abs() <= hw)[mask].mean()
            out.append({"horizon_min": h, "slice": name, "n": int(mask.sum()), "nominal": 1 - alpha,
                        "halfwidth": hw, "coverage": float(cover), "mean_width": 2 * hw})
    return pd.DataFrame(out)
