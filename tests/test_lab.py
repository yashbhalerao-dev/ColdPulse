import pandas as pd

from coldpulse.app.lab import MODELS, compare


def test_compare_uses_only_test_rows():
    idx = pd.date_range("2025-01-01", periods=4, freq="1min")
    data = pd.DataFrame({"split": ["train", "val", "test", "test"], "y_5m": [9.0, 9.0, 4.0, 6.0]}, index=idx)
    preds = pd.DataFrame({f"{m}__pred_5m": 5.0 for m in MODELS}, index=idx)
    series, metrics = compare(data, preds, 5)
    assert len(series) == 2 and (metrics["MAE"] == 1.0).all() and (metrics["RMSE"] == 1.0).all()
