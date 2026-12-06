# Next Steps

## To finish v0.1 (do in this order)
```powershell
cd ColdPulse
git pull
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
python scripts/download_dataset.py
python scripts/run_audit.py
```
1. If the download reports an md5 mismatch, stop and send the message (the Zenodo files may have changed).
2. If `run_audit.py` cannot find `Raw` / `Preprocessed`, send the output of `Get-ChildItem data\raw\extracted -Recurse | Select-Object -First 40`.
3. Send `docs/DATASET_AUDIT_REPORT.md` (or the `reports/audit/*/sensor_summary.csv` files) so the real findings can be reviewed and the
   report's "TEAM TO COMPLETE" section filled in.
4. Commit `reports/` and the report; tag `v0.1.0`.

## Decisions needed from the team before v0.2 (they change the methodology)
1. **Prediction target.** Candidate for the water-crate thermal-mass proxy: Sensor 2 (complete record) — but it was taken out of the cold
   room repeatedly, and relocation times are not logged. Alternatives: a fixed, complete sensor (6, 7 or 8), or Sensor 1 (1 h 20 min gap).
2. **Handling of relocation periods** of Sensors 1/2 (exclude, detect from data and label as inferred, or model separately).
3. **Resampling** from 5 s to a coarser step (for example 1 min) so 5–30 min horizons become 5–30 steps.

## Acceptance criteria for v0.1
Fresh clone sets up; audit runs on the real download; findings documented; no fabricated results; changes pushed.
