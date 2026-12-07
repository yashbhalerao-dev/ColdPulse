"""Chronological train/validation/test split with a purge guard.

An origin t is kept in a split only if its whole window [t - lookback, t + horizon] lies inside that split's
time interval. Origins closer than that to a boundary are labelled 'purged' and never used. Consecutive splits
therefore share no feature or target information, and no random shuffling is ever used.
"""
from __future__ import annotations

import pandas as pd


def split_boundaries(t0: pd.Timestamp, t1: pd.Timestamp, train: float, val: float, test: float,
                     override: list[str] | None = None) -> tuple[pd.Timestamp, pd.Timestamp]:
    if override:
        b1, b2 = (pd.Timestamp(x) for x in override)
    else:
        total = train + val + test
        span = t1 - t0
        b1 = t0 + span * (train / total)
        b2 = t0 + span * ((train + val) / total)
    if not (t0 < b1 < b2 < t1):
        raise ValueError("Split boundaries must satisfy t0 < b1 < b2 < t1")
    return b1, b2


def assign_splits(index: pd.DatetimeIndex, b1: pd.Timestamp, b2: pd.Timestamp, lookback_min: int, horizon_min: int) -> pd.Series:
    back, ahead = pd.Timedelta(minutes=lookback_min), pd.Timedelta(minutes=horizon_min)
    lab = pd.Series("purged", index=index, name="split", dtype="object")
    lab[index + ahead <= b1] = "train"
    lab[(index - back >= b1) & (index + ahead <= b2)] = "val"
    lab[index - back >= b2] = "test"
    return lab
