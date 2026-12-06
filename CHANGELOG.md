# Changelog

## [0.1.0] — in progress (code complete; awaiting real-data audit run)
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
### Not yet done
- The audit has not been run on the real dataset (sandbox had no access to zenodo.org).
