"""Forecast evaluation shared by all model versions.

Fairness rule: for every (split, slice, horizon) all models are scored on exactly the same rows
(the intersection of rows where the truth and every model's prediction exist).
Slices: 'all', 'disturbance' (origin inside a logged door-open interval or within the post window),
'quiet' (the rest), 'in_room'/'out_of_room' (data-inferred regime of a movable sensor; empty slices are skipped). Disturbance is an EXPERIMENTAL label (see docs/TECHNICAL_DECISIONS.md).
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def point_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    y_true, y_pred = np.asarray(y_true, float), np.asarray(y_pred, float)
    n = len(y_true)
    if n == 0:
        return {"n": 0, "MAE": np.nan, "RMSE": np.nan, "R2": np.nan, "bias": np.nan}
    err = y_pred - y_true
    ss_tot = float(((y_true - y_true.mean()) ** 2).sum())
    r2 = float(1 - (err ** 2).sum() / ss_tot) if ss_tot > 0 else np.nan
    return {"n": n, "MAE": float(np.abs(err).mean()), "RMSE": float(np.sqrt((err ** 2).mean())), "R2": r2, "bias": float(err.mean())}


def slice_mask(df: pd.DataFrame, name: str) -> pd.Series:
    if name == "all":
        return pd.Series(True, index=df.index)
    if name in ("in_room", "out_of_room"):
        if "lbl_out_of_room_inferred" not in df:
            raise KeyError("lbl_out_of_room_inferred missing")
        flag = df["lbl_out_of_room_inferred"].astype(bool)
        return flag if name == "out_of_room" else ~flag
    if "lbl_disturbance" not in df:
        raise KeyError("lbl_disturbance missing; build the dataset with the action log")
    return df["lbl_disturbance"].astype(bool) if name == "disturbance" else ~df["lbl_disturbance"].astype(bool)


def evaluate_predictions(df: pd.DataFrame, preds: dict[str, pd.DataFrame], horizons_min: list[int],
                         splits: tuple[str, ...] = ("val", "test"),
                         slices: tuple[str, ...] = ("all", "disturbance", "quiet", "in_room", "out_of_room")) -> pd.DataFrame:
    """preds[model] has columns 'pred_{h}m' on df's index. Returns a tidy table of metrics."""
    rows = []
    for split in splits:
        in_split = df["split"] == split
        for sl in slices:
            try:
                sm = slice_mask(df, sl)
            except KeyError:          # label column not present in this dataset -> slice not applicable
                continue
            for h in horizons_min:
                y = df[f"y_{h}m"]
                ok = in_split & sm & y.notna()
                for p in preds.values():
                    ok &= p[f"pred_{h}m"].notna()
                if not ok.any():
                    continue
                for name, p in preds.items():
                    m = point_metrics(y[ok].to_numpy(), p.loc[ok, f"pred_{h}m"].to_numpy())
                    rows.append({"model": name, "split": split, "slice": sl, "horizon_min": h, **m})
    out = pd.DataFrame(rows)
    if not out.empty and "persistence" in out["model"].values:
        base = out[out["model"] == "persistence"].set_index(["split", "slice", "horizon_min"])["MAE"]
        key = list(zip(out["split"], out["slice"], out["horizon_min"]))
        b = np.array([base.get(k, np.nan) for k in key])
        out["MAE_skill_vs_persistence"] = 1 - out["MAE"].to_numpy() / b
    return out
