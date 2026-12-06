# Next Steps

## To finish v0.1 (do in this order)
```powershell
cd ColdPulse
.\.venv\Scripts\Activate.ps1
pytest
python scripts/download_dataset.py
python scripts/run_audit.py
```
1. If the download reports an md5 mismatch, stop and inspect (see docs/RESEARCH_NOTES.md).
2. If `run_audit.py` says it cannot find `Raw`/`Preprocessed`, list `data\raw\extracted` and fix `SOURCE_DIRS`.
3. Open `docs/DATASET_AUDIT_REPORT.md`; share its contents (or the `reports/audit/*.csv`) so findings can be reviewed.
4. Fill the "TEAM TO COMPLETE" section; commit `reports/` and the report.
5. Update DEVELOPMENT_STATUS.md with the real commit hash and test result; tag `v0.1.0`.

## Acceptance criteria for v0.1
Fresh clone sets up; audit runs on the real download; findings documented; no fabricated results; changes pushed.

## Then (v0.2, only after approval)
Timestamp alignment, missing-data policy, target-sensor choice (needs your approval — it changes methodology),
resampling decision (5 s raw vs. coarser), chronological split definition, leakage tests.
