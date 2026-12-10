import pandas as pd

from coldpulse.app.replay import assess, visible

RAW = pd.Series(range(120), index=pd.date_range("2024-09-02 09:00:05", periods=120, freq="5s"), dtype=float)


def test_future_data_never_changes_history():
    now = pd.Timestamp("2024-09-02 09:05:30")
    pd.testing.assert_series_equal(visible(RAW, now), visible(RAW[RAW.index <= now], now))
    assert visible(RAW, now).index[-1] <= now


def test_gappy_bin_is_missing_not_imputed():
    r = assess(visible(RAW.iloc[:15], RAW.index[23]), 8)
    assert r["observed_breach"] is None and r["forecast_risk"] is None


def test_observed_and_forecast_are_separate():
    r = assess(pd.Series([5.0]), 8, forecast=lambda h: 9.0)
    assert r["observed_breach"] is False and r["forecast_risk"] is True
