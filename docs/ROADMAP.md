# ColdPulse roadmap and handover

## Status at commit 128b663 (v1.0.1 and v1.1 NOT complete)
Added: Overview, Dataset quality and explorer, Export (ZIP report); purge wording fixed in PAPER_EVIDENCE. New tests (2) and page smoke tests passed in an isolated sandbox. Full suite, real data and full app navigation NOT run.

## Next session
Use a full clone with the dataset (see CONTINUATION_LOG section 5).
1. `PYTHONPATH=src pytest`; run the app; check every page, model loading, replay, downloads.
2. MANUSCRIPT: SENSOR04 is "fixed; not used as target or reference"; section 2 "fail" -> "need care".
3. Forecast Lab (multi-horizon, four model comparison).
4. Replay & Alerts: audit existing replay; add missing play/pause/step, risk states, alert history.
5. Explorer door markers; forecast/evaluation CSV and chart exports; missing paper figures.
6. Check PGRL wording in the manuscript (repo uses "Physics-Guided").
7. Update CONTINUATION_LOG, CHANGELOG, DEPLOYMENT, README; then set 1.0.1 / 1.1.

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
