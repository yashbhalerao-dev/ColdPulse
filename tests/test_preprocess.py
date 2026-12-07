"""All data here is SYNTHETIC; it only exercises code paths and leakage properties."""
import numpy as np
import pandas as pd
import pytest

from coldpulse.audit.metrics import valid_temperature_mask  # noqa: F401
from coldpulse.config import load_audit_config
from coldpulse.preprocess.dataset import build_dataset, leakage_check, summarize_dataset
from coldpulse.preprocess.events import door_open_intervals, event_features
from coldpulse.preprocess.features import FeatureSpec, build_features, feature_columns, steps
from coldpulse.preprocess.investigate import deviation_segments
from coldpulse.preprocess.quality import crosscheck_raw_vs_preprocessed
from coldpulse.preprocess.series import clean_observations, common_window, resample_observations
from coldpulse.preprocess.splits import assign_splits, split_boundaries

CFG = load_audit_config()
PP = {"min_bin_coverage": 0.75, "horizons_min": [5, 10], "lag_minutes": [1, 5], "roll_minutes": [5],
      "ref_diff_minutes": [5], "event_window_min": 60, "event_cap_min": 1440, "disturbance_post_min": 15,
      "split": {"train": 0.6, "val": 0.2, "test": 0.2, "boundaries_override": None}}


def make_obs(n=20000, start="2024-09-02 10:00:00", seed=0, base=7.0, drop=None):
    rng = np.random.default_rng(seed)
    t = pd.date_range(start, periods=n, freq="5s")
    T = base + 2 * np.sin(np.arange(n) / 700) + rng.normal(0, 0.1, n)
    df = pd.DataFrame({"timestamp": t, "temperature": np.round(T, 1), "humidity": 80.0})
    if drop is not None:
        df = df.drop(index=drop).reset_index(drop=True)
    return df


def make_events():
    return pd.DataFrame({
        "action": ["Door opened", "Door closed", "Door opened", "Door closed", "Products in"],
        "start": pd.to_datetime(["2024-09-02 11:00", "2024-09-02 11:10", "2024-09-02 13:00", "2024-09-02 13:20", "2024-09-02 13:05"]),
        "end": pd.to_datetime(["2024-09-02 11:10", "2024-09-02 12:00", "2024-09-02 13:20", "2024-09-02 14:00", "2024-09-02 13:05"])})


# ---------- series ----------
def test_bins_are_right_labelled_and_use_only_past_readings():
    obs = make_obs(24)  # 2 minutes of 5 s data starting 10:00:00
    r = resample_observations(obs, 60, "mean", 0.75)
    # bin labelled 10:01:00 covers (10:00:00, 10:01:00] -> samples 10:00:05 ... 10:01:00
    expected = obs[(obs.timestamp > "2024-09-02 10:00:00") & (obs.timestamp <= "2024-09-02 10:01:00")]["temperature"].mean()
    assert r.loc["2024-09-02 10:01:00", "temperature"] == pytest.approx(expected)
    assert r.loc["2024-09-02 10:01:00", "n_obs"] == 12


def test_sparse_bin_becomes_nan_not_imputed():
    obs = make_obs(36)
    obs = obs[~((obs.timestamp > "2024-09-02 10:01:00") & (obs.timestamp <= "2024-09-02 10:01:50"))]  # 10 of 12 samples gone
    r = resample_observations(obs, 60, "mean", 0.75)
    assert np.isnan(r.loc["2024-09-02 10:02:00", "temperature"]) and r.loc["2024-09-02 10:02:00", "n_obs"] == 2


def test_median_vs_mean_and_bad_agg():
    obs = make_obs(12)
    obs.loc[3, "temperature"] = 40.0
    m, md = resample_observations(obs, 60, "mean"), resample_observations(obs, 60, "median")
    assert m["temperature"].iloc[-1] > md["temperature"].iloc[-1]
    with pytest.raises(ValueError):
        resample_observations(obs, 60, "mode")


def test_clean_observations_drops_invalid_and_duplicates():
    df = make_obs(6)
    df.loc[1, "temperature"] = np.nan
    df.loc[2, "temperature"] = 500.0
    df = pd.concat([df, df.iloc[[0]]], ignore_index=True)
    out = clean_observations(df, CFG)
    assert len(out) == 4 and out["timestamp"].is_monotonic_increasing  # NaN and out-of-range rows and the duplicate are removed


def test_common_window_trims_to_overlap():
    a = resample_observations(make_obs(2000, "2024-09-02 10:00:00"), 60)
    b = resample_observations(make_obs(2000, "2024-09-02 10:30:00"), 60)
    w = common_window({"a": a, "b": b}, 60)
    assert w["a"].index.equals(w["b"].index) and w["a"].index[0] >= pd.Timestamp("2024-09-02 10:30:00")


# ---------- events ----------
def test_event_features_basic_and_overlap_safe():
    idx = pd.date_range("2024-09-02 10:30", "2024-09-02 14:30", freq="1min")
    f = event_features(idx, make_events())
    assert f.loc["2024-09-02 11:05", "door_open"] == 1 and f.loc["2024-09-02 11:10", "door_open"] == 0
    assert f.loc["2024-09-02 11:05", "min_since_open_start"] == pytest.approx(5)
    assert f.loc["2024-09-02 11:30", "min_since_door_closed"] == pytest.approx(20)
    # window at 13:10 is (12:10, 13:10]: only the 13:00 opening started in it, open for 10 min so far
    assert f.loc["2024-09-02 13:10", "n_open_starts_win"] == 1
    assert f.loc["2024-09-02 13:10", "open_minutes_win"] == pytest.approx(10)
    # window at 11:30 is (10:30, 11:30]: the 11:00-11:10 opening
    assert f.loc["2024-09-02 11:30", "n_open_starts_win"] == 1 and f.loc["2024-09-02 11:30", "open_minutes_win"] == pytest.approx(10)
    assert f.loc["2024-09-02 13:30", "open_minutes_win"] == pytest.approx(20)
    assert f.loc["2024-09-02 10:30", "door_open"] == 0


def test_event_features_have_no_future_dependence():
    ev = make_events()
    idx = pd.date_range("2024-09-02 10:30", "2024-09-02 14:30", freq="1min")
    full = event_features(idx, ev)
    cut = pd.Timestamp("2024-09-02 13:10")
    ev_cut = ev[ev["start"] <= cut].copy()
    ev_cut.loc[ev_cut["end"] > cut, "end"] = pd.Timestamp("2030-01-01")  # at `cut` the closing time is still unknown
    part = event_features(idx[idx <= cut], ev_cut)
    pd.testing.assert_frame_equal(full[full.index <= cut], part)


# ---------- features / dataset ----------
def test_targets_are_shifted_future_values_and_features_not():
    spec = FeatureSpec(step_s=60, horizons_min=(5,), lag_minutes=(1, 5), roll_minutes=(5,), use_events=False)
    idx = pd.date_range("2024-09-02 10:00", periods=60, freq="1min")
    tgt = pd.DataFrame({"temperature": np.arange(60, dtype=float), "humidity": 50.0}, index=idx)
    f = build_features(tgt, {}, None, spec)
    assert f["y_5m"].iloc[10] == 15.0 and f["T_lag_5m"].iloc[10] == 5.0 and f["dT_1m"].iloc[10] == 1.0
    assert f["y_5m"].iloc[-5:].isna().all()
    assert "y_5m" not in feature_columns(f)


def test_steps_rejects_sub_step_lag():
    with pytest.raises(ValueError):
        steps(0.5, 60)


def _obs_set():
    return {"S7": clean_observations(make_obs(30000, seed=1), CFG), "S6": clean_observations(make_obs(30000, seed=2, base=6.5), CFG),
            "S8": clean_observations(make_obs(30000, seed=3, base=10.0), CFG)}


def test_dataset_has_no_future_dependence_at_1min_and_5s():
    obs, ev = _obs_set(), make_events()
    for step in (60, 5):
        fn = lambda o, s=step: build_dataset(o, "S7", ["S6", "S8"], ev, PP, s, "mean")
        cut = pd.Timestamp("2024-09-02 12:30:00")
        res = leakage_check(fn, obs, cut)
        assert res["passed"], res


def test_leakage_check_detects_a_deliberate_leak():
    obs, ev = _obs_set(), make_events()

    def leaky(o):
        df = build_dataset(o, "S7", ["S6", "S8"], ev, PP, 60, "mean")
        df["T_next_5m"] = df["T"].shift(-5)  # deliberately uses the future
        return df

    res = leakage_check(leaky, obs, pd.Timestamp("2024-09-02 12:30:00"))
    assert not res["passed"] and "T_next_5m" in res["features_that_changed"]


def test_summary_counts_valid_pairs():
    df = build_dataset(_obs_set(), "S7", ["S6", "S8"], make_events(), PP, 60, "mean")
    s = summarize_dataset(df, [5, 10])
    assert set(["train", "val", "test"]) <= set(s["split"]) and (s["valid_pairs_5m"] >= 0).all()


# ---------- splits ----------
def test_splits_are_chronological_and_windows_never_cross_boundaries():
    idx = pd.date_range("2024-09-02", periods=14000, freq="1min")
    b1, b2 = split_boundaries(idx[0], idx[-1], 0.6, 0.2, 0.2)
    lab = assign_splits(idx, b1, b2, lookback_min=30, horizon_min=30)
    tr, va, te = (idx[lab == s] for s in ("train", "val", "test"))
    assert tr.max() + pd.Timedelta(minutes=30) <= b1 <= va.min() - pd.Timedelta(minutes=30)
    assert va.max() + pd.Timedelta(minutes=30) <= b2 <= te.min() - pd.Timedelta(minutes=30)
    assert tr.max() < va.min() < va.max() < te.min()
    assert (lab == "purged").sum() > 0


def test_bad_boundaries_rejected():
    with pytest.raises(ValueError):
        split_boundaries(pd.Timestamp("2024-01-01"), pd.Timestamp("2024-01-02"), 0.6, 0.2, 0.2, ["2024-01-03", "2024-01-04"])


# ---------- quality / investigation ----------
def test_crosscheck_flags_values_not_in_raw():
    raw = {"S": make_obs(100)}
    pre = raw["S"].copy()
    pre.loc[10, "temperature"] = 30.0           # altered value
    extra = pd.DataFrame({"timestamp": [pre.timestamp.iloc[-1] + pd.Timedelta(seconds=5)], "temperature": [8.0], "humidity": [60.0]})
    pre = pd.concat([pre, extra], ignore_index=True)  # value with no raw counterpart (would be imputed/invented)
    pre.loc[20:25, "temperature"] = np.nan
    r = crosscheck_raw_vs_preprocessed(raw, {"S": pre}, CFG).iloc[0]
    assert r["temp_different"] == 1 and r["pre_values_without_raw"] == 1 and r["raw_obs_dropped_in_pre"] == 6


def test_deviation_segments_found_and_merged():
    idx = pd.date_range("2024-09-02", periods=300, freq="1min")
    ref = pd.Series(6.0, index=idx)
    T = ref.copy()
    T.iloc[50:80] = 20.0
    T.iloc[83:100] = 20.0           # 3-minute gap -> merged
    T.iloc[200:205] = 20.0          # too short
    seg = deviation_segments(T, ref, 5.0, 10, 5, step_s=60)
    assert len(seg) == 1 and seg["duration_min"].iloc[0] == pytest.approx(50)


# ---------- thresholds and end-to-end driver ----------
def test_threshold_applicability_flags_always_above():
    from coldpulse.preprocess.quality import threshold_applicability
    idx = pd.date_range("2024-09-02", periods=200, freq="1min")
    T = pd.Series(7.0, index=idx)
    T.iloc[50:70] = 12.0
    r = threshold_applicability(T, [2.0, 10.0], min_duration_min=5).set_index("threshold_c")
    assert r.loc[2.0, "share_of_time_above"] == 1.0 and r.loc[2.0, "upward_crossings"] == 0
    assert r.loc[10.0, "upward_crossings"] == 1 and r.loc[10.0, "events_min_duration"] == 1


def test_v02_driver_runs_end_to_end_on_synthetic_layout(tmp_path):
    from coldpulse.config import load_dataset_config
    from coldpulse.preprocess.run import run
    from conftest import write_logger
    data = tmp_path / "data"
    raw_dir = data / "extracted" / "Raw"
    raw_dir.mkdir(parents=True)
    for sid, base in (("SENSOR02", 12.0), ("SENSOR06", 6.5), ("SENSOR07", 7.5), ("SENSOR08", 11.0), ("SENSOR01", 12.0)):
        df = make_obs(40000, seed=hash(sid) % 100, base=base)
        rows = [(x.strftime("%d.%m.%Y"), x.strftime("%H:%M:%S"), f"{v:.1f}", "70.0") for x, v in zip(df.timestamp, df.temperature)]
        write_logger(raw_dir / f"{sid}.csv", rows)
    (data / "experiment_actions.csv").write_text(
        "Date;Action;Start Time;End Time\n2024-09-02;Door opened;11:00:00;11:10:00\n2024-09-02;Door closed;11:10:00;12:00:00\n"
        "2024-09-02;Door opened;13:00:00;13:20:00\n2024-09-02;Products in;13:05:00;13:05:00\n", encoding="utf-8")
    pp = {**PP, "targets": {"primary": "SENSOR07", "secondary": ["SENSOR02"], "comparison": ["SENSOR08"],
                            "excluded_insufficient_coverage": []},
          "reference_sensors": {"SENSOR07": ["SENSOR06", "SENSOR08"], "SENSOR08": ["SENSOR06", "SENSOR07"],
                                "SENSOR02": ["SENSOR06", "SENSOR07", "SENSOR08"]},
          "resolutions": [{"name": "1min_mean", "step_s": 60, "agg": "mean"}],
          "investigation": {"movable_sensors": ["SENSOR01", "SENSOR02"], "delta_c": 3.0, "min_duration_min": 10, "merge_gap_min": 5}}
    rep = run(data, tmp_path / "out", tmp_path / "proc", tmp_path / "REPORT.md", pp, CFG, load_dataset_config())
    text = rep.read_text(encoding="utf-8")
    assert "Data Quality Report" in text and "Leakage checks" in text
    assert (tmp_path / "proc" / "SENSOR07_1min_mean.csv.gz").is_file()
    leak = __import__("json").loads((tmp_path / "out" / "leakage_checks.json").read_text())
    assert leak and all(c["passed"] for c in leak)
