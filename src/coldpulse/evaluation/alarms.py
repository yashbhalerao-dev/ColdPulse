"""Threshold-alarm evaluation of forecasts (EXPERIMENTAL thresholds; no safety meaning).

Alarm rule at origin t and horizon h: the origin is currently at or below the threshold (T(t) <= thr) and the model
forecasts T(t+h) > thr. Truth: the observed T(t+h) > thr. Event: an up-crossing in the observed series that stays above
the threshold for at least `min_event_min` minutes. Persistence cannot alarm by construction (it forecasts T(t) <= thr);
`linear_trend` (T + dT_5m/5 * h) is a naive extrapolation baseline.
Only thresholds with genuine up-crossings in the evaluated period are meaningful; counts are always reported.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def crossing_events(T: pd.Series, thr: float, min_event_min: float = 5.0, step_min: float = 1.0) -> pd.DataFrame:
    """Up-crossings: first minute above thr after a minute at/below thr, lasting >= min_event_min of consecutive observed minutes."""
    above = (T > thr).where(T.notna())
    prev = above.shift(1)
    start_mask = (above == True) & (prev == False)  # noqa: E712
    rows = []
    for s in T.index[start_mask.fillna(False).to_numpy()]:
        run = above.loc[s:]
        stop = (run != True).to_numpy()  # noqa: E712
        n = int(stop.argmax()) if stop.any() else len(run)
        if n * step_min >= min_event_min:
            rows.append({"start": s, "end": run.index[n - 1], "duration_min": n * step_min})
    return pd.DataFrame(rows, columns=["start", "end", "duration_min"])


def alarm_evaluation(df: pd.DataFrame, pred: pd.Series, h: int, thr: float, split: str = "test",
                     merge_gap_min: int = 5, min_event_min: float = 5.0, step_min: float = 1.0) -> dict:
    sub = df[df["split"] == split]
    events = crossing_events(sub["T"], thr, min_event_min, step_min)
    p = pred.loc[sub.index]
    y = sub[f"y_{h}m"]
    cand = sub["T"].notna() & (sub["T"] <= thr) & y.notna() & p.notna()
    truth, alarm = (y > thr) & cand, (p > thr) & cand
    tp, fp = int((alarm & truth).sum()), int((alarm & ~truth).sum())
    fn, tn = int((~alarm & truth & cand).sum()), int((~alarm & ~truth & cand).sum())
    prec = tp / (tp + fp) if tp + fp else np.nan
    rec = tp / (tp + fn) if tp + fn else np.nan
    f1 = 2 * prec * rec / (prec + rec) if tp and prec == prec and rec == rec else (0.0 if tp + fp + fn else np.nan)
    # alarm episodes (merge consecutive alarm origins), false episode = none of its origins had a true exceedance at t+h
    a_idx = sub.index[alarm.to_numpy()]
    episodes, cur = [], []
    for t in a_idx:
        if cur and (t - cur[-1]) <= pd.Timedelta(minutes=merge_gap_min):
            cur.append(t)
        else:
            if cur:
                episodes.append(cur)
            cur = [t]
    if cur:
        episodes.append(cur)
    false_eps = sum(1 for e in episodes if not truth.loc[e].any())
    days = max((sub.index[-1] - sub.index[0]) / pd.Timedelta(days=1), 1e-9)
    detected, leads = 0, []
    for s in events["start"]:
        win = a_idx[(a_idx >= s - pd.Timedelta(minutes=h)) & (a_idx < s)]
        if len(win):
            detected += 1
            leads.append((s - win.min()) / pd.Timedelta(minutes=1))
    return {"threshold_c": thr, "horizon_min": h, "n_events": int(len(events)), "events_detected": detected,
            "event_recall": detected / len(events) if len(events) else np.nan,
            "median_lead_min": float(np.median(leads)) if leads else np.nan,
            "origins_eval": int(cand.sum()), "origin_positives": int(truth.sum()), "TP": tp, "FP": fp, "FN": fn, "TN": tn,
            "precision": prec, "recall": rec, "F1": f1, "alarm_episodes": len(episodes), "false_alarm_episodes": false_eps,
            "false_alarm_episodes_per_day": false_eps / days}
