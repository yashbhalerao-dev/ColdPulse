"""The app shows the committed report tables exactly; these tests check the parser, not the research results."""
import pandas as pd

from coldpulse.app.results import EVAL_REPORT, MODEL_REPORT, find, load_report, parse_ci, parse_tables, long_test_mae

MD = """# Title
## Test split, S1
| slice | horizon_min | n | a | b |
|---|---|---|---|---|
| all | 5 | 10 | 0.100 | 0.200 |
| all | 15 | 9 | 0.300 |  |
text
### Sub
| comparison | CI95 |
|---|---|
| a vs b | [-0.1, +0.2] |
"""


def test_parse_tables_keeps_headings_types_and_blanks():
    t = parse_tables(MD)
    assert [x.heading for x in t] == ["Test split, S1", "Sub"] and t[1].section == "Test split, S1"
    assert t[0].df["a"].tolist() == [0.1, 0.3] and pd.isna(t[0].df["b"].iloc[1])
    assert t[1].df["CI95"].iloc[0] == "[-0.1, +0.2]" and parse_ci(t[1].df["CI95"].iloc[0]) == (-0.1, 0.2)


def test_long_format_matches_the_wide_table():
    long = long_test_mae(parse_tables(MD))
    assert long.query("horizon_min == 5 and model == 'b'")["mae"].item() == 0.2 and set(long["target"]) == {"S1"}


def test_committed_reports_are_readable():
    m, e = load_report(MODEL_REPORT), load_report(EVAL_REPORT)
    long = long_test_mae(m)
    assert set(long["target"]) == {"SENSOR02", "SENSOR07", "SENSOR08"}
    # spot check: the parsed value equals the committed cell (SENSOR07, all rows, 15 min, pgrl_newton)
    assert long.query("target == 'SENSOR07' and slice == 'all' and horizon_min == 15 and model == 'pgrl_newton'")["mae"].item() == 0.224
    assert {"comparison", "CI95", "mean_diff"} <= set(find(e, "SENSOR07").columns)
    assert len(find(e, "2. Threshold alarms", 1)) > 0 and "phase" in find(e, "5. Error analysis").columns


def test_horizon_metrics_reads_committed_rmse_report():
    from coldpulse.app.results import RMSE_REPORT, horizon_metrics, load_report

    hm = horizon_metrics(load_report(RMSE_REPORT))
    assert set(hm["metric"]) == {"MAE", "RMSE"} and set(hm["rows"]) == {"all", "disturbance"}
    row = hm[(hm.target == "SENSOR07") & (hm.rows == "all") & (hm.metric == "MAE") & (hm.horizon_min == 15)]
    assert row.set_index("model")["value"].to_dict()["pgrl_newton"] == 0.224  # committed number, not recomputed
