"""Download committed experiment results."""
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
from coldpulse.app.export import build_bundle  # noqa: E402

st.title("Export")
st.caption("Committed reports, figures and manuscript draft with SHA-256 checksums. Nothing is recomputed.")
try:
    st.download_button("Download experiment report (ZIP)", build_bundle(ROOT),
                       "coldpulse_experiment_report.zip", "application/zip")
except OSError as exc:
    st.error(f"Export unavailable: {exc}")
