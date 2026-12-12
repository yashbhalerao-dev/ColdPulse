"""Dataset quality and historical explorer page."""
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
from coldpulse.app.dataset_button import dataset_download_button  # noqa: E402
from coldpulse.app.quality import load_folder, load_upload, minute_series, summarise  # noqa: E402

st.title("Dataset quality and explorer")
st.caption("Historical files only. Descriptive checks: no values are imputed or removed.")
upload = st.file_uploader("Logger CSV or ZIP (optional)", type=["csv", "zip"])
raw = ROOT / "data" / "raw" / "extracted" / "Raw"
try:
    if upload:
        sensors = load_upload(upload.name, upload.getvalue())
    elif raw.is_dir():
        sensors = load_folder(raw)
    else:
        st.info("Upload a file, or download the public dataset (Zenodo, CC BY 4.0).")
        dataset_download_button("dl_explorer")
        st.stop()
except Exception as exc:  # show the reason instead of a traceback
    st.error(f"Could not read the data: {exc}")
    st.stop()

quality, explore, events_tab = st.tabs(["Quality", "Explorer", "Events"])
with quality:
    table = summarise(sensors)
    st.dataframe(table, hide_index=True)
    st.caption("Gap: more than 3x the median interval. Outlier flag: more than 6 robust SD from the "
               "sensor median; a flag is not proof of a sensor fault.")
    st.download_button("Download quality CSV", table.to_csv(index=False), "quality_summary.csv", "text/csv")
with explore:
    picked = st.multiselect("Sensors", list(sensors), default=list(sensors)[:1])
    if picked:
        import pandas as pd
        series = pd.concat({s: minute_series(sensors[s][0]) for s in picked}, axis=1).sort_index()
        if series.empty:
            st.warning("No timestamped values.")
        else:
            first, last = series.index.min().date(), series.index.max().date()
            days = st.date_input("Date range", (first, last), min_value=first, max_value=last)
            if len(days) == 2:
                view = series.loc[str(days[0]):str(days[1])]
                long = view.rename_axis("time").reset_index().melt("time", var_name="sensor", value_name="degC")
                chart = alt.Chart(long).mark_line().encode(
                    x="time:T", y=alt.Y("degC:Q", title="°C, 1-min mean", scale=alt.Scale(zero=False)), color="sensor:N")
                if not upload:
                    try:
                        from coldpulse.experiments.common import load_context
                        from coldpulse.preprocess.events import door_open_intervals

                        doors = door_open_intervals(load_context().events)
                        marks = pd.DataFrame(list(doors.itertuples(index=False)), columns=["start", "end"])
                        marks = marks[(marks.end >= view.index.min()) & (marks.start <= view.index.max())]
                        shade = alt.Chart(marks).mark_rect(opacity=0.2, color="red").encode(x="start:T", x2="end:T")
                        chart = alt.layer(shade, chart)
                        st.caption("Red: logged door-open periods.")
                    except Exception as exc:
                        st.caption(f"Door markers unavailable: {exc}")
                st.altair_chart(chart)
                st.download_button("Download shown series", view.to_csv(), "series_1min.csv", "text/csv")
with events_tab:
    st.caption("Experiment action log (door openings, product moves). Door Start/End meaning is inferred from the log; "
               "a door opening is a disturbance, not an excursion.")
    try:
        from coldpulse.app.quality import event_summary
        from coldpulse.experiments.common import load_context

        counts, doors = event_summary(load_context().events)
    except Exception as exc:
        st.info(f"Action log unavailable: {exc}")
    else:
        a, b, c = st.columns(3)
        a.metric("Door openings", len(doors))
        b.metric("Median logged open interval", f"{doors['open_min'].median():.1f} min" if len(doors) else "—")
        c.metric("Days with openings", doors["start"].dt.date.nunique() if len(doors) else 0)
        st.dataframe(counts, hide_index=True)
        if len(doors):
            per_day = doors.groupby(doors["start"].dt.date).size().rename("door_openings")
            st.bar_chart(per_day, x_label="Day", y_label="Door openings")
            st.dataframe(doors, hide_index=True)
            st.download_button("Download door events CSV", doors.to_csv(index=False), "door_events.csv", "text/csv")
