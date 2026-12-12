"""Forecast Lab: multi-horizon model comparison with door markers."""
import sys
from pathlib import Path

import altair as alt
import pandas as pd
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
from coldpulse.app.lab import compare  # noqa: E402

st.title("Forecast Lab")
st.caption("Historical test split only. Predictions come from your local export; committed reports are the reference.")
from coldpulse.app.dataset_button import dataset_download_button  # noqa: E402
from coldpulse.app.replay import data_status  # noqa: E402

if data_status("SENSOR07")["missing"]:
    st.info("The Forecast Lab needs the public dataset on this machine. Download it once:")
    dataset_download_button("dl_lab")
    st.stop()
try:
    from coldpulse.experiments.common import load_context
    from coldpulse.preprocess.events import door_open_intervals

    ctx = load_context()
    target = st.selectbox("Target sensor", [t for t, _ in ctx.targets()])
    horizon = st.selectbox("Horizon (min)", list(ctx.pp["horizons_min"]))
    file = ROOT / "reports" / "models" / "parts" / f"preds_{target}.csv.gz"
    if not file.is_file():
        st.info(f"No exported predictions for {target}. Run `python scripts/export_preds.py {target}` locally "
                "(only SENSOR07 is committed to the repository).")
        st.stop()
    preds = pd.read_csv(file, index_col=0, parse_dates=True)
    series, metrics = compare(ctx.dataset(target, "1min_mean"), preds, horizon)
    doors = door_open_intervals(ctx.events)
except Exception as exc:
    st.error(f"Forecast Lab unavailable: {exc}")
    st.stop()

st.dataframe(metrics, hide_index=True)
with st.expander("All horizons (same test rows per horizon)"):
    allh = []
    for h in ctx.pp["horizons_min"]:
        try:
            allh.append(compare(ctx.dataset(target, "1min_mean"), preds, h)[1].assign(horizon_min=h))
        except (KeyError, ValueError):
            continue
    if allh:
        allh = pd.concat(allh, ignore_index=True)
        metric = st.radio("Metric", ["MAE", "RMSE"], horizontal=True)
        st.altair_chart(alt.Chart(allh).mark_line(point=True).encode(
            x=alt.X("horizon_min:Q", title="Horizon (min)"), y=alt.Y(f"{metric}:Q", title=f"{metric} (°C)"), color="model:N"))
        st.dataframe(allh.pivot(index="horizon_min", columns="model", values=metric), width="stretch")
        st.download_button("All-horizon evaluation CSV", allh.to_csv(index=False), f"evaluation_{target}_all.csv", "text/csv")
days = sorted(set(series.index.date))
day = st.selectbox("Day", days)
view = series[series.index.date == day]
long = view.rename_axis("time").reset_index().melt("time", var_name="series", value_name="degC")
marks = pd.DataFrame(list(doors.itertuples(index=False)), columns=["start", "end"])
marks = marks[(marks.end >= view.index.min()) & (marks.start <= view.index.max())]
lines = alt.Chart(long).mark_line().encode(x="time:T", y=alt.Y("degC:Q", scale=alt.Scale(zero=False)), color="series:N")
shade = alt.Chart(marks).mark_rect(opacity=0.2, color="red").encode(x="start:T", x2="end:T")
chart = alt.layer(shade, lines)
st.altair_chart(chart)
st.caption(f"Time is the forecast origin; values are for {horizon} min later. Red: logged door-open periods.")
st.download_button("Forecast CSV", series.to_csv(), f"forecast_{target}_{horizon}m.csv", "text/csv")
st.download_button("Evaluation CSV", metrics.to_csv(index=False), f"evaluation_{target}_{horizon}m.csv", "text/csv")
st.download_button("Chart (HTML)", chart.to_html(), f"chart_{target}_{horizon}m.html", "text/html")
