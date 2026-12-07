"""Data-quality checks: raw vs. preprocessed cross-check and imputation detection."""
from __future__ import annotations

import pandas as pd

from coldpulse.preprocess.series import clean_observations


def crosscheck_raw_vs_preprocessed(raw: dict[str, pd.DataFrame], pre: dict[str, pd.DataFrame], audit_cfg: dict) -> pd.DataFrame:
    """Does the authors' preprocessed file contain only readings that exist in the raw file?
    'pre_values_without_raw' > 0 would indicate values that are not raw observations (imputed or altered)."""
    rows = []
    for sid in sorted(set(raw) & set(pre)):
        r = clean_observations(raw[sid], audit_cfg).set_index("timestamp")
        p_all = pre[sid]
        p = p_all[p_all["temperature"].notna()].drop_duplicates("timestamp").set_index("timestamp")
        lo, hi = p_all["timestamp"].min(), p_all["timestamp"].max()
        r_win = r[(r.index >= lo) & (r.index <= hi)]
        both = r_win.join(p, how="inner", lsuffix="_raw", rsuffix="_pre")
        rows.append({
            "sensor": sid, "pre_rows": len(p_all), "pre_nan_rows": int(p_all["temperature"].isna().sum()),
            "raw_obs_in_pre_window": len(r_win), "pre_values_total": len(p),
            "pre_values_without_raw": int((~p.index.isin(r_win.index)).sum()),
            "raw_obs_dropped_in_pre": int((~r_win.index.isin(p.index)).sum()),
            "matched": len(both),
            "temp_equal": int((both["temperature_raw"] == both["temperature_pre"]).sum()),
            "temp_different": int((both["temperature_raw"] != both["temperature_pre"]).sum()),
            "hum_different": int((both["humidity_raw"].fillna(-1) != both["humidity_pre"].fillna(-1)).sum()),
        })
    return pd.DataFrame(rows)


def threshold_applicability(T: pd.Series, thresholds_c: list[float], min_duration_min: float = 5.0, step_s: int = 60) -> pd.DataFrame:
    """For each EXPERIMENTAL threshold: share of observed time above it and number of upward crossings
    (below -> above, staying above >= min_duration_min). A threshold that is always exceeded (or never) has no
    meaningful excursion events and cannot support event-level evaluation."""
    obs = T.dropna()
    rows = []
    for thr in thresholds_c:
        above = (T > thr).where(T.notna())
        prev_below = above.shift(1) == False  # noqa: E712
        starts = above[(above == True) & prev_below].index  # noqa: E712
        n_events = 0
        for s in starts:
            seg = above.loc[s:]
            run = seg.iloc[: (seg != True).to_numpy().argmax() if (seg != True).any() else len(seg)]  # noqa: E712
            if len(run) * step_s / 60 >= min_duration_min:
                n_events += 1
        rows.append({"threshold_c": thr, "share_of_time_above": float((obs > thr).mean()),
                     "upward_crossings": int(len(starts)), "events_min_duration": n_events})
    return pd.DataFrame(rows)
