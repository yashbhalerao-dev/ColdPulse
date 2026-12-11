"""Committed v0.4 model results. Every number comes from reports/models/MODEL_RESULTS.md; nothing is recomputed."""
import streamlit as st
import sys as _sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[2]
for _p in (_ROOT, _ROOT / "src"):  # works locally, in tests and on Streamlit Cloud (only app/ is on the path there)
    if str(_p) not in _sys.path:
        _sys.path.insert(0, str(_p))
from app.theme import inject_theme  # noqa: E402

inject_theme()

import altair as alt

from coldpulse.app.results import MODEL_REPORT, RMSE_REPORT, find, horizon_metrics, load_report, long_test_mae

st.title("Model evaluation: results (v0.4)")
st.caption(f"Source: `{MODEL_REPORT.as_posix()}`, written by `python scripts/run_v04.py` on the real dataset. "
           "MAE in °C, test split (used only for this report), resolution 1-min mean. Numbers are shown as committed, not recomputed.")
try:
    tables = load_report(MODEL_REPORT)
    long = long_test_mae(tables)
except (FileNotFoundError, KeyError) as err:
    st.error(str(err))
    st.stop()

st.warning("Residual models (`xgb_delta`, `pgrl_newton`) beat persistence at 15 min, but there is **no consistent benefit of the "
           "physical prior** over a persistence-residual model (`xgb_delta`). See the statistical evaluation page.")

c1, c2 = st.columns(2)
target = c1.selectbox("Target sensor", sorted(long["target"].unique()), index=1)
slices = list(dict.fromkeys(long.loc[long["target"] == target, "slice"]))
slice_ = c2.selectbox("Rows", slices, help="all = every test origin; disturbance = door-open or up to 15 min after closing; "
                      "quiet = no disturbance; in_room / out_of_room = data-inferred location label (evaluation only)")
if target == "SENSOR02":
    st.info("SENSOR02 sits in a movable water crate; about 82 % of its test period is inferred to be out of the room, "
            "so its 'all rows' result mostly measures near-ambient periods.")

sub = long[(long["target"] == target) & (long["slice"] == slice_)]
wide = sub.pivot(index="horizon_min", columns="model", values="mae")[sub["model"].unique()]
n = sub.drop_duplicates("horizon_min").set_index("horizon_min")["n"]
st.subheader(f"Test MAE by horizon — {target}, {slice_} rows")
st.line_chart(wide, x_label="Forecast horizon (min)", y_label="MAE (°C)")
st.dataframe(wide.assign(n_rows=n).style.format(precision=3).highlight_min(axis=1, subset=list(wide.columns), color="#cfe8cf"),
             width="stretch")
st.caption("Every model in a row is scored on the same origins (`n_rows`). Green = lowest MAE in that row. "
           "Only horizons 5, 15 and 30 min are in the committed test tables.")

st.subheader(f"MAE and RMSE at every horizon — {target}")
try:
    hm = horizon_metrics(load_report(RMSE_REPORT))
except (FileNotFoundError, KeyError) as err:
    st.info(str(err))
else:
    m1, m2 = st.columns(2)
    metric = m1.radio("Metric", ["MAE", "RMSE"], horizontal=True)
    rows = m2.radio("Rows", ["all", "disturbance"], horizontal=True, key="hm_rows",
                    help="disturbance = door-open or up to 15 min after closing")
    hsub = hm[(hm["target"] == target) & (hm["rows"] == rows) & (hm["metric"] == metric)]
    st.altair_chart(alt.Chart(hsub).mark_line(point=True).encode(
        x=alt.X("horizon_min:Q", title="Forecast horizon (min)"), y=alt.Y("value:Q", title=f"{metric} (°C)"),
        color=alt.Color("model:N", title="Model"), tooltip=["model", "horizon_min", "value", "n"]))
    st.dataframe(hsub.pivot(index="horizon_min", columns="model", values="value")[hsub["model"].unique()]
                 .assign(n_rows=hsub.drop_duplicates("horizon_min").set_index("horizon_min")["n"]),
                 width="stretch")
    st.caption(f"Source: `{RMSE_REPORT.as_posix()}` (test split, horizons 5-30 min, written by `scripts/make_paper_tables.py`).")

st.subheader(f"Stable (quiet) vs disturbance rows — {target}")
phase = long[(long["target"] == target) & long["slice"].isin(["quiet", "disturbance"])]
if phase.empty:
    st.info("No quiet/disturbance slices for this sensor in the committed report.")
else:
    h = st.selectbox("Horizon (min)", sorted(phase["horizon_min"].unique()), key="phase_h")
    ph = phase[phase["horizon_min"] == h]
    st.altair_chart(alt.Chart(ph).mark_bar().encode(
        x=alt.X("model:N", title=None), xOffset="slice:N", y=alt.Y("mae:Q", title="Test MAE (°C)"),
        color=alt.Color("slice:N", title="Rows"), tooltip=["model", "slice", "mae", "n"]))
    st.caption("Disturbance rows have far fewer origins (see `n`) and come from about 9 door openings, so they are descriptive.")

st.subheader("Model selection (validation split, mean MAE over 5, 10, 15, 20, 30 min)")
st.dataframe(find(tables, "Validation split").set_index("target").style.format(precision=3), width="stretch")
st.caption("The app forecasts with the family that has the lowest validation MAE for SENSOR07 (`pgrl_newton`, 0.1672 when "
           "retrained; `xgb_delta` is equal to 3 decimals). The test split played no part in this choice.")

with st.expander("Ablations: door features and reference sensors"):
    st.dataframe(find(tables, "Ablations"), width="stretch", hide_index=True)
    st.caption("`*_noevents` drop the door-state features; `xgb_direct_norefs` drops the reference-sensor features.")
with st.expander("Input resolution (5 s vs 1-min mean vs 1-min median)"):
    st.dataframe(find(tables, "Input-resolution"), width="stretch", hide_index=True)
    st.caption("`1min_mean` had the lowest mean validation MAE (0.1739 vs 0.1760 and 0.1779), a margin under 2 %.")
with st.expander("Selected hyper-parameters and feature importance"):
    st.dataframe(find(tables, "Selected hyper-parameters"), width="stretch", hide_index=True)
    st.bar_chart(find(tables, "Top-10 features").set_index("feature")["gain"], horizontal=True, x_label="Gain")
