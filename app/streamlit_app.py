import glob
from datetime import timedelta

import streamlit as st

from coldpulse.app.forecast import build, predict
from coldpulse.app.replay import assess, load_sensor, visible

st.title("ColdPulse")
st.warning("Historical replay of a public dataset, not live monitoring.")
found = glob.glob("data/raw/extracted/Raw/SENSOR07.CSV")
if not found:
    st.error("Dataset not found. Run: python scripts/download_dataset.py --files Raw.zip experiment_actions.csv")
    st.stop()
raw = st.cache_data(load_sensor)(found[0])
start = raw.index[0].ceil("1min")
total = int((raw.index[-1] - start).total_seconds() // 60)
now = start + timedelta(minutes=st.slider("Minutes into the recording", 0, total, min(180, total)))
st.caption(f"Replay time: {now:%d %b %Y %H:%M}")
limit = st.selectbox("Threshold, °C (experimental)", [2, 4, 6, 8, 10], index=3)
history = visible(raw, now)
with st.spinner("Training the v0.4 models (first start only, a few minutes)"):
    bundle = st.cache_resource(build)()
horizon = st.selectbox("Forecast horizon, minutes", bundle["horizons"], index=2)
value, split = predict(bundle, now, horizon)
r = assess(history, limit, forecast=lambda _: value)
st.caption(f"Model: {bundle['name']} (lowest validation MAE). Data split at this time: {split or 'no forecast origin'}.")
if split == "train":
    st.info("This time was used for training, so the forecast looks better than on unseen data.")
word = {True: "Above threshold", False: "Within threshold", None: "No data"}
a, b = st.columns(2)
a.metric("Observed (1-min mean)", f"{r['current']:.2f} °C")
a.write(word[r["observed_breach"]])
b.metric(f"Forecast, +{horizon} min", f"{r['forecast']:.2f} °C")
b.write(word[r["forecast_risk"]])
st.line_chart(history.tail(180))
