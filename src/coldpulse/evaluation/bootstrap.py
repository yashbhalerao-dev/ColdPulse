"""Paired block bootstrap for forecast-error differences.

Forecast errors of neighbouring origins are strongly autocorrelated, so rows are resampled in contiguous time blocks
(default 120 min), never individually. The statistic is MAE(candidate) - MAE(reference) on identical rows;
a negative value means the candidate is better. The CI is the percentile interval of the bootstrap distribution.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from coldpulse.evaluation.metrics import slice_mask


def block_bootstrap_diff(err_a: np.ndarray, err_b: np.ndarray, index: pd.DatetimeIndex, block_min: int = 120,
                         n_boot: int = 2000, seed: int = 0, alpha: float = 0.05) -> dict:
    d = np.asarray(err_a, float) - np.asarray(err_b, float)
    n = len(d)
    if n == 0:
        return {"n": 0, "n_blocks": 0, "mean_diff": np.nan, "ci_low": np.nan, "ci_high": np.nan, "p_candidate_better": np.nan}
    block = ((index - index[0]) // pd.Timedelta(minutes=block_min)).to_numpy()
    codes, _ = pd.factorize(block)
    nb = codes.max() + 1
    sums = np.bincount(codes, weights=d, minlength=nb)
    counts = np.bincount(codes, minlength=nb).astype(float)
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, nb, size=(n_boot, nb))
    boot = sums[pick].sum(axis=1) / counts[pick].sum(axis=1)
    lo, hi = np.quantile(boot, [alpha / 2, 1 - alpha / 2])
    return {"n": n, "n_blocks": int(nb), "mean_diff": float(d.mean()), "ci_low": float(lo), "ci_high": float(hi),
            "p_candidate_better": float((boot < 0).mean())}


def compare_models(df: pd.DataFrame, preds: dict[str, pd.DataFrame], pairs: list[tuple[str, str]], horizons: list[int],
                   slices: tuple[str, ...] = ("all", "disturbance"), split: str = "test", **kw) -> pd.DataFrame:
    rows = []
    for sl in slices:
        try:
            sm = slice_mask(df, sl)
        except KeyError:
            continue
        for h in horizons:
            y = df[f"y_{h}m"]
            for cand, ref in pairs:
                ok = (df["split"] == split) & sm & y.notna() & preds[cand][f"pred_{h}m"].notna() & preds[ref][f"pred_{h}m"].notna()
                if not ok.any():
                    continue
                ea = (preds[cand].loc[ok, f"pred_{h}m"] - y[ok]).abs().to_numpy()
                eb = (preds[ref].loc[ok, f"pred_{h}m"] - y[ok]).abs().to_numpy()
                rows.append({"candidate": cand, "reference": ref, "slice": sl, "horizon_min": h,
                             "MAE_candidate": float(ea.mean()), "MAE_reference": float(eb.mean()),
                             **block_bootstrap_diff(ea, eb, df.index[ok], **kw)})
    return pd.DataFrame(rows)
