"""ColdPulse app entry point: `streamlit run app/streamlit_app.py` (run from the repository root)."""
import streamlit as st
from theme import inject_theme

st.set_page_config(page_title="ColdPulse", page_icon="❄️", layout="wide")
inject_theme()
with st.sidebar:
    st.markdown(
        """
        <div class="cp-brand">
          <div class="cp-brand-mark">CP</div>
          <div>
            <div class="cp-brand-name">ColdPulse</div>
            <div class="cp-brand-sub">Research Console</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
# Page paths are relative to this file's folder (Streamlit resolves them against the main script).
st.navigation([
    st.Page("views/overview.py", title="Overview"),
    st.Page("views/data_explorer.py", title="Dataset quality and explorer"),
    st.Page("views/forecast_lab.py", title="Forecast Lab"),
    st.Page("views/replay.py", title="Replay and alerts", default=True),
    st.Page("views/model_results.py", title="Model evaluation: results"),
    st.Page("views/evaluation.py", title="Model evaluation: statistics"),
    st.Page("views/intervals.py", title="Prediction intervals (v2.0)"),
    st.Page("views/about.py", title="Methodology and limitations"),
    st.Page("views/export.py", title="Export"),
]).run()
