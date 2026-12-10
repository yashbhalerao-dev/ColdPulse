import glob
import os
from datetime import timedelta

import streamlit as st

from coldpulse.app.replay import assess, load_sensor, visible

st.title("ColdPulse")
st.warning("Historical replay of a public dataset, not live monitoring.")
found = glob.glob("data/raw/extracted/**/*SENSOR07*", recursive=True)
path = os.environ.get("COLDPULSE_CSV") or (found[0] if found else None)
if not path:
    st.error("Dataset not found. Run: python scripts/download_dataset.py")
    st.stop()
raw = st.cache_data(load_sensor)(path)
start = raw.index[0].ceil("1min")
total = int((raw.index[-1] - start).total_seconds() // 60)
now = start + timedelta(minutes=st.slider("Minutes into the recording", 0, total, min(180, total)))
st.caption(f"Replay time: {now:%d %b %Y %H:%M}")
limit = st.selectbox("Threshold, °C (experimental)", [2, 4, 6, 8, 10], index=3)
history = visible(raw, now)
r = assess(history, limit)
word = {True: "Above threshold", False: "Within threshold", None: "No data"}
a, b = st.columns(2)
a.metric("Observed (1-min mean)", f"{r['current']:.2f} °C")
a.write(word[r["observed_breach"]])
b.metric("Forecast (persistence baseline)", f"{r['forecast']:.2f} °C")
b.write(word[r["forecast_risk"]])
st.line_chart(history.tail(180))
