# Development Status

**Current version:** v0.1 (Repository Foundation and Dataset Audit) — **code pushed to GitHub; audit on the logger CSVs NOT yet run.**

## Completed
- Public repo https://github.com/yashbhalerao-dev/ColdPulse populated through the GitHub connector (see `git log`).
- Project structure, README, LICENSE (MIT), .gitignore, pyproject/requirements, docs skeleton.
- Reproducible download script with md5 verification (md5 values copied from the Zenodo record page).
- Loader, audit metrics, plots, report generator, runner.
- Action log (`experiment_actions.csv`) inspected for real: content reconstructed and md5-verified; facts in `docs/RESEARCH_NOTES.md`.
- Dataset documentation read: Zenodo record, `overview.csv` (authors' statistics) and the open-access journal article
  (sensor roles: Sensors 1–2 movable in water crates, Sensors 3–9 fixed).
- Tests: 23 passed in the authoring sandbox (Python 3.12, pandas 3.0.6), synthetic fixtures plus the real action-log layout.

## Incomplete (must be done before v0.1 is accepted)
- [ ] Run `python scripts/download_dataset.py` on a real machine and confirm all md5 checks pass.
- [ ] Run `python scripts/run_audit.py`; review outputs; commit `reports/` and `docs/DATASET_AUDIT_REPORT.md`.
- [ ] Complete the "TEAM TO COMPLETE" section of the audit report.
- [ ] Verify tests on Python 3.11 / Windows (authoring sandbox used Python 3.12).
- [ ] Fresh-clone check of the README instructions.

## Known issues / risks
- The authoring sandbox cannot download from zenodo.org, so the logger CSVs (Raw.zip, Preprocessed.zip) have not been opened by Claude.
  The folder layout inside the zips is unverified: the loader expects a folder named `Raw` / `Preprocessed` under
  `data/raw/extracted/` and uses file names as sensor ids. If the layout differs, adjust `SOURCE_DIRS` in `src/coldpulse/audit/run.py`.
- The action log has no sensor-movement rows, so relocation periods of Sensors 1 and 2 are not logged there.
- `overview.csv` statistics are not yet cross-checked against the logger files.
- Zenodo lists the record as modified 2026-02-24; an md5 mismatch on download would mean the files changed.

## Latest Git commit
See `git log -1` on `main` (a status file cannot contain the hash of the commit that contains it).
