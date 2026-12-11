"""ColdPulse app entry point: `streamlit run app/streamlit_app.py` (run from the repository root)."""
import streamlit as st

st.set_page_config(page_title="ColdPulse", page_icon="❄️", layout="wide")
# Page paths are relative to this file's folder (Streamlit resolves them against the main script).
st.navigation([
    st.Page("views/overview.py", title="Overview"),
    st.Page("views/data_explorer.py", title="Dataset quality and explorer"),
    st.Page("views/forecast_lab.py", title="Forecast Lab"),
    st.Page("views/replay.py", title="Historical replay", default=True),
    st.Page("views/model_results.py", title="Model results (v0.4)"),
    st.Page("views/evaluation.py", title="Statistical evaluation (v0.5)"),
    st.Page("views/about.py", title="Method and limitations"),
    st.Page("views/export.py", title="Export"),
]).run()
