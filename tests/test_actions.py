import pandas as pd

from coldpulse.audit.actions import detect_event_timestamps, summarize_table


def test_detects_separate_date_and_time_columns():
    df = pd.DataFrame({"date": ["01.02.2025", "02.02.2025"], "time": ["10:00:00", "11:30:00"], "action": ["a", "b"]})
    ts, how = detect_event_timestamps(df)
    assert ts is not None and ts.iloc[0] == pd.Timestamp("2025-02-01 10:00:00") and "dayfirst=True" in how


def test_no_timestamp_reported_honestly():
    df = pd.DataFrame({"foo": [1, 2], "bar": ["x", "y"]})
    ts, how = detect_event_timestamps(df)
    assert ts is None and "no timestamp" in how


def test_summarize_table_lists_categories():
    df = pd.DataFrame({"timestamp": ["2025-02-01 10:00:00"] * 3, "action": ["open", "open", "close"]})
    s = summarize_table(df)
    assert s["n_rows"] == 3 and s["categorical_value_counts"]["action"] == {"open": 2, "close": 1}
    assert s["timestamp_min"].startswith("2025-02-01")
