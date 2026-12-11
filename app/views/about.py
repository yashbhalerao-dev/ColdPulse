"""Method, data provenance and limitations (text summarised from the committed docs)."""
import streamlit as st
import sys as _sys
from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parents[2]
for _p in (_ROOT, _ROOT / "src"):  # works locally, in tests and on Streamlit Cloud (only app/ is on the path there)
    if str(_p) not in _sys.path:
        _sys.path.insert(0, str(_p))
from app.theme import inject_theme  # noqa: E402

inject_theme()

from coldpulse.config import repo_root

st.title("Method and limitations")
st.markdown("""
**Question.** How well can the temperature of a cold-storage room be forecast 5-30 minutes ahead when door openings disturb it,
and does a physics-guided residual model (PGRL) help compared with simpler baselines?

**Data.** Henrichs, E., Stoll, F., Krupitzer, C. (2025). *Temperature and Humidity Time Series of Cold Storage Room Monitoring.*
Zenodo, DOI [10.5281/zenodo.15130001](https://doi.org/10.5281/zenodo.15130001), licence CC BY 4.0
(described by DOI 10.1109/ACSOS-C66519.2025.00033). One 9-day experiment in one cold room, 5-second DHT22 readings, door and product
actions from the experiment log. Primary target SENSOR07 (fixed), comparison SENSOR08 (fixed), secondary SENSOR02 (movable water crate).

**Pipeline.**
1. Audit of the raw logger files (coverage, gaps, intervals, md5-verified download).
2. Right-labelled 1-min means built from the raw readings; a minute with < 75 % of its readings is missing, never imputed.
3. Causal features only (lags, rolling statistics, reference sensors, door state at or before the forecast origin).
4. Chronological 60/20/20 split; an origin is kept only if its 30-min look-back and 30-min horizon lie inside its split, so there is a
   60-min gap at each split boundary (train 7812, validation 2554, test 2584 origins).
5. Models: persistence; Newton-cooling physics (with and without a door-open forcing term); XGBoost on the temperature (`xgb_direct`);
   XGBoost on the change from persistence (`xgb_delta`); physics base + XGBoost residual (`pgrl_newton`, `pgrl_door`).
   Parameters fitted on train, hyper-parameters and model choice on validation only, test used once for reporting.
6. Evaluation on identical rows: MAE by horizon and by door phase, paired block bootstrap, rolling-origin folds, sensitivity to
   door-time errors, threshold-alarm counts at experimental thresholds.

**Main findings.** `xgb_delta` and `pgrl_newton` beat persistence at 15 min (SENSOR07 MAE 0.271 → 0.228 and 0.224; intervals exclude 0).
For `pgrl_door` this is not established on SENSOR07, and at 30 min over all rows no gain is established. Door periods show the
largest error reduction (`pgrl_newton`, 30-min door-row MAE 1.204 → 0.551; only 6 independent blocks). There is
**no consistent advantage of the physical prior** over XGBoost on a persistence residual, and the door-forced physics base is slightly worse.

**Limitations.** One experiment, one room, nine days; about nine door openings in the test period; door semantics inferred from the
action log (a real system needs a door signal); thresholds are experimental, not safety limits; no claim about product safety,
spoilage or other cold rooms. This app is a historical replay, not live monitoring.
""")
fig = repo_root() / "reports" / "figures" / "audit_raw_timelines.png"
if fig.is_file():
    st.image(str(fig), caption="Raw sensor timelines with door openings (v0.1 audit).")
st.caption("Details: docs/MODEL_REPORT.md, docs/MODEL_EVALUATION_REPORT.md, docs/TECHNICAL_DECISIONS.md, docs/RESEARCH_GAP.md.")
