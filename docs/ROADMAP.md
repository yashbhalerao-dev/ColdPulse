# ColdPulse roadmap and handover

## Status (v1.1.0, session 9)
v1.0.1 done and v1.1 code complete. Full suite: 98 tests pass on real data (about 3 min). All 8 pages render on real data (AppTest) and Forecast Lab numbers equal the committed MAE/RMSE tables. Not deployed (user instruction).

| Brief module | Page / code | Status |
|---|---|---|
| Overview | `app/views/overview.py` | done |
| Dataset Quality | `data_explorer.py` Quality tab, `app/quality.py` | done |
| Historical Explorer | Explorer + Events tabs, door markers | done |
| Forecast Lab | `forecast_lab.py`, `app/lab.py` (needs `export_preds.py`) | done |
| Replay & Alerts | `replay.py`: play/pause/step, forecast risk, session alert history | done; click-level play/pause not browser-tested |
| Model Evaluation | `model_results.py`, `evaluation.py` | done |
| Methodology | `about.py` | done |
| Export | `export.py`, `app/export.py` | done |

Optional items: SHAP, prediction intervals, SQLite alert history, consolidated report. The report ZIP exists; the rest were NOT added: no new experiments, and intervals would need coverage evaluation (v2.0 item 2).

## Next session
1. Missing paper figures 2-4 (sensor layout, target timeline with doors, predicted vs actual) from saved outputs, with a test like `tests/test_scripts.py`.
2. Manuscript finishing: author block, re-verify references [2], [3], [4], [9], template, similarity check.
3. Release archive and tag (CONTINUATION_LOG session 7 item 5).
4. Team: Streamlit Cloud deployment after acceptance; then mark v0.8 done.
5. Only fix reported bugs; do not start v2.0.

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
