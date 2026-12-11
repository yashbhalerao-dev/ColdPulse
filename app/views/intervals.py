"""Experimental prediction intervals (v2.0). Numbers come from reports/uncertainty/INTERVAL_RESULTS.md."""
import sys
from pathlib import Path

import altair as alt
import streamlit as st
import sys as _sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[2]
for _p in (_ROOT, _ROOT / "src"):  # works locally, in tests and on Streamlit Cloud (only app/ is on the path there)
    if str(_p) not in _sys.path:
        _sys.path.insert(0, str(_p))
from app.theme import inject_theme  # noqa: E402

inject_theme()

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from coldpulse.app.results import load_report  # noqa: E402

REPORT = Path("reports/uncertainty/INTERVAL_RESULTS.md")
st.title("Prediction intervals (v2.0, experimental)")
try:
    tables = load_report(REPORT)
except FileNotFoundError as err:
    st.error(f"{err} Run `python scripts/run_intervals.py`.")
    st.stop()
st.warning("Split-conformal intervals calibrated on the validation split **under-cover on the test split**, most of all "
           "during door disturbances. They are not calibrated and must not be used as safety margins.")
model = st.radio("Model", ["pgrl_newton", "xgb_delta"], horizontal=True)
df = [t.df for t in tables if t.heading == model][0]
st.dataframe(df, hide_index=True)
st.altair_chart(alt.Chart(df).mark_bar().encode(x="horizon_min:O", xOffset="slice:N", y=alt.Y("coverage:Q", scale=alt.Scale(domain=[0, 1])),
                color="slice:N", tooltip=["horizon_min", "slice", "n", "coverage"]) +
                alt.Chart(df.assign(nominal_line=0.9)).mark_rule(color="red", strokeDash=[4, 4]).encode(y="nominal_line:Q"))
st.caption("Red line: nominal 90 %. Coverage = share of test rows whose actual value fell inside the interval. "
           "Source: `reports/uncertainty/INTERVAL_RESULTS.md`.")
