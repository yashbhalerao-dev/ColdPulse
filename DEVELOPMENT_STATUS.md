# Development Status

**Current version:** v0.2 (Data Engineering and Preprocessing) — **code complete and pushed; real-data run NOT yet done.**
**v0.1:** accepted — the audit ran on the real dataset (2026-12-07), all 8 files matched their md5; review in `docs/AUDIT_REVIEW.md`.

## Latest commits (main)
- v0.2 implementation: `4bd38e8` (preprocessing library) and `70994b3` (driver, config, tests). Later commits are documentation only;
  run `git log -3` for the newest hash.
- Environment used for tests: Python 3.12, pandas 3.0.6, numpy 2.5 (sandbox); the team's audit ran on Python 3.12.10 / pandas 3.1.2.

## Completed
- v0.1 repository foundation, download script, audit, audit report (real).
- v0.2 library: `src/coldpulse/preprocess/` — series (right-labelled resampling, no imputation), events (causal door features),
  features (lags/rolling/reference/targets 5–30 min), splits (60/20/20 chronological with purge), dataset (build, summary,
  leakage check), quality (raw-vs-preprocessed cross-check, threshold applicability), investigate (high-temperature segments),
  run (driver + data-quality report).
- 41 pytest tests pass (synthetic data only; one test proves the leakage check catches a deliberately leaky feature).
- Research docs: `RESEARCH_GAP.md`, `AUDIT_REVIEW.md`, `RESEARCH_NOTES.md`, `TECHNICAL_DECISIONS.md` (decisions 1–17).

## Incomplete (v0.2 acceptance needs these)
- [ ] Run `python scripts/run_v02.py` on the real data and commit `reports/preprocessing/` and `docs/DATA_QUALITY_REPORT.md`.
- [ ] Confirm all leakage checks pass on real data and the raw-vs-preprocessed cross-check shows no value without a raw counterpart.
- [ ] Confirm split sizes and the number of door events per split are sufficient (see report section 3).

## Known issues / risks
- Claude's sandbox cannot download from zenodo.org and the repo is private, so real-data runs are executed by the team (or in Claude's
  sandbox if the dataset is made available there, see NEXT_STEPS). No result in the repo comes from synthetic data.
- Door Start/End semantics are inferred from structure (contiguous intervals), not from documentation.
- Test split contains the last ~20 % of the record (about 2024-09-09 afternoon to 09-11): few door events, so event-level
  statistics will be limited and must be reported with that caveat.
- `git tag v0.1.0` could not be created through the available GitHub tools; create it locally if wanted.

## Next
v0.3 physics model (Newton cooling, tau estimation on the training split only, physics-only baseline), then v0.4 XGBoost / PGRL.
