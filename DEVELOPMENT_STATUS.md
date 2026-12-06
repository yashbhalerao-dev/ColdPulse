# Development Status

**Current version:** v0.1 (Repository Foundation and Dataset Audit) — **code pushed to GitHub; real-data audit NOT yet run.**

## Completed
- Public repo https://github.com/yashbhalerao-dev/ColdPulse populated via the GitHub connector (commits 1ef9d02, 9f9e987, 315204a, plus the docs commit that follows them).
- Project structure, README, LICENSE (MIT), .gitignore, pyproject/requirements, docs skeleton.
- Reproducible download script with md5 verification (md5 values copied from the Zenodo record page).
- Loader, audit metrics, plots, report generator, runner.
- Tests: 21 passed in the authoring sandbox (Python 3.12, pandas 3.0.6) using synthetic fixtures only.

## Incomplete (must be done before v0.1 is accepted)
- [ ] Run `python scripts/download_dataset.py` on a real machine and confirm all md5 checks pass.
- [ ] Run `python scripts/run_audit.py`; review outputs; commit `reports/` and `docs/DATASET_AUDIT_REPORT.md`.
- [ ] Complete the "TEAM TO COMPLETE" section of the audit report (sensor placement mapping, event labels,
      target candidate, threshold decision).
- [ ] Verify tests on Python 3.11 / Windows (authoring sandbox used Python 3.12).
- [ ] Fresh-clone check of the README instructions.

## Known issues / risks
- The authoring sandbox cannot reach zenodo.org, so the real dataset has not been inspected by Claude. Everything about
  its file layout comes from the Zenodo record page only.
- Raw file layout inside the zips is unverified; the loader discovers `*.csv` recursively and expects a folder named
  `Raw` / `Preprocessed` under `data/raw/extracted/`. If the zip structure differs, adjust `SOURCE_DIRS` in
  `src/coldpulse/audit/run.py`.
- The structure of `experiment_actions.csv` / `overview.csv` has not been inspected; the audit reports it generically.
- Zenodo lists the record as modified 2026-02-24 after the metadata snapshot we used; an md5 mismatch would indicate changed files.

## Latest Git commit
See `git log -1` on `main` (the status file cannot contain the hash of the commit that contains it).
