"""Audit statistics for one sensor: completeness, sampling, gaps, segments, threshold crossings.

These functions only DESCRIBE the data. They make no modelling decisions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def valid_temperature_mask(df: pd.DataFrame, cfg: dict) -> pd.Series:
    lo, hi = cfg["physical_range"]["temperature_c"]
    return df["timestamp"].notna() & df["temperature"].between(lo, hi)


def _value_stats(values: pd.Series, lo: float, hi: float, prefix: str) -> dict:
    n_nan = int(values.isna().sum())
    in_range = values[values.between(lo, hi)]
    out = {
        f"{prefix}_nan": n_nan,
        f"{prefix}_out_of_range": int(len(values) - n_nan - len(in_range)),
        f"{prefix}_valid": int(len(in_range)),
    }
    if len(in_range):
        q = in_range.quantile([0.01, 0.05, 0.5, 0.95, 0.99])
        out.update({
            f"{prefix}_min": float(in_range.min()), f"{prefix}_p01": float(q[0.01]),
            f"{prefix}_p05": float(q[0.05]), f"{prefix}_median": float(q[0.5]),
            f"{prefix}_mean": float(in_range.mean()), f"{prefix}_p95": float(q[0.95]),
            f"{prefix}_p99": float(q[0.99]), f"{prefix}_max": float(in_range.max()),
            f"{prefix}_std": float(in_range.std()),
        })
    return out


def unique_sorted_times(ts: pd.Series) -> pd.Series:
    return ts.dropna().drop_duplicates().sort_values().reset_index(drop=True)


def find_gaps(ts: pd.Series, gap_threshold_s: float, nominal_s: float) -> pd.DataFrame:
    """Gaps between consecutive (unique, sorted) timestamps exceeding gap_threshold_s."""
    t = unique_sorted_times(ts)
    diffs = t.diff().dt.total_seconds()
    idx = diffs.index[diffs > gap_threshold_s]
    rows = [{"gap_start": t[i - 1], "gap_end": t[i], "duration_s": float(diffs[i]),
             "approx_missing_samples": int(round(diffs[i] / nominal_s)) - 1} for i in idx]
    return pd.DataFrame(rows, columns=["gap_start", "gap_end", "duration_s", "approx_missing_samples"])


def sampling_stats(ts: pd.Series, nominal_s: float) -> dict:
    ts = ts.dropna()
    out = {"timestamp_out_of_order": int((ts.diff().dt.total_seconds() < 0).sum()),
           "timestamp_duplicates": int(ts.duplicated().sum())}
    t = unique_sorted_times(ts)
    d = t.diff().dt.total_seconds().dropna()
    if len(d):
        out.update({
            "interval_median_s": float(d.median()),
            "interval_p95_s": float(d.quantile(0.95)),
            "interval_max_s": float(d.max()),
            "interval_share_within_1s_of_nominal": float(((d - nominal_s).abs() <= 1.0).mean()),
        })
    return out


def longest_segment(ts: pd.Series, break_s: float) -> dict:
    """Longest run of consecutive valid samples with no step larger than break_s."""
    t = unique_sorted_times(ts)
    if t.empty:
        return {"n_segments": 0, "longest_segment_h": 0.0, "longest_segment_start": pd.NaT,
                "longest_segment_end": pd.NaT}
    d = t.diff().dt.total_seconds().fillna(0)
    seg_id = (d > break_s).cumsum()
    g = t.groupby(seg_id)
    starts, ends = g.min(), g.max()
    durations = (ends - starts).dt.total_seconds()
    best = durations.idxmax()
    return {"n_segments": int(len(starts)), "longest_segment_h": float(durations[best] / 3600.0),
            "longest_segment_start": starts[best], "longest_segment_end": ends[best]}


def sensor_summary(sensor: str, df: pd.DataFrame, cfg: dict) -> tuple[dict, pd.DataFrame]:
    """Return (flat summary dict, gaps DataFrame) for one sensor."""
    nominal = cfg["nominal_sampling_s"]
    t_lo, t_hi = cfg["physical_range"]["temperature_c"]
    h_lo, h_hi = cfg["physical_range"]["humidity_pct"]
    ts = df["timestamp"]
    valid = valid_temperature_mask(df, cfg)

    summary: dict = {"sensor": sensor, "rows": int(len(df))}
    if ts.notna().any():
        first, last = ts.min(), ts.max()
        span_s = (last - first).total_seconds()
        expected = span_s / nominal + 1
        summary.update({"first_timestamp": first, "last_timestamp": last, "span_h": span_s / 3600.0,
                        "expected_samples_at_nominal": int(round(expected)),
                        "coverage_fraction": float(valid.sum() / expected) if expected > 0 else np.nan})
    summary.update(_value_stats(df["temperature"], t_lo, t_hi, "temp"))
    summary.update(_value_stats(df["humidity"], h_lo, h_hi, "hum"))
    summary.update(sampling_stats(ts, nominal))
    gaps = find_gaps(ts, cfg["gap_threshold_s"], nominal)
    summary.update({"n_gaps": int(len(gaps)),
                    "total_gap_h": float(gaps["duration_s"].sum() / 3600.0) if len(gaps) else 0.0,
                    "longest_gap_s": float(gaps["duration_s"].max()) if len(gaps) else 0.0})
    summary.update(longest_segment(ts[valid], cfg["segment_break_s"]))
    return summary, gaps


def threshold_crossings(sensor: str, df: pd.DataFrame, threshold_c: float, cfg: dict) -> pd.DataFrame:
    """Upward-excursion events: runs of consecutive valid samples above threshold_c.

    Runs are split at data gaps (> segment_break_s) and kept only if they last at
    least min_crossing_duration_s. The threshold is EXPERIMENTAL; no safety meaning implied.
    """
    cols = ["sensor", "threshold_c", "start", "end", "duration_s", "peak_temp_c", "n_samples"]
    valid = valid_temperature_mask(df, cfg)
    d = df.loc[valid, ["timestamp", "temperature"]].drop_duplicates("timestamp").sort_values("timestamp")
    if d.empty:
        return pd.DataFrame(columns=cols)
    d = d.reset_index(drop=True)
    above = d["temperature"] > threshold_c
    gap_break = d["timestamp"].diff().dt.total_seconds().fillna(0) > cfg["segment_break_s"]
    run_id = ((above != above.shift()) | gap_break).cumsum()
    rows = []
    for _, run in d[above].groupby(run_id[above]):
        dur = (run["timestamp"].iloc[-1] - run["timestamp"].iloc[0]).total_seconds()
        if dur >= cfg["min_crossing_duration_s"]:
            rows.append({"sensor": sensor, "threshold_c": threshold_c, "start": run["timestamp"].iloc[0],
                         "end": run["timestamp"].iloc[-1], "duration_s": dur,
                         "peak_temp_c": float(run["temperature"].max()), "n_samples": int(len(run))})
    return pd.DataFrame(rows, columns=cols)


def target_candidates(summary: pd.DataFrame) -> pd.DataFrame:
    """Descriptive ranking table only. It does NOT select a target (that needs human review
    plus the placement mapping, which the logger files themselves do not contain)."""
    cols = ["sensor", "coverage_fraction", "longest_segment_h", "n_gaps", "total_gap_h",
            "temp_valid", "temp_std", "temp_median", "span_h"]
    present = [c for c in cols if c in summary.columns]
    return summary[present].sort_values("coverage_fraction", ascending=False).reset_index(drop=True)
