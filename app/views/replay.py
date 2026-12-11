"""Historical replay of SENSOR07 with the validation-selected v0.4 model. Causal: nothing after the replay time is shown or used."""
import time
from datetime import timedelta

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

from coldpulse.app.alerts_db import clear_alerts, connect, load_alerts, save_alert
from coldpulse.app.forecast import build, predict
from coldpulse.app.replay import assess, data_status, load_sensor, visible
from coldpulse.config import repo_root
from coldpulse.data.download import download_dataset

TARGET = "SENSOR07"
THRESHOLDS = [2, 4, 6, 8, 10]

st.title("Replay and alerts")
st.warning("Historical replay of a public dataset (Zenodo 10.5281/zenodo.15130001), **not live monitoring**. "
           "Thresholds are experimental settings, not safety limits. A door opening is a disturbance, not an excursion.")

status = data_status(TARGET)
if status["missing"]:
    st.error("Dataset not found: " + ", ".join(status["missing"]) + ".\n\nRun from the repository root:\n\n"
             "`python scripts/download_dataset.py --files Raw.zip experiment_actions.csv`")
    if st.button("Download dataset from Zenodo (md5-verified)"):
        try:
            with st.spinner("Downloading"):
                download_dataset(repo_root() / "data" / "raw", ["Raw.zip", "experiment_actions.csv"])
        except Exception as err:
            st.error(f"Download failed: {err}")
        else:
            st.rerun()
    st.info("The **Overview**, **Model evaluation** and **Methodology** pages work without the dataset.")
    st.stop()

try:
    raw = st.cache_data(load_sensor)(status["sensor_file"])
except Exception as err:  # corrupt or unexpected CSV: explain instead of showing a traceback
    st.error(f"Could not read {status['sensor_file']}: {err}. Delete data/raw/ and download the dataset again.")
    st.stop()
if raw.empty:
    st.error(f"{status['sensor_file']} contains no readable temperature values.")
    st.stop()
start = raw.index[0].ceil("1min")
total = int((raw.index[-1] - start).total_seconds() // 60)
st.session_state.setdefault("minute", min(180, total))
step = st.radio("Step size, minutes", [1, 5, 15], index=1, horizontal=True)


def move(delta):
    st.session_state["minute"] = max(0, min(total, st.session_state["minute"] + delta))


if st.session_state.pop("advance", False):
    move(step)
back, forward, play = st.columns(3)
back.button("Step back", on_click=move, args=(-step,))
forward.button("Step forward", on_click=move, args=(step,))
playing = play.toggle("Play (switch off to pause)")
minute = st.slider("Minutes into the recording", 0, total, key="minute")
now = start + timedelta(minutes=minute)
st.caption(f"Replay time: {now:%d %b %Y %H:%M} (only data up to this time is used)")

c1, c2 = st.columns(2)
limit = c1.selectbox("Threshold, °C (experimental)", THRESHOLDS, index=3)
try:
    with st.spinner("Training the v0.4 models on the training split (first start only, about 2 minutes)"):
        bundle = st.cache_resource(build)()
except Exception as err:  # data present but unusable: show the reason instead of a traceback
    st.error(f"Could not train the forecast models: {err}")
    st.stop()
horizon = c2.selectbox("Forecast horizon, minutes", bundle["horizons"], index=bundle["horizons"].index(15))

history = visible(raw, now)
value, split = predict(bundle, now, horizon)
r = assess(history, limit, forecast=lambda _: value)
st.caption(f"Model: `{bundle['name']}` (lowest mean validation MAE, {bundle['val_mae']:.4f} °C). "
           f"Data split at this time: {split or 'no forecast origin (start of recording, gap, or purge zone)'}.")
if split == "train":
    st.info("This time was used for training, so the forecast looks better here than on unseen data. "
            "Use the last part of the recording (test split) for an honest impression.")

word = {True: "Above threshold", False: "Within threshold", None: "No data"}
fmt = lambda v: "—" if pd.isna(v) else f"{v:.2f} °C"
a, b = st.columns(2)
a.metric("Observed (1-min mean)", fmt(r["current"]))
a.write(f"Observed: **{word[r['observed_breach']]}**")
b.metric(f"Forecast, +{horizon} min", fmt(r["forecast"]))
b.write(f"Forecast risk: **{word[r['forecast_risk']]}**")
recent = history.tail(180).to_frame("Temperature (°C)")
recent["Threshold (°C)"] = float(limit)
st.line_chart(recent, y_label="°C")
st.caption("Last 3 hours of 1-min means; minutes with fewer than 9 of 12 readings are left empty (never imputed).")

alerts = st.session_state.setdefault("alerts", {})
if r["observed_breach"] or r["forecast_risk"]:
    alerts[(now, limit, horizon)] = {
        "time": now, "threshold_c": limit, "horizon_min": horizon, "observed_c": r["current"],
        "forecast_c": r["forecast"], "state": "Above threshold" if r["observed_breach"] else "Forecast above threshold"}
    if st.session_state.get("save_db"):
        save_alert(connect(repo_root() / "data" / "alerts.sqlite"), alerts[(now, limit, horizon)])
st.subheader("Alert history")
st.caption("Only replay times you have visited in this session, up to the current replay time.")
shown = [a for a in alerts.values() if a["time"] <= now]
if shown:
    table = pd.DataFrame(shown).sort_values("time")
    st.dataframe(table, hide_index=True)
    st.download_button("Download alert history CSV", table.to_csv(index=False), "alert_history.csv", "text/csv")
else:
    st.write("No alerts so far.")
with st.expander("Saved alert history (local SQLite file, optional)"):
    st.checkbox("Save alerts of this replay to data/alerts.sqlite", key="save_db")
    con = connect(repo_root() / "data" / "alerts.sqlite")
    saved = load_alerts(con)
    st.dataframe(saved, hide_index=True)
    if len(saved) and st.button("Clear saved alerts"):
        clear_alerts(con)
        st.rerun()
    st.caption("Replay alerts from a historical dataset on this machine only; not live alarms.")

if playing and minute < total:
    time.sleep(1)
    st.session_state["advance"] = True
    st.rerun()
