import pandas as pd

from conftest import make_df
from coldpulse.audit.metrics import (find_gaps, longest_segment, sampling_stats, sensor_summary,
                                     threshold_crossings, valid_temperature_mask)


def regular(n, start="2025-02-01 00:00:00", step_s=5):
    return pd.date_range(start, periods=n, freq=f"{step_s}s")


def test_find_gaps_detects_missing_block():
    t = list(regular(10)) + list(regular(10, start="2025-02-01 00:05:00"))  # 5 min jump after 45 s
    gaps = find_gaps(pd.Series(t), gap_threshold_s=15, nominal_s=5)
    assert len(gaps) == 1
    assert gaps["duration_s"].iloc[0] == 300 - 45


def test_sampling_stats_duplicates_and_out_of_order():
    t = pd.Series(pd.to_datetime(["2025-02-01 00:00:00", "2025-02-01 00:00:05", "2025-02-01 00:00:05",
                                  "2025-02-01 00:00:02", "2025-02-01 00:00:10"]))
    s = sampling_stats(t, 5)
    assert s["timestamp_duplicates"] == 1
    assert s["timestamp_out_of_order"] == 1


def test_longest_segment_splits_on_gap():
    t = list(regular(100)) + list(regular(10, start="2025-02-01 01:00:00"))
    seg = longest_segment(pd.Series(t), break_s=60)
    assert seg["n_segments"] == 2
    assert abs(seg["longest_segment_h"] - 99 * 5 / 3600) < 1e-9


def test_valid_mask_flags_out_of_range_and_nan(cfg):
    df = make_df(regular(4), [4.0, float("nan"), 999.0, -100.0])
    assert valid_temperature_mask(df, cfg).tolist() == [True, False, False, False]


def test_threshold_crossings_min_duration_and_gap_split(cfg):
    t = regular(60)  # 5 min of data
    temps = [4.0] * 10 + [9.0] * 2 + [4.0] * 10 + [9.0] * 20 + [4.0] * 18   # short blip (5 s) + 95 s event
    df = make_df(t, temps)
    ev = threshold_crossings("s", df, 8.0, cfg)
    assert len(ev) == 1                      # blip shorter than min_crossing_duration_s is dropped
    assert ev["duration_s"].iloc[0] == 95
    assert ev["peak_temp_c"].iloc[0] == 9.0


def test_threshold_crossing_none_when_always_below(cfg):
    df = make_df(regular(50), [3.0] * 50)
    assert threshold_crossings("s", df, 8.0, cfg).empty


def test_sensor_summary_basic_fields(cfg):
    df = make_df(regular(100), [4.0 + 0.01 * i for i in range(100)])
    summ, gaps = sensor_summary("s", df, cfg)
    assert summ["rows"] == 100 and summ["temp_valid"] == 100
    assert abs(summ["coverage_fraction"] - 1.0) < 1e-9
    assert gaps.empty and summ["n_gaps"] == 0
