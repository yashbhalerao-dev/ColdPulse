"""Rolling-origin (expanding-window) evaluation by calendar day, with fixed hyper-parameters.

For each fold day D: train on origins whose window ends before D (purge: t + 30 min <= D), test on origins of day D whose lookback
starts inside D. Physics parameters are re-fitted on the fold's training rows. No validation-based tuning inside folds
(hyper-parameters fixed from v0.4: depth 3, absolute error, 500 trees, learning rate 0.05), so folds are comparable and cheap.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import xgboost as xgb

from coldpulse.evaluation.metrics import evaluate_predictions
from coldpulse.models.featuresets import select_features
from coldpulse.physics.fit import DOOR_VARIANT, fit_physics, predict_physics

FIXED = dict(n_estimators=500, learning_rate=0.05, max_depth=3, objective="reg:absoluteerror", subsample=0.8, colsample_bytree=0.8,
             min_child_weight=10, reg_lambda=1.0, tree_method="hist", n_jobs=1, random_state=0)


def fold_labels(index: pd.DatetimeIndex, day: pd.Timestamp, lookback_min: int, horizon_min: int) -> pd.Series:
    start, end = day, day + pd.Timedelta(days=1)
    lab = pd.Series("unused", index=index, dtype="object")
    lab[index + pd.Timedelta(minutes=horizon_min) <= start] = "train"
    lab[(index - pd.Timedelta(minutes=lookback_min) >= start) & (index + pd.Timedelta(minutes=horizon_min) <= end)] = "test"
    return lab


def run_fold(df: pd.DataFrame, day: pd.Timestamp, horizons: list[int], lookback_min: int = 30) -> pd.DataFrame:
    d = df.copy()
    d["split"] = fold_labels(d.index, day, lookback_min, max(horizons)).to_numpy()
    train = d[d["split"] == "train"]
    tr_col = "R_med"
    p_plain = fit_physics(train, horizons, tr_col, "tau")
    p_door = fit_physics(train, horizons, tr_col, DOOR_VARIANT)
    bases = {"persistence": pd.DataFrame({f"pred_{h}m": d["T"] for h in horizons}),
             "physics_newton": predict_physics(d, p_plain, horizons), "physics_door": predict_physics(d, p_door, horizons)}
    cols = select_features(d, "full")
    preds = {"persistence": bases["persistence"], "physics_door": bases["physics_door"]}
    for name, base_key in (("xgb_delta", "persistence"), ("pgrl_newton", "physics_newton"), ("pgrl_door", "physics_door")):
        out = {}
        for h in horizons:
            base = bases[base_key][f"pred_{h}m"]
            X = d[cols].copy()
            X["base_minus_T"] = base - d["T"]
            y = d[f"y_{h}m"] - base
            ok = y.notna() & d["T"].notna() & base.notna()
            tr = ok & (d["split"] == "train")
            m = xgb.XGBRegressor(**FIXED)
            m.fit(X[tr], y[tr].to_numpy())
            res = pd.Series(np.nan, index=d.index)
            use = d["T"].notna() & base.notna() & (d["split"] == "test")
            res[use] = m.predict(X[use])
            out[f"pred_{h}m"] = base + res
        preds[name] = pd.DataFrame(out, index=d.index)
    ev = evaluate_predictions(d, preds, horizons, splits=("test",), slices=("all", "disturbance"))
    n_doors = int(((d["door_open"].diff() == 1) & (d["split"] == "test")).sum())
    return ev.assign(fold=str(day.date()), n_train=int(len(train)), door_openings_in_test=n_doors)
