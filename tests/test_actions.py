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


def test_time_only_column_is_not_parsed_as_timestamp():
    df = pd.DataFrame({"Start Time": ["10:45:00", "11:00:00"], "Action": ["a", "b"]})
    ts, how = detect_event_timestamps(df)
    assert ts is None


def test_action_log_layout_is_parsed_with_date_and_start_time():
    from coldpulse.audit.actions import event_summary, load_action_events
    df = pd.DataFrame({"Date": ["2024-09-02"] * 3, "Action": ["Door opened", "Door closed", "Products in"],
                       "Start Time": ["10:45:00", "10:46:00", "10:50:00"],
                       "End Time": ["10:46:00", "10:51:00", "10:50:00"]})
    ev = load_action_events(df)
    assert ev["start"].iloc[0] == pd.Timestamp("2024-09-02 10:45:00")
    s = event_summary(ev)
    assert s["by_action"]["Door opened"]["duration_min_median"] == 1.0
    assert s["distinct_days"] == 1 and s["rows_with_end_before_start"] == 0
    ts, how = detect_event_timestamps(df)
    assert ts.iloc[1] == pd.Timestamp("2024-09-02 10:46:00") and "action-log" in how
