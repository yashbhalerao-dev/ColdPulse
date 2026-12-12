"""Project overview. Numbers are rendered from committed reports only."""
import sys
from pathlib import Path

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
from coldpulse import __version__  # noqa: E402
from coldpulse.app.results import RMSE_REPORT, horizon_metrics, load_report  # noqa: E402

st.title("ColdPulse overview")
st.caption(f"Version {__version__}. Historical replay and offline analysis only: not live monitoring and not a food or "
           "pharmaceutical safety system.")
st.markdown("""
**Dataset:** Henrichs, Stoll, Krupitzer (2025), Zenodo 10.5281/zenodo.15130001, CC BY 4.0. One 9-day experiment in one cold room,
nine DHT22 loggers (5-s readings) and an action log of door openings and product moves.

**Target:** air temperature of SENSOR07 (primary), SENSOR08 (comparison) and SENSOR02 (movable water crate, a thermal-mass proxy,
not a product-core reading), 5 to 30 minutes ahead.

**Models:** persistence, Newton cooling, XGBoost (level and change) and PGRL (physics base + XGBoost residual).
The replay page uses the family with the lowest validation MAE (`pgrl_newton`); the test split was not used for that choice.
""")

st.subheader("Status on this machine")
data_ready = (ROOT / "data" / "raw" / "extracted" / "Raw").is_dir()
preds = sorted(p.name.split("_", 1)[1].split(".")[0] for p in (ROOT / "reports" / "models" / "parts").glob("preds_*.csv.gz"))
c1, c2 = st.columns(2)
c1.metric("Dataset", "found" if data_ready else "not found")
c2.metric("Exported predictions", ", ".join(preds) if preds else "none")
if not data_ready:
    st.info("Get the data: `python scripts/download_dataset.py`, or the download button on the Replay and alerts page.")
if not preds:
    st.info("For the Forecast Lab: `python scripts/export_preds.py SENSOR07`.")

st.subheader("Key committed result (test split, SENSOR07, 15 min, all rows)")
try:
    hm = horizon_metrics(load_report(RMSE_REPORT))
    row = hm[(hm.target == "SENSOR07") & (hm.rows == "all") & (hm.horizon_min == 15)]
    mae = row[row.metric == "MAE"].set_index("model")["value"]
    cols = st.columns(3)
    for col, model in zip(cols, ["persistence", "xgb_delta", "pgrl_newton"]):
        col.metric(f"{model} MAE", f"{mae[model]:.3f} °C")
    st.caption("Residual models beat persistence at 15 min (bootstrap intervals exclude 0), but the physical prior gives "
               "no consistent benefit over `xgb_delta`. Details: Model evaluation pages.")
    with st.expander("All test-split MAE and RMSE tables"):
        st.markdown((ROOT / RMSE_REPORT).read_text(encoding="utf-8"))
except (FileNotFoundError, KeyError) as exc:
    st.info(f"Committed results unavailable: {exc}")
