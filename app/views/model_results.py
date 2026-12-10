"""Committed v0.4 model results. Every number comes from reports/models/MODEL_RESULTS.md; nothing is recomputed."""
import streamlit as st

from coldpulse.app.results import MODEL_REPORT, find, load_report, long_test_mae

st.title("Model results (v0.4)")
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
