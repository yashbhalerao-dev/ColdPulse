# Development Status

**Current version:** v0.3 (Physics Model) — **complete: code, 57 passing tests and real-data results.**
v0.1 accepted (real audit, all md5 matched). v0.2 accepted (run by the team and reproduced independently: leakage checks passed, no imputed values in the authors' preprocessed files).

## Latest commits (main)
- v0.3 code: `f535906` (physics, evaluation, experiments, preprocess label) and `6074d98` (driver, tests). Documentation commit follows; run `git log -3`.
- Test environment: Python 3.12, pandas 3.0.6, numpy 2.5, scipy 1.18 (sandbox).

## Completed
- v0.3: Newton-cooling module with door-forcing variant (closed form checked against a numerical ODE solver), training-only parameter fitting,
  validation-only model selection, shared evaluation (identical rows for all models; slices: all / disturbance / quiet / in_room / out_of_room), results on the real dataset
  (`reports/physics/PHYSICS_RESULTS.md`, interpretation in `docs/PHYSICS_MODEL_REPORT.md`).
- Headline (test split, 1-min mean, MAE degC): SENSOR07 disturbance slice at 15 min 0.851 (persistence) -> 0.704 (door-forced physics); plain Newton = persistence;
  SENSOR08 15 min all rows 0.271 -> 0.228; SENSOR02 is dominated by out-of-room periods where persistence is far better.

## Incomplete / next
- [ ] v0.4: persistence + XGBoost-only + PGRL (physics base + XGBoost residual), model artefacts (XGBoost JSON), resolution/aggregation selection on a common target.
- [ ] v0.5 evaluation (block bootstrap, rolling-origin folds, event-level metrics where thresholds produce events), v0.6 Streamlit app, v0.7 integration tests, v0.8 deployment prep, v0.9 polish.

## Known issues / risks
- Test split has only about 9 door-open intervals (179/169/157 disturbance rows at 5/15/30 min): differences are descriptive until bootstrap intervals exist (v0.5).
- Door Start/End semantics inferred from structure (98/99 contiguous pairs), not documented.
- The Claude sandbox cannot reach Zenodo; it reads the dataset from the `dataset-cache` branch (see NEXT_STEPS). The repo is private, so `git clone` from the sandbox fails; code is pushed through the GitHub connector.
- Large generated files (CSV tables, SVG figures, `physics_params.json`, processed datasets) are not committed; scripts regenerate them. `git tag` cannot be created with the available GitHub tools.
