import numpy as np
import pandas as pd
import pytest

from coldpulse.evaluation.alarms import alarm_evaluation, crossing_events
from coldpulse.evaluation.bootstrap import block_bootstrap_diff, compare_models
from coldpulse.evaluation.rolling import fold_labels


def test_bootstrap_detects_a_real_difference_and_not_a_null_one():
    idx = pd.date_range("2024-09-02", periods=3000, freq="1min")
    rng = np.random.default_rng(0)
    base = rng.exponential(0.3, 3000)
    better = block_bootstrap_diff(base * 0.7, base, idx, n_boot=1000)           # candidate uniformly 30 % smaller
    assert better["mean_diff"] < 0 and better["ci_high"] < 0 and better["p_candidate_better"] > 0.99
    null = block_bootstrap_diff(base, base + rng.normal(0, 0.01, 3000), idx, n_boot=1000)
    assert null["ci_low"] < 0 < null["ci_high"] or abs(null["mean_diff"]) < 0.01


def test_bootstrap_uses_blocks_not_rows():
    idx = pd.date_range("2024-09-02", periods=600, freq="1min")
    d = np.repeat([1.0, -1.0, 1.0, -1.0, 1.0], 120)               # five 2-hour blocks of constant sign
    r = block_bootstrap_diff(d, np.zeros(600), idx, block_min=120, n_boot=2000)
    assert r["n_blocks"] == 5 and r["ci_low"] < 0 < r["ci_high"]   # row-wise resampling would claim certainty
    assert block_bootstrap_diff(np.array([]), np.array([]), pd.DatetimeIndex([]))["n"] == 0


def test_compare_models_uses_identical_rows():
    idx = pd.date_range("2024-09-02", periods=500, freq="1min")
    df = pd.DataFrame({"y_5m": 1.0, "split": "test", "lbl_disturbance": False}, index=idx)
    a = pd.DataFrame({"pred_5m": 1.5}, index=idx)
    b = pd.DataFrame({"pred_5m": np.where(np.arange(500) < 100, np.nan, 2.0)}, index=idx)
    out = compare_models(df, {"a": a, "b": b}, [("a", "b")], [5], slices=("all",), n_boot=200)
    assert out["n"].iloc[0] == 400 and out["mean_diff"].iloc[0] == pytest.approx(-0.5)


def test_crossing_events_min_duration_and_nan():
    idx = pd.date_range("2024-09-02", periods=60, freq="1min")
    T = pd.Series(7.0, index=idx)
    T.iloc[10:13] = 9.0            # 3 min above: too short
    T.iloc[20:30] = 9.0            # 10 min: event
    T.iloc[40:46] = np.nan
    T.iloc[46:52] = 9.0            # starts after NaN (previous not known to be below) -> not an up-crossing
    ev = crossing_events(T, 8.0, 5)
    assert list(ev["start"]) == [idx[20]] and ev["duration_min"].iloc[0] == 10


def test_alarm_evaluation_counts_lead_and_false_alarms():
    idx = pd.date_range("2024-09-02", periods=200, freq="1min")
    T = pd.Series(7.0, index=idx)
    T.iloc[100:120] = 9.0                                   # one true event starting at minute 100
    df = pd.DataFrame({"T": T, "split": "test"}, index=idx)
    df["y_15m"] = T.shift(-15)
    pred = pd.Series(7.0, index=idx)
    pred.iloc[88:100] = 9.0                                 # alarms 12..1 min before the event (target t+15 inside the event)
    pred.iloc[30:33] = 9.0                                  # a false alarm episode
    r = alarm_evaluation(df, pred, 15, 8.0)
    assert r["n_events"] == 1 and r["events_detected"] == 1 and r["median_lead_min"] == 12
    assert r["alarm_episodes"] == 2 and r["false_alarm_episodes"] == 1 and r["TP"] > 0 and r["FP"] >= 3
    none = alarm_evaluation(df, pd.Series(7.0, index=idx), 15, 8.0)           # persistence-like: never alarms
    assert none["events_detected"] == 0 and none["TP"] == 0


def test_fold_labels_respect_purge_and_order():
    idx = pd.date_range("2024-09-02", periods=6000, freq="1min")
    day = pd.Timestamp("2024-09-04")
    lab = fold_labels(idx, day, 30, 30)
    tr, te = idx[lab == "train"], idx[lab == "test"]
    assert tr.max() + pd.Timedelta(minutes=30) <= day <= te.min() - pd.Timedelta(minutes=30)
    assert te.max() + pd.Timedelta(minutes=30) <= day + pd.Timedelta(days=1)
