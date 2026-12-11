"""Project overview. Numbers are rendered from committed reports only."""
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
st.title("ColdPulse overview")
st.markdown("""
**Dataset:** Henrichs, Stoll, Krupitzer (2025), Zenodo 10.5281/zenodo.15130001, CC BY 4.0. One 9-day experiment in one cold room.

**Target:** temperature 5 to 30 minutes ahead (water-crate sensors are thermal-mass proxies, not product-core readings).

**Models:** persistence, Newton cooling, XGBoost, PGRL. The app uses `pgrl_newton`, chosen on validation data.

Historical replay only: not live monitoring and not a food or pharmaceutical safety system.
""")
data_ready = (ROOT / "data" / "raw" / "extracted").is_dir()
st.write("Dataset on this machine:", "found" if data_ready else "not found (run `python scripts/download_dataset.py`)")
report = ROOT / "reports" / "models" / "RMSE_RESULTS.md"
if report.is_file():
    with st.expander("Test-split MAE and RMSE"):
        st.markdown(report.read_text(encoding="utf-8"))
