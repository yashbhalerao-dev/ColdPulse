# Next Steps

## A. Finish v0.2 (team, PowerShell)
```powershell
cd ColdPulse
git pull
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
python scripts/run_v02.py
git add reports/preprocessing docs/DATA_QUALITY_REPORT.md
git commit -m "v0.2: real-data preprocessing run and data quality report"
git push
```
Expected: tests pass; `docs/DATA_QUALITY_REPORT.md` with the cross-check table, dataset summaries (5s, 1min_mean, 1min_median for SENSOR07,
SENSOR02, SENSOR08), leakage checks (`passed: True`), threshold applicability and high-temperature segments.
Processed datasets are written to `data/processed/*.csv.gz` (git-ignored).

## B. Optional: let Claude run experiments on the real data
Claude's sandbox cannot reach Zenodo. Experiments (v0.3–v0.5) are much faster to iterate if Claude can read the data:
1. Make the repository public (Settings -> General -> Danger zone -> Change visibility).
2. Put the dataset on a separate branch so `main` stays clean (CC BY 4.0 allows redistribution with attribution):
```powershell
git switch --orphan dataset-cache
Copy-Item data\raw\Raw.zip, data\raw\Preprocessed.zip, data\raw\experiment_actions.csv, data\raw\overview.csv .
git add Raw.zip Preprocessed.zip experiment_actions.csv overview.csv
git commit -m "Dataset cache: Zenodo 10.5281/zenodo.15130001 (CC BY 4.0)"
git push -u origin dataset-cache
git switch main
```
Without this, the team runs each experiment command and commits the result files; Claude reads them through GitHub.

## C. Claude's next build items (no data needed to write them)
- v0.3: `src/coldpulse/physics/` Newton cooling, tau estimation (training split only), physics-only forecasts, unit tests, `configs/physics.json`.
- v0.4: baselines (persistence, XGBoost-only), PGRL residual model, model artefacts, `scripts/run_v04.py`.
Resume rule: read this file, DEVELOPMENT_STATUS.md, `git log`, run `pytest`, continue.
