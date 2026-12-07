"""Door/action-log features. All features at time t use only information available at t.

Observed structure of experiment_actions.csv (docs/RESEARCH_NOTES.md): door rows form contiguous state
intervals (98 of 99 consecutive same-day pairs chain End -> next Start). We therefore treat a 'Door opened'
row as the interval [Start, End) during which the door is open. At time t the door state is an observation
of the present, so comparing t with Start/End is not look-ahead; nothing that happens after t is used.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from coldpulse.audit.actions import load_action_events
from coldpulse.data.loader import read_table_generic

EVENT_FEATURES = ["door_open", "min_since_open_start", "min_since_door_closed", "n_open_starts_win",
                  "open_minutes_win", "n_product_moves_win"]


def load_events(path) -> pd.DataFrame:
    ev = load_action_events(read_table_generic(path))
    if ev is None:
        raise ValueError(f"{path}: unrecognised action-log layout (expected Date, Action, Start Time, End Time)")
    return ev.sort_values("start", kind="stable").reset_index(drop=True)


def door_open_intervals(events: pd.DataFrame) -> pd.DataFrame:
    return events[events["action"].str.lower() == "door opened"][["start", "end"]].reset_index(drop=True)


def _count_in_window(times_sorted: np.ndarray, t: np.ndarray, window: np.timedelta64) -> np.ndarray:
    hi = np.searchsorted(times_sorted, t, side="right")
    lo = np.searchsorted(times_sorted, t - window, side="right")
    return (hi - lo).astype(float)


def _open_time_upto(starts: np.ndarray, ends: np.ndarray, t: np.ndarray) -> np.ndarray:
    """Cumulative minutes the door has been open up to time t (only the part of each interval <= t)."""
    total = np.zeros(len(t))
    for s, e in zip(starts, ends):
        total += np.clip((np.minimum(t, e) - s) / np.timedelta64(1, "m"), 0, None)
    return total


def event_features(index: pd.DatetimeIndex, events: pd.DataFrame, window_min: int = 60, cap_min: int = 1440) -> pd.DataFrame:
    t = index.to_numpy()
    opens = door_open_intervals(events).sort_values("start")
    starts, ends = opens["start"].to_numpy(), opens["end"].to_numpy()
    out = pd.DataFrame(index=index)
    if len(starts):
        last = np.searchsorted(starts, t, side="right") - 1
        max_end_so_far = np.maximum.accumulate(ends)
        has = last >= 0
        out["door_open"] = (has & (t < max_end_so_far[np.clip(last, 0, None)])).astype(int)
        since_start = np.where(has, (t - starts[np.clip(last, 0, None)]) / np.timedelta64(1, "m"), cap_min)
        out["min_since_open_start"] = np.minimum(since_start, cap_min)
        ends_sorted = np.sort(ends)
        last_end = np.searchsorted(ends_sorted, t, side="right") - 1
        since_end = np.where(last_end >= 0, (t - ends_sorted[np.clip(last_end, 0, None)]) / np.timedelta64(1, "m"), cap_min)
        out["min_since_door_closed"] = np.minimum(since_end, cap_min)
        win = np.timedelta64(window_min, "m")
        out["n_open_starts_win"] = _count_in_window(starts, t, win)
        out["open_minutes_win"] = _open_time_upto(starts, ends, t) - _open_time_upto(starts, ends, t - win)
    else:
        for c in ("door_open", "min_since_open_start", "min_since_door_closed", "n_open_starts_win", "open_minutes_win"):
            out[c] = 0 if c == "door_open" else (cap_min if c.startswith("min_") else 0.0)
    prod = events[events["action"].str.lower().str.startswith("products")]["start"].sort_values().to_numpy()
    out["n_product_moves_win"] = _count_in_window(prod, t, np.timedelta64(window_min, "m")) if len(prod) else 0.0
    return out[EVENT_FEATURES]


def disturbance_label(index: pd.DatetimeIndex, events: pd.DataFrame, post_min: int = 15) -> pd.Series:
    """EXPERIMENTAL evaluation label: origin is inside a logged door-open interval or within post_min after it.
    Used to slice results ('disturbance period'), never as a model input."""
    t = index.to_numpy()
    flag = np.zeros(len(t), dtype=bool)
    for s, e in door_open_intervals(events).itertuples(index=False):
        flag |= (t >= s.to_datetime64()) & (t < (e + pd.Timedelta(minutes=post_min)).to_datetime64())
    return pd.Series(flag, index=index, name="lbl_disturbance")
