# ColdPulse

Research project: 5-30 minute temperature forecasting in a cold-storage room under door-opening disturbances, comparing persistence, Newton-cooling physics, XGBoost and Physics-Guided Residual Learning (PGRL), with a Streamlit historical-replay app.

**Team NeuroSquad**: Yash Bhalerao, Aarti Jaiswal, Lina Dhande, Vaibhav Khandare
**Guide:** Prof. Gopal Deshmukh | Vishwakarma Institute of Technology (VIT), Pune

> Version 1.0.0. Status: see `PROJECT_STATUS.md`. Software-only: published historical data and replay, **not** live IoT monitoring.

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
The first replay trains the models, which takes a few minutes.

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
- **v1.0.1** (pending): remaining text fixes, full test run, app workflow checks.
- **v1.1** (pending): complete the eight modules (Overview, Dataset Quality, Historical Explorer, Forecast Lab, Replay & Alerts, Model Evaluation, Methodology, Export), tests, manuscript figures.
- **v2.0** (future, not started): multi-room data, new datasets, better thermal models, uncertainty intervals, separately validated IoT.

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
