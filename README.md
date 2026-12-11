# ColdPulse

Research project: 5-30 minute temperature forecasting in a cold-storage room under door-opening disturbances, comparing persistence, Newton-cooling physics, XGBoost and Physics-Guided Residual Learning (PGRL), with a Streamlit historical-replay app.

**Team NeuroSquad**: Yash Bhalerao, Aarti Jaiswal, Lina Dhande, Vaibhav Khandare
**Guide:** Prof. Gopal Deshmukh | Vishwakarma Institute of Technology (VIT), Pune

> Version 2.0.0 (software scope complete, not deployed; data/hardware-dependent directions documented, not implemented). Status: see `PROJECT_STATUS.md`. Software-only: published historical data and replay, **not** live IoT monitoring.

## Run the app (Windows PowerShell, Python 3.11 or newer)
```powershell
git clone https://github.com/yashbhalerao-dev/ColdPulse.git
cd ColdPulse
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/download_dataset.py
streamlit run app/streamlit_app.py
```
The first replay trains the models, which takes a few minutes. The Forecast Lab needs `python scripts/export_preds.py SENSOR07` once.
Always use the same Python for pip and streamlit (`python -m pip install -r requirements.txt`, `python -m streamlit run app/streamlit_app.py`). `scikit-learn` is required by XGBoost's sklearn API.

Tests: `PYTHONPATH=src pytest` (PowerShell: `$env:PYTHONPATH="src"; pytest`). 98 tests; real-data tests are skipped without the dataset.

## Architecture and models
Newton's law of cooling gives a physical base forecast; XGBoost predicts the base's error (PGRL = Physics-Guided Residual Learning; the v1.1 brief wrote "Physics-Grounded", the manuscript and literature use "Physics-Guided"). Baselines: persistence, XGBoost on the level, XGBoost on the change from persistence. Features are causal; splits are chronological 60/20/20 with a 60-min gap at each boundary; model choice uses validation only.

## App pages (v1.1)
| Page | Content |
|---|---|
| Overview | dataset, targets, models, local data status, key committed MAE results |
| Dataset quality and explorer | CSV/ZIP import, sensor inventory, missingness, gaps, outlier flags, interactive plots with door markers, event analysis |
| Forecast Lab | Persistence, Newton, XGBoost, PGRL on the test split, per-horizon MAE/RMSE, door markers, CSV/chart downloads |
| Replay and alerts | causal replay, play/pause/step, forecast-based risk state, alert history CSV |
| Model evaluation: results / statistics | MAE and RMSE by horizon, quiet vs disturbance, ablations, bootstrap, alarms, rolling origin |
| Methodology and limitations | method, attribution, limits |
| Export | ZIP of committed reports, figures, manuscript draft and SHA-256 checksums |

v2.0 additions: **Prediction intervals** page (split-conformal, `python scripts/run_intervals.py`; result: they **under-cover** on the test split, 72 % at 5 min and 54-71 % in door periods versus 90 % nominal, so they are experimental and not calibrated) and an optional local SQLite alert history on the replay page (`data/alerts.sqlite`, git-ignored).
Not implemented, needs resources that are not in this repository: additional datasets and multi-room/site testing (licensed data + new audits), product-specific thermal models (measurements), live IoT (hardware + separate validation), SHAP (not needed for any claim). See `docs/ROADMAP.md`.

## Known limitations
One 9-day experiment, one room; about 9 door openings in the test period; door Start/End meaning inferred; thresholds experimental (no universal 8 degC); water-crate sensors are thermal-mass proxies; Forecast Lab and replay use SENSOR07; real Zenodo download from the Cloud is untested.

## Reproduce the results
```powershell
pytest
python scripts/run_audit.py
python scripts/run_v02.py
python scripts/run_v03.py
python scripts/run_v04.py
python scripts/export_preds.py        # per-row predictions needed by v0.5
foreach ($p in "bootstrap","alarms","rolling","sensitivity","phase") { python scripts/run_v05.py --part $p }
python scripts/make_figures.py         # paper figures (SVG) from the committed tables only
```
To check a re-run against the committed numbers without overwriting them:
```powershell
python scripts/run_v04.py --targets SENSOR07 --out-dir regen/models --model-dir regen/m
python scripts/check_reproduction.py regen/models/MODEL_RESULTS.md reports/models/MODEL_RESULTS.md
```

## What the evidence supports (one 9-day experiment)
- `xgb_delta` and `pgrl_newton` beat persistence at 15 minutes (SENSOR07 and SENSOR08, all rows; block-bootstrap interval excludes 0).
- At 30 minutes over all rows the improvement is not established.
- The physical prior gives no consistent benefit over a residual model without it.
- No claim of generalisation to other rooms. Temperature thresholds are experimental, not safety limits.

Claim-by-claim evidence: `docs/PAPER_EVIDENCE.md`; figures: `reports/figures/paper_*.svg`. Details: `reports/evaluation/EVALUATION_RESULTS.md`, `docs/MODEL_EVALUATION_REPORT.md`, `docs/RESEARCH_GAP.md`.

## Roadmap
- **v1.0.1** (done): scikit-learn dependency fix, manuscript and method-page text fixes, all-pages test, full suite on real data.
- **v1.1** (code complete): the eight modules above. Pending: manuscript figures 2-4, release archive, team deployment.
- **v2.0** (software part done; rest needs new data/hardware): multi-room/multi-site generalisation, additional datasets with fresh audits, product-specific thermal models with defensible assumptions, time-series prediction intervals, separately validated live IoT, new methods or targets with new experiments and manuscript.

Full scope, priorities and next-session instructions: `docs/ROADMAP.md`.

## Layout
```
app/            Streamlit pages
configs/        dataset, audit and preprocessing settings
docs/           reports, research notes, technical decisions
reports/        committed result summaries
scripts/        download, pipeline and export scripts
src/coldpulse/  package
tests/          pytest suite
```

## Dataset (not stored on `main`)
Henrichs, E., Stoll, F., Krupitzer, C. (2025). *Temperature and Humidity Time Series of Cold Storage Room Monitoring.* Zenodo. https://doi.org/10.5281/zenodo.15130001, **CC BY 4.0**. Related paper DOI 10.1109/ACSOS-C66519.2025.00033.

## Licence
Original code: MIT (see `LICENSE`). The dataset keeps its own licence and attribution.
