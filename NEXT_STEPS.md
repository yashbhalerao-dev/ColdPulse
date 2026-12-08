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
```

## Claude's next item: v0.4 (XGBoost and PGRL)
- Add `xgboost`, `scikit-learn`, `joblib` to requirements when used.
- Models per target and horizon: persistence; XGBoost-only (features -> y); PGRL (physics base from `physics_door` or the selected physics model + XGBoost on y - physics).
- Hyper-parameters: small grid chosen on validation only; fixed seed; early stopping on validation; retrain on train only (test untouched).
- Resolution/aggregation selection on a COMMON target (1-min-mean target at minute boundaries) so 5 s and 1 min models are comparable.
- Ablations: with/without door-event features; with/without reference sensors.
- Artefacts: models as XGBoost JSON (text, version-stable) + metadata JSON; `scripts/run_v04.py`; `reports/models/MODEL_RESULTS.md`.
