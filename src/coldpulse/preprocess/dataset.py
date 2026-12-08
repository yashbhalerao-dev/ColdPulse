"""Assemble a modelling dataset for one target / resolution and check it for leakage."""
from __future__ import annotations

import numpy as np
import pandas as pd

from coldpulse.preprocess.features import FeatureSpec, build_features, feature_columns
from coldpulse.preprocess.series import common_window, resample_observations
from coldpulse.preprocess.splits import assign_splits, split_boundaries


def spec_from_config(pp: dict, step_s: int, use_events: bool = True) -> FeatureSpec:
    return FeatureSpec(step_s=step_s, horizons_min=tuple(pp["horizons_min"]), lag_minutes=tuple(pp["lag_minutes"]),
                       roll_minutes=tuple(pp["roll_minutes"]), ref_diff_minutes=tuple(pp["ref_diff_minutes"]),
                       use_events=use_events, event_window_min=pp["event_window_min"],
                       event_cap_min=pp["event_cap_min"], disturbance_post_min=pp["disturbance_post_min"],
                       regime_delta_c=pp.get("regime", {}).get("delta_c", 5.0),
                       regime_window_min=pp.get("regime", {}).get("window_min", 10))


def build_dataset(obs: dict[str, pd.DataFrame], target: str, refs: list[str], events: pd.DataFrame | None,
                  pp: dict, step_s: int, agg: str, nominal_s: int = 5, use_events: bool = True) -> pd.DataFrame:
    """obs: cleaned raw observations per sensor (clean_observations). Returns features + targets + labels + split."""
    sensors = [target] + [r for r in refs if r != target]
    grids = common_window({s: resample_observations(obs[s], step_s, agg, pp["min_bin_coverage"], nominal_s)
                           for s in sensors}, step_s)
    spec = spec_from_config(pp, step_s, use_events)
    df = build_features(grids[target], {r: grids[r] for r in refs if r != target}, events, spec)
    sp = pp["split"]
    b1, b2 = split_boundaries(df.index[0], df.index[-1], sp["train"], sp["val"], sp["test"], sp.get("boundaries_override"))
    df["split"] = assign_splits(df.index, b1, b2, max(pp["lag_minutes"] + pp["roll_minutes"]), max(pp["horizons_min"])).to_numpy()
    df.attrs.update({"target": target, "refs": refs, "step_s": step_s, "agg": agg, "boundaries": (str(b1), str(b2))})
    return df


def summarize_dataset(df: pd.DataFrame, horizons_min: list[int]) -> pd.DataFrame:
    rows = []
    for split in ("train", "val", "test", "purged"):
        part = df[df["split"] == split]
        if part.empty:
            continue
        row = {"split": split, "origins": len(part), "first": part.index.min(), "last": part.index.max(),
               "origins_T_observed": int(part["T"].notna().sum())}
        if "lbl_disturbance" in part:
            row["origins_in_disturbance"] = int(part["lbl_disturbance"].sum())
        for h in horizons_min:
            row[f"valid_pairs_{h}m"] = int((part["T"].notna() & part[f"y_{h}m"].notna()).sum())
        rows.append(row)
    return pd.DataFrame(rows)


def leakage_check(build_fn, obs: dict[str, pd.DataFrame], cut: pd.Timestamp, atol: float = 0.0) -> dict:
    """Features at origins <= cut must not change when every observation after `cut` is removed.
    build_fn(obs) -> dataset. Targets (y_*), labels and split are excluded: they legitimately look ahead."""
    full = build_fn(obs)
    truncated_obs = {k: v[v["timestamp"] <= cut].reset_index(drop=True) for k, v in obs.items()}
    trunc = build_fn(truncated_obs)
    cols = [c for c in feature_columns(full) if c in trunc.columns]
    common = full.index.intersection(trunc.index)
    common = common[common <= cut]
    a, b = full.loc[common, cols], trunc.loc[common, cols]
    diff = ~np.isclose(a.to_numpy(dtype=float), b.to_numpy(dtype=float), atol=atol, equal_nan=True)
    bad_cols = [cols[i] for i in np.where(diff.any(axis=0))[0]]
    return {"cut": str(cut), "origins_compared": int(len(common)), "features_compared": len(cols),
            "features_that_changed": bad_cols, "passed": len(bad_cols) == 0 and len(common) > 0}
