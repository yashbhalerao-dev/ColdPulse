import numpy as np
import pandas as pd

from coldpulse.app.alerts_db import connect, load_alerts, save_alert
from coldpulse.uncertainty.conformal import conformal_halfwidth, evaluate_intervals


def test_halfwidth_is_finite_sample_quantile():
    assert conformal_halfwidth(np.arange(1, 10), alpha=0.1) == 9.0  # ceil(10*0.9)=9th smallest
    assert conformal_halfwidth([-1, 2, np.nan], alpha=0.5) == 2.0


def test_calibration_uses_validation_only_and_reports_coverage():
    idx = pd.date_range("2024-01-01", periods=300, freq="min")
    rng = np.random.default_rng(0)
    split = ["val"] * 150 + ["test"] * 150
    data = pd.DataFrame({"y_5m": rng.normal(size=300), "split": split, "lbl_disturbance": [False] * 300}, index=idx)
    preds = pd.DataFrame({"m__pred_5m": 0.0}, index=idx)
    res = evaluate_intervals(data, preds, "m", [5], alpha=0.1)
    assert list(res["slice"]) == ["all", "quiet"] and res["coverage"].between(0.7, 1).all()
    data.loc[data.split == "test", "y_5m"] += 100  # test values must not change the interval width
    assert evaluate_intervals(data, preds, "m", [5], 0.1)["halfwidth"].iloc[0] == res["halfwidth"].iloc[0]


def test_alert_db_is_idempotent(tmp_path):
    con = connect(tmp_path / "a.sqlite")
    a = {"time": pd.Timestamp("2024-09-02 10:00"), "threshold_c": 8, "horizon_min": 15, "observed_c": 9.1,
         "forecast_c": float("nan"), "state": "Above threshold"}
    save_alert(con, a)
    save_alert(con, a)
    assert len(load_alerts(con)) == 1
