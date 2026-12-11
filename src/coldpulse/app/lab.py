"""Forecast comparison from scripts/export_preds.py output. Nothing is fitted here."""
import numpy as np
import pandas as pd

MODELS = {"persistence": "Persistence", "physics_newton": "Newton cooling",
          "xgb_delta": "XGBoost (delta)", "pgrl_newton": "PGRL"}


def compare(data: pd.DataFrame, preds: pd.DataFrame, horizon: int, split: str = "test"):
    """Return (series, metrics) on rows of one chronological split where every model has a value."""
    rows = data[data["split"] == split]
    series = pd.DataFrame({"Actual": rows[f"y_{horizon}m"]})
    for key, label in MODELS.items():
        series[label] = preds[f"{key}__pred_{horizon}m"].reindex(rows.index)
    series = series.dropna()
    if series.empty:
        raise ValueError("No scored rows: re-run scripts/export_preds.py for this dataset.")
    err = series.drop(columns="Actual").sub(series["Actual"], axis=0)
    metrics = pd.DataFrame({"model": err.columns, "MAE": err.abs().mean().values,
                            "RMSE": np.sqrt((err ** 2).mean()).values, "n": len(series)})
    return series, metrics
