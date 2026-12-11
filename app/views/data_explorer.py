"""Dataset quality and historical explorer page."""
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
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
        st.info("Upload a file, or run `python scripts/download_dataset.py`.")
        st.stop()
except Exception as exc:  # show the reason instead of a traceback
    st.error(f"Could not read the data: {exc}")
    st.stop()

quality, explore = st.tabs(["Quality", "Explorer"])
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
                st.line_chart(view, y_label="Temperature (°C), 1-min mean")
                st.download_button("Download shown series", view.to_csv(), "series_1min.csv", "text/csv")
