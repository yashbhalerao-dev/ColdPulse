# ColdPulse roadmap and handover

## Status (v1.1.0, session 9; superseded by the v2.0 status below)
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

## v2.0 status (session 10, version 2.0.0)
| Priority | Direction | Status | Depends on |
|---|---|---|---|
| 2 | Prediction intervals | DONE as experiment: `src/coldpulse/uncertainty/conformal.py`, `scripts/run_intervals.py`, `reports/uncertainty/INTERVAL_RESULTS.md`, page "Prediction intervals". Finding: static split-conformal under-covers on test (SENSOR07 pgrl_newton: 72 % at 5 min, 87 % at 15 min, 83 % at 30 min; door rows 54-71 %). Do not present as calibrated. Next: adaptive/blocked conformal on a longer series. | longer series, more door events |
| - | Local SQLite alert history | DONE (`app/alerts_db.py`, replay page expander) | - |
| 1 | Additional datasets, multi-room/site generalisation | NOT possible here: needs another licensed cold-storage dataset, fresh audit, same chronological protocol (the pipeline is dataset-config driven) | data |
| 3 | Product-specific thermal models | NOT started: needs product-core measurements and defensible physics | measurements |
| 4 | New methods or targets | NOT started: new experiments and paper interpretation | 1 |
| 5 | Live IoT | NOT started, will not be claimed: hardware and separate validation | hardware |
| - | SHAP | not added: no claim needs it | - |

Rules stay: chronological splits, no leakage, no fabricated claims, water-crate sensors are proxies, no universal 8 degC threshold.
