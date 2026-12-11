# ColdPulse roadmap and handover

## Next session (start here)
Read `CONTINUATION_LOG.md` (NEXT ACTION), then this file. Session 8 changed only the version strings, README and this file. No tests were run. `CONTINUATION_LOG.md`, `CHANGELOG.md` and `docs/DEPLOYMENT.md` were not updated.

## v1.0.1 - bug fixes
1. `paper/MANUSCRIPT.md` Table 1: SENSOR04 is "fixed; not used as target or reference".
2. `paper/MANUSCRIPT.md` section 2: "exchangeability assumptions fail" -> "need care".
3. `docs/PAPER_EVIDENCE.md`: purge is a 60-min gap per boundary (30 look-back + 30 horizon), not 30.
4. Run `PYTHONPATH=src pytest` with data; check model loading, forecasts, replay, exports.
5. Set version 1.0.1 only after 1-4 pass.

## v1.1 - completion
Existing views: replay, model_results, evaluation, about. Audit them before adding anything.
- Overview, Dataset Quality (CSV/ZIP import), Historical Explorer, Forecast Lab
- Replay & Alerts: play/pause/step, risk states, alert history
- Model Evaluation, Methodology, Export (audit report, CSVs, charts)
- Error handling, app tests, missing manuscript figures

Optional, only if justified: SHAP, time-series-aware prediction intervals, SQLite alert history, consolidated report.

## v2.0 - future, do not start
| Priority | Direction | Depends on |
|---|---|---|
| 1 | Additional datasets, multi-room/site generalization | suitable licensed data, fresh audit |
| 2 | Uncertainty and prediction intervals | longer series, coverage evaluation |
| 3 | Better or product-specific thermal models | defensible physical assumptions, measurements |
| 4 | New methods or targets | new experiments and paper interpretation |
| 5 | Live IoT | hardware and separate validation |

Each step also updates architecture, manuscript, model metadata and version history. These are directions, not promises.

## Research rules
Chronological splits only; no future leakage; no fabricated or unproven claims; water-crate sensors are thermal-mass proxies; no universal 8 degC threshold; no live-IoT, food-safety or pharma validation claims; raw data immutable. No Streamlit deployment yet.
