"""Causal feature and target construction on a regular grid.

Every feature at origin t is a function of observations with timestamp <= t. Targets y_{h}m are the
observed target temperature at t + h and exist only for training/evaluation, never as inputs.
Column prefixes: y_ = targets, lbl_ = evaluation labels (not inputs), split = chronological split.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from coldpulse.preprocess.events import disturbance_label, event_features


@dataclass(frozen=True)
class FeatureSpec:
    step_s: int
    horizons_min: tuple[int, ...] = (5, 10, 15, 20, 30)
    lag_minutes: tuple[int, ...] = (1, 2, 3, 5, 10, 15, 30)
    roll_minutes: tuple[int, ...] = (5, 15, 30)
    ref_diff_minutes: tuple[int, ...] = (5, 15)
    use_events: bool = True
    event_window_min: int = 60
    event_cap_min: int = 1440
    disturbance_post_min: int = 15
    regime_delta_c: float = 5.0
    regime_window_min: int = 10


def steps(minutes: float, step_s: int) -> int:
    n = minutes * 60.0 / step_s
    if n < 1 - 1e-9:
        raise ValueError(f"{minutes} min is shorter than one {step_s}s step")
    return int(round(n))


def build_features(target: pd.DataFrame, refs: dict[str, pd.DataFrame], events: pd.DataFrame | None,
                   spec: FeatureSpec) -> pd.DataFrame:
    idx = target.index
    T, H = target["temperature"], target["humidity"]
    cols: dict[str, pd.Series] = {"T": T, "H": H}
    for m in spec.lag_minutes:
        n = steps(m, spec.step_s)
        cols[f"T_lag_{m}m"] = T.shift(n)
        cols[f"dT_{m}m"] = T - T.shift(n)
    for w in spec.roll_minutes:
        n = steps(w, spec.step_s)
        roll = T.rolling(n, min_periods=max(1, n // 2))
        cols[f"T_rmean_{w}m"], cols[f"T_rstd_{w}m"] = roll.mean(), roll.std()
        cols[f"T_rmin_{w}m"], cols[f"T_rmax_{w}m"] = roll.min(), roll.max()
    cols["dH_5m"] = H - H.shift(steps(5, spec.step_s))
    if refs:
        R = pd.concat({sid: f["temperature"] for sid, f in refs.items()}, axis=1)
        for sid in R.columns:
            cols[f"R_{sid}"] = R[sid]
        Rmed = R.median(axis=1, skipna=True)
        cols["R_med"] = Rmed
        cols["T_minus_Rmed"] = T - Rmed
        for m in spec.ref_diff_minutes:
            cols[f"dRmed_{m}m"] = Rmed - Rmed.shift(steps(m, spec.step_s))
        # EVALUATION label, data-inferred and causal: warmer than the room reference by > delta for the whole last window.
        # Marks periods in which a movable sensor is presumably outside the cold room. Not a logged event, not a model input.
        n = steps(spec.regime_window_min, spec.step_s)
        regime = ((T - Rmed).rolling(n, min_periods=n).min() > spec.regime_delta_c).fillna(False)
    feats = pd.DataFrame(cols, index=idx)
    if spec.use_events and events is not None:
        feats = feats.join(event_features(idx, events, spec.event_window_min, spec.event_cap_min))
    for h in spec.horizons_min:
        feats[f"y_{h}m"] = T.shift(-steps(h, spec.step_s))
    if events is not None:
        feats["lbl_disturbance"] = disturbance_label(idx, events, spec.disturbance_post_min).to_numpy()
    if refs:
        feats["lbl_out_of_room_inferred"] = regime.to_numpy()
    feats.index.name = "t"
    return feats


def feature_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if not (c.startswith("y_") or c.startswith("lbl_") or c == "split")]
