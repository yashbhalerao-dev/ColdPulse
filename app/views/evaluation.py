"""Committed v0.5 statistical evaluation. Every number comes from reports/evaluation/EVALUATION_RESULTS.md."""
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

from coldpulse.app.results import EVAL_REPORT, find, load_report, parse_ci

st.title("Model evaluation: statistics (v0.5)")
st.caption(f"Source: `{EVAL_REPORT.as_posix()}`, written by `python scripts/run_v05.py` from the v0.4 predictions (test split). "
           "Numbers are shown as committed, not recomputed.")
try:
    tables = load_report(EVAL_REPORT)
except FileNotFoundError as err:
    st.error(str(err))
    st.stop()

st.warning("The test period holds only about 9 door openings (6-7 independent door blocks). These are small-sample results "
           "from one 9-day experiment in one cold room; an interval that contains 0 means the difference is not established.")

st.header("1. Paired block bootstrap")
st.write("Difference in MAE, candidate minus reference (°C), with 95 % intervals from a paired block bootstrap "
         "(120-min blocks, 2000 resamples). Left of zero = candidate better.")
c1, c2, c3 = st.columns(3)
sensor = c1.selectbox("Sensor", ["SENSOR07", "SENSOR08"])
boot = find(tables, sensor).copy()
slice_ = c2.selectbox("Rows", list(dict.fromkeys(boot["slice"])), key="boot_slice")
horizon = c3.selectbox("Horizon (min)", sorted(boot["horizon_min"].unique()), key="boot_h")
sel = boot[(boot["slice"] == slice_) & (boot["horizon_min"] == horizon)].copy()
sel[["ci_low", "ci_high"]] = sel["CI95"].map(parse_ci).tolist()
sel["established"] = (sel["ci_high"] < 0) | (sel["ci_low"] > 0)
base = alt.Chart(sel).encode(y=alt.Y("comparison:N", title=None))
chart = (base.mark_rule(strokeWidth=2).encode(x=alt.X("ci_low:Q", title="MAE difference (°C)"), x2="ci_high:Q")
         + base.mark_point(filled=True, size=70).encode(x="mean_diff:Q", color=alt.Color("established:N", title="CI excludes 0"))
         + alt.Chart().mark_rule(strokeDash=[4, 4]).encode(x=alt.datum(0)))
st.altair_chart(chart, width="stretch")
st.dataframe(sel.drop(columns=["ci_low", "ci_high"]), width="stretch", hide_index=True)

st.header("2. Threshold alarms (SENSOR07, EXPERIMENTAL thresholds)")
st.write("Alarm = currently at or below the threshold and the forecast for t + 15 min above it. The thresholds are experimental "
         "settings, **not safety limits**; door openings are disturbances, not excursions.")
st.dataframe(find(tables, "2. Threshold alarms", 0), hide_index=True)
st.dataframe(find(tables, "2. Threshold alarms", 1), width="stretch", hide_index=True)
st.caption("With 5 and 2 test events these counts are descriptive only: no detection rate or lead-time guarantee can be claimed. "
           "Persistence cannot raise an alarm by construction.")

st.header("3. Rolling-origin folds")
fold_sensor = st.radio("Sensor", ["SENSOR07", "SENSOR08"], horizontal=True, key="fold_sensor")
folds = find(tables, f"{fold_sensor} (MAE")
st.dataframe(folds, width="stretch", hide_index=True)
st.caption("Train on all earlier days, test on one day, fixed hyper-parameters. Residual models beat persistence in most folds. Exceptions: the first fold (3714 training rows), where persistence wins on all rows for SENSOR07 at 15 and 30 min and SENSOR08 at 30 min, and SENSOR08 door rows at 15 min in the last fold (2 door openings).")

st.header("4. Sensitivity (SENSOR07)")
st.dataframe(find(tables, "4. Sensitivity"), width="stretch", hide_index=True)
st.caption("Shifting door times 5 min earlier uses future information; it is only a bound, not a valid setting.")

st.header("5. Error by door phase (SENSOR07, 15 min)")
phase = find(tables, "5. Error analysis", 0).set_index("phase")
st.bar_chart(phase.drop(columns="n"), stack=False, y_label="MAE (°C)")
st.dataframe(phase, width="stretch")
with st.expander("Largest 15-min errors of pgrl_newton"):
    st.dataframe(find(tables, "5. Error analysis", 1), width="stretch", hide_index=True)
