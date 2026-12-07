# Changelog

## [0.2.0] — code complete (real-data run pending)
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
