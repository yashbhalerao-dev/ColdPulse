# ColdPulse

Research project: 5-30 minute temperature forecasting in a cold-storage room under door-opening disturbances. It compares persistence, Newton-cooling physics, XGBoost and Physics-Guided Residual Learning (PGRL), and ships a Streamlit app for **historical replay and offline analysis**.

**Team NeuroSquad**: Yash Bhalerao, Aarti Jaiswal, Lina Dhande, Vaibhav Khandare
**Guide:** Prof. Gopal Deshmukh | Vishwakarma Institute of Technology (VIT), Pune

> **Version 2.0.3.** Software scope complete and tested (101 tests). Not deployed. Software-only: published historical data and replay, **not** live IoT monitoring, and **not** a food-safety or pharmaceutical validation system.

## Status
| Area | Status |
|---|---|
| Audit, preprocessing, physics, models, evaluation (v0.1-v0.5) | done, re-run and matched cell by cell |
| Streamlit app, 9 pages (v0.6-v1.1) | done |
| Bug-fix release (v1.0.1), all modules (v1.1) | done |
| v2.0: prediction intervals (experimental), local SQLite alert history | done; intervals **under-cover** (see below) |
| Paper figures: architecture (Fig. 1), data figures 2-4, three result figures | committed (Fig. 2 shows sensor coverage instead of a layout map: positions are not verified) |
| Manuscript draft v1.1 (abstract to conclusion, Tables 1-6, Figures 1-4, references) | finished as a draft; team must confirm author order/contacts, venue template, similarity check, literature search; references [2] and [4] to re-verify in a browser |
| Release archive | pending |
| Streamlit Cloud deployment | pending, needs the team's login |
| v2.0 directions needing new data or hardware | documented in `docs/ROADMAP.md`, not implemented |

Details and next-session instructions: `PROJECT_STATUS.md`, `CONTINUATION_LOG.md`, `docs/ROADMAP.md`.

## Quick start (Windows PowerShell, Python 3.11 or newer)
```powershell
git clone https://github.com/yashbhalerao-dev/ColdPulse.git
cd ColdPulse
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/download_dataset.py
python scripts/export_preds.py SENSOR07      # once; needed by Forecast Lab and Prediction intervals
python -m streamlit run app/streamlit_app.py
```
- Use `python -m pip` and `python -m streamlit` so both use the same Python. `scikit-learn` is required by XGBoost's sklearn API; install **scikit-learn**, not `sklearn`.
- The first replay trains the models (about 2 minutes, about 400 MB RAM).
- Tests: `$env:PYTHONPATH="src"; pytest` (Linux/macOS: `PYTHONPATH=src pytest`). Real-data tests are skipped when the dataset is missing.

## Method
Newton's law of cooling gives a physical base forecast; XGBoost predicts the base's error (PGRL). Baselines: persistence, XGBoost on the level (`xgb_direct`), XGBoost on the change from persistence (`xgb_delta`), Newton and door-forced physics.
- Targets: SENSOR07 (primary), SENSOR08 (comparison), SENSOR02 (movable water crate: a thermal-mass proxy, not a product-core reading). Horizons 5, 10, 15, 20, 30 min.
- Right-labelled 1-min means; a minute with under 75 % of its readings is missing, never imputed. Causal features only.
- Chronological 60/20/20 split, no random split. An origin is kept only if its 30-min look-back and 30-min horizon lie inside its split (60-min gap at each boundary). Parameters on train, model choice on validation, test used for reporting.
- Evaluation on identical rows: MAE and RMSE by horizon, quiet vs door-disturbance rows, paired block bootstrap, rolling origin, sensitivity to door-time errors, threshold alarms (thresholds are experimental, there is no universal 8 °C limit).
- The v1.1 brief wrote "Physics-Grounded"; the manuscript and literature use **Physics-Guided**, which this repo keeps.

## App pages
| Page | Content |
|---|---|
| Overview | dataset, targets, models, local data status, key committed results |
| Dataset quality and explorer | CSV/ZIP import, sensor inventory, missingness, gaps, outlier flags, interactive plots with door markers, Events tab |
| Forecast Lab | Persistence, Newton, XGBoost, PGRL on the test split; per-horizon MAE/RMSE; door markers; CSV/chart downloads |
| Replay and alerts | causal replay, play/pause/step, forecast risk state, alert history CSV, optional local SQLite history (`data/alerts.sqlite`, git-ignored) |
| Model evaluation: results | MAE/RMSE by horizon, quiet vs disturbance, selection, ablations, resolution |
| Model evaluation: statistics | bootstrap, alarms, rolling origin, sensitivity, door phase |
| Prediction intervals (v2.0) | experimental split-conformal intervals with measured coverage |
| Methodology and limitations | method, attribution, limits |
| Export | ZIP of committed reports, figures, manuscript draft with SHA-256 checksums |

## What the evidence supports (one 9-day experiment)
- `xgb_delta` and `pgrl_newton` beat persistence at 15 min (SENSOR07 and SENSOR08, all rows; block-bootstrap interval excludes 0). SENSOR07 MAE: 0.271 (persistence), 0.228 (`xgb_delta`), 0.224 (`pgrl_newton`).
- At 30 min over all rows no improvement is established.
- The physical prior gives **no consistent benefit** over a residual model without it; on SENSOR08 at 30 min PGRL is worse than `xgb_delta`.
- Prediction intervals (v2.0, SENSOR07, `pgrl_newton`, nominal 90 %): split-conformal intervals calibrated on validation **under-cover** on test: 72 % at 5 min, 87 % at 15 min, 83 % at 30 min, and 54-71 % in door-disturbance rows. They are not calibrated and must not be used as safety margins.
- No claim of generalisation to other rooms, products or sites.

Claim-by-claim evidence: `docs/PAPER_EVIDENCE.md`. Results: `reports/models/`, `reports/evaluation/`, `reports/uncertainty/`, figures `reports/figures/paper_*.svg`.

## Reproduce the results
```powershell
$env:PYTHONPATH = "src"
pytest
python scripts/run_audit.py
python scripts/run_v02.py
python scripts/run_v03.py
python scripts/run_v04.py
python scripts/export_preds.py
foreach ($p in "bootstrap","alarms","rolling","sensitivity","phase") { python scripts/run_v05.py --part $p }
python scripts/make_paper_tables.py     # MAE and RMSE tables
python scripts/make_figures.py          # paper figures (SVG) from the committed tables only
python scripts/make_data_figures.py     # paper figures 2-4 (needs dataset and export_preds.py)
python scripts/run_intervals.py         # v2.0 interval experiment
```
Check a re-run against the committed numbers without overwriting them:
```powershell
python scripts/run_v04.py --targets SENSOR07 --out-dir regen/models --model-dir regen/m
python scripts/check_reproduction.py regen/models/MODEL_RESULTS.md reports/models/MODEL_RESULTS.md
```

## Known limitations
- One 9-day experiment, one cold room, about 9 door openings in the test period (6-7 independent blocks): results are small-sample.
- Door Start/End meaning is inferred from the action log; a real system needs a door signal.
- Thresholds are experimental settings. Water-crate sensors are thermal-mass proxies.
- Replay and Forecast Lab use SENSOR07; the app is a historical replay, not live monitoring.
- The Streamlit Cloud deployment and the in-app Zenodo download on the Cloud are untested.
- Play/pause on the replay page is tested through its step logic, not by browser clicks.

## Roadmap
- **v1.x (done):** bug fixes, eight product modules, reproducibility, documentation.
- **v2.0 (software part done):** prediction intervals (experimental, under-cover), SQLite alert history.
- **Future, needs resources not in this repo:** additional datasets and multi-room/site generalisation (licensed data, fresh audits), product-specific thermal models (measurements), adaptive/blocked conformal intervals on longer series, separately validated live IoT, new methods or targets with new experiments and manuscript. These are directions, not promises.
- **Pending housekeeping:** team items for the manuscript (author order and contacts, venue template, similarity check, systematic literature search, re-verify references [2] and [4]), release archive, team Streamlit deployment.

Full priorities and dependencies: `docs/ROADMAP.md`.

## Layout
```
app/            Streamlit entry point and pages (app/views)
configs/        dataset, audit and preprocessing settings
docs/           reports, research notes, technical decisions, roadmap, deployment
paper/          manuscript draft, references, figures
reports/        committed result summaries and figures
scripts/        download, pipeline, export and experiment scripts
src/coldpulse/  package (data, preprocess, physics, models, evaluation, uncertainty, app helpers)
tests/          pytest suite
```

## Dataset (not stored on `main`)
Henrichs, E., Stoll, F., Krupitzer, C. (2025). *Temperature and Humidity Time Series of Cold Storage Room Monitoring.* Zenodo. https://doi.org/10.5281/zenodo.15130001, **CC BY 4.0**. Related paper DOI 10.1109/ACSOS-C66519.2025.00033. The raw data stays on branch `dataset-cache` and is never modified.

## Licence
Original code: MIT (see `LICENSE`). The dataset keeps its own licence and attribution.
