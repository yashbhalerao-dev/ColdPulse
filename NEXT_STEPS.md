# Next Steps

## Resume rule (for any new session)
1. Read this file, `DEVELOPMENT_STATUS.md`, `docs/TECHNICAL_DECISIONS.md`; run `git log -5` (or list commits via the GitHub connector).
2. Get the dataset into the sandbox: list `data/external/zenodo_15130001` on branch `dataset-cache` with the GitHub connector, `curl` each `download_url`
   (tokenised raw.githubusercontent.com links), place the files in `data/raw`. Zips are byte-identical to Zenodo; for the two CSVs convert LF to CRLF
   (`sed 's/\r$//; s/$/\r/'`) to restore the published md5. Then `python scripts/download_dataset.py --files Raw.zip Preprocessed.zip experiment_actions.csv overview.csv`.
3. `pip install -r requirements.txt`, `pytest`, `python scripts/run_v02.py`, `python scripts/run_v03.py`.

## Team (PowerShell) — to reproduce everything locally
```powershell
git pull
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
python scripts/run_v02.py
python scripts/run_v03.py
python scripts/run_v04.py --targets SENSOR07    # about 3 min per target on one core; then SENSOR08, SENSOR02, and --resolution-experiment
```

## Claude's next item: v0.5 (research evaluation)
- `coldpulse/evaluation/`: paired block bootstrap (blocks = door intervals / hours) for MAE differences (e.g. pgrl vs xgb_delta vs persistence); rolling-origin folds by day.
- Event-level: forecast-based threshold alarms at 8 and 10 degC on SENSOR07 (true up-crossings >= 5 min); precision/recall, false-alarm rate, lead time. No claim unless events support it.
- Sensitivity: tree cap 1500, door timestamps shifted +-5 min, with/without events.
- Error analysis by horizon, regime and door phase; tables (markdown) and a few small SVG figures; `scripts/run_v05.py`; `docs/MODEL_EVALUATION_REPORT.md`.
- Then v0.6: Streamlit app reading datasets/models via the pipeline (models retrained or loaded from `models/`).
