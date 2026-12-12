# Changelog

## [2.0.3] — session 12 (Cloud usability)
- Shared `dataset_download_button` (`src/coldpulse/app/dataset_button.py`) on Replay, Dataset explorer and Forecast Lab: on Streamlit Cloud (no `data/` folder) these pages now show a download button instead of a red error.
- `reports/models/parts/preds_SENSOR07.csv.gz` (4.7 MB) committed (force-added, `.gitignore` note) so the Forecast Lab works on Cloud after the dataset download.

## [2.0.2] — session 12 (Streamlit Cloud fix)
- Fixed `ModuleNotFoundError: No module named 'app'` on Streamlit Cloud after the sand-theme commit `54be105`: views imported `app.theme` but Cloud only puts `app/` on `sys.path`. Every page now adds the repo root and `src/` itself before `from app.theme import inject_theme`; entry point no longer uses a bare `from theme import`. Test `test_theme_import_works_on_streamlit_cloud`; all 9 pages opened without `PYTHONPATH` from another working directory.

## [2.0.1] — session 11 (manuscript and figures)
- `scripts/make_data_figures.py`: Figures 2-4 (`reports/figures/paper_fig{2_sensor_coverage,3_target_timeline,4_pred_vs_actual}.svg`), deterministic, checked by test when data is present.
- `paper/MANUSCRIPT.md` draft v1.1: author block, Figures 2-4, exploratory interval result (Table 6, matches `INTERVAL_RESULTS.md`, tested), limitation on intervals, figure status; [9] wording restored to the source ("cease to hold").
- `paper/REFERENCES.md`: [3] and [9] verified on publisher/PMLR pages; [2] and [4] existence only.
- Sensor layout map NOT drawn (no verified positions, no permission to reuse the authors' sketch).

## [2.0.0] — session 10
### Added
- Split-conformal prediction intervals (experimental) with measured test coverage: `src/coldpulse/uncertainty/conformal.py`, `scripts/run_intervals.py`, `reports/uncertainty/INTERVAL_RESULTS.md`, page "Prediction intervals (v2.0)". Result: under-coverage, reported as a negative finding.
- Optional local SQLite alert history on the replay page (`src/coldpulse/app/alerts_db.py`); tests `test_uncertainty.py`.
- v2.0 roadmap with status per direction (`docs/ROADMAP.md`).
### Not done (needs data or hardware): multi-site datasets, product-specific thermal models, live IoT.

## [1.1.0] — 2026-12-11/12, session 9 (98 tests pass on real data)
### Added
- Overview with committed key results and local data status; Model evaluation page: MAE and RMSE by horizon, quiet vs disturbance chart (`horizon_metrics` in `app/results.py`).
- Events tab (door count, logged intervals, per-day chart, CSV); Forecast Lab all-horizon MAE/RMSE chart, table and CSV; wider Export ZIP (audit, quality, physics, model reports).
- Navigation names follow the brief (Replay and alerts, Model evaluation, Methodology).
- Tests: `test_dependencies.py`, `test_app_pages.py` (all 8 pages), horizon metrics, event summary.
### Fixed (v1.0.1)
- `scikit-learn` missing from `requirements.txt`/`pyproject.toml`: the replay page showed "sklearn needs to be installed".
- Manuscript: SENSOR04 role, wording of reference [9]; method page purge wording (60-min boundary gap).
### Earlier in this cycle (sessions 8)
### Added
- Pages: Overview, Dataset quality and explorer (CSV/ZIP import), Forecast Lab (door markers, CSV and chart downloads), Export (report ZIP with checksums).
- `docs/ROADMAP.md` with the v2.0 directions; tests `test_quality.py`, `test_export.py`, `test_lab.py`.
### Fixed
- Package version said 0.1.0; now 1.0.0.
- `docs/PAPER_EVIDENCE.md`: purge gap is 60 min per boundary.

## [1.0.0] — code complete
- Paper figures `reports/figures/paper_*.svg` committed; `make_figures.py` output is now byte-identical across runs (no embedded date); test checks committed figures against the tables; `.gitattributes` keeps SVGs LF.
- `.gitignore`: `data/external/` (local copy of the dataset-cache branch).
- Deployment check: headless app health `ok`, replay peak RAM about 410 MB.

## [0.9.0] — release candidate
### Added
- `scripts/make_figures.py`: paper figures (`reports/figures/paper_*.svg`) drawn only from the committed result tables.
- `scripts/check_reproduction.py`: cell-by-cell comparison of a re-run report with the committed one (v0.4 SENSOR07: 202 cells agree).
- `docs/PAPER_EVIDENCE.md` (claims, evidence, what must not be claimed), `docs/RELEASE_CHECKLIST.md` (incl. security review).
- Tests: figure script, reproduction checker, real-data split-size regression (88 total).
### Fixed
- Replay page explains a corrupt sensor CSV instead of showing a traceback.
- Rolling-origin caption on the evaluation page stated the exceptions too broadly.

## [0.6.0-0.8.0] — app, reliability, deployment preparation
- Four-page Streamlit app (replay, committed v0.4 results, committed v0.5 evaluation, method); AppTests.
- `scripts/export_preds.py` (v0.5 reproducible), README rewrite, `.streamlit/config.toml`, `docs/DEMO.md`, `docs/DEPLOYMENT.md`, verified-download button.

## [0.4.0-0.5.0] — models and statistical evaluation
- XGBoost and PGRL families, ablations, resolution experiment; block bootstrap, alarms, rolling origin, sensitivity, door-phase analysis.

## [0.3.0] — physics model (real-data results)
### Added
- `coldpulse.physics`: Newton cooling with optional affine boundary and door-open forcing; closed form verified against `scipy` ODE integration;
  training-only least-squares fitting; implied-time-constant consistency diagnostic.
- `coldpulse.evaluation.metrics`: MAE/RMSE/R2/bias, identical-row comparison across models, slices (all, disturbance, quiet, in_room, out_of_room), skill vs persistence.
- `coldpulse.experiments.common`, `scripts/run_v03.py`, `reports/physics/PHYSICS_RESULTS.md`, `docs/PHYSICS_MODEL_REPORT.md`.
- Dataset feature `lbl_out_of_room_inferred` (evaluation label, causal, data-inferred).
### Fixed
- Logger CSV discovery is case-insensitive (the real files are `SENSORnn.CSV`; found when running on Linux).
- 57 tests pass.

## [0.2.0] — accepted (team run and independent reproduction on the real dataset)
### Added
- `coldpulse.preprocess`: raw-preserving right-labelled resampling (5 s / 1 min mean / 1 min median), common-window alignment,
  causal feature builder (lags, rolling stats, reference-sensor features), door-state features, 5-30 min targets,
  disturbance evaluation label, purged chronological train/val/test split.
- Leakage check (feature equality after deleting the future) and raw-vs-preprocessed cross-check.
- Threshold applicability table and data-inferred high-temperature segment investigation.
- `scripts/run_v02.py`, `configs/preprocess.json`; docs `RESEARCH_GAP.md`, `AUDIT_REVIEW.md`, updated decisions and notes.
- 18 new tests (41 total, all passing in the authoring sandbox).

## [0.1.0] — accepted (audit run on the real dataset 2026-12-07; all file md5 matched)
### Added
- Repository foundation: README, LICENSE (MIT, code only), .gitignore, pyproject, requirements.
- `configs/dataset.json` with Zenodo 15130001 provenance, licence and per-file md5 values.
- `scripts/download_dataset.py`: md5-verified, idempotent download with zip-slip-safe extraction.
- Tolerant logger-CSV loader (repeated headers, decimal comma, NaN rows) and schema-agnostic table summary.
- Audit pipeline: per-sensor coverage, sampling intervals, gaps, longest continuous segment, physical-range
  checks, exploratory (experimental) threshold-crossing events, descriptive target-candidate table, figures,
  auto-generated `docs/DATASET_AUDIT_REPORT.md`.
- 21 pytest tests (synthetic fixtures only).
### Fixed (found by testing on the real, md5-verified `experiment_actions.csv`)
- Action-log timestamps are now built from `Date` + `Start Time`; time-only columns are never parsed as dates.
- Timeline plot shades `Door opened` intervals, marks `Products in/out` and `Begin/End`; report lists per-action counts and durations.
- Tests: 23 passing (added real-layout and time-only-column tests).
