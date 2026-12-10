import math

import pandas as pd

from coldpulse.app.forecast import predict


def test_predict_uses_only_the_origin_row():
    t = pd.date_range("2024-09-02 10:00", periods=2, freq="1min")
    b = {"pred": pd.DataFrame({"pred_15m": [5.0, 9.0]}, index=t), "split": pd.Series(["val", "test"], index=t)}
    assert predict(b, t[0], 15) == (5.0, "val")
    assert math.isnan(predict(b, t[1] + pd.Timedelta("1min"), 15)[0])
