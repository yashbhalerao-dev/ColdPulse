# Paper evidence map (v0.9)

Every claim below points to a committed table or figure. Numbers are copied from those files, not recomputed.
Sources: `reports/models/MODEL_RESULTS.md` (v0.4, test split), `reports/evaluation/EVALUATION_RESULTS.md` (v0.5),
figures `reports/figures/paper_*.svg`, created from the same tables by `python scripts/make_figures.py` and committed (a test checks they still match the tables).
Setting: one 9-day experiment in one cold room (Zenodo 10.5281/zenodo.15130001); test split = last 20 %, about 9 door openings.

## Claims the evidence supports
| # | Claim | Evidence | Strength |
|---|---|---|---|
| C1 | At 15 min, residual models beat persistence on all test rows: SENSOR07 MAE 0.271 → 0.228 (`xgb_delta`) and 0.224 (`pgrl_newton`); SENSOR08 0.271 → 0.214 and 0.210. | Bootstrap table, 15 min, all rows: SENSOR07 −0.043 [−0.087, −0.003] and −0.047 [−0.090, −0.009]; SENSOR08 −0.057 [−0.116, −0.006] and −0.060 [−0.117, −0.012]. Fig. `paper_bootstrap_15min.svg`. | Interval excludes 0 on two sensors; 22 blocks. |
| C2 | The gain is concentrated in door-disturbance periods: SENSOR07 30-min disturbance-row MAE 1.204 (persistence) → 0.551 (`pgrl_newton`), 0.553 (`xgb_delta`). | Test split SENSOR07, slice `disturbance`; Fig. `paper_mae_by_horizon.svg` (right); door-phase table, Fig. `paper_door_phase.svg`. | Descriptive (157-179 rows, few door events). |
| C3 | A Newton-cooling model alone does not improve on persistence at 5-30 min (SENSOR07 differences ≤ 0.003 °C). | Test split SENSOR07, `physics_newton` vs `persistence`. | Descriptive. |
| C4 | Adding a door-open forcing term to the physics base makes the hybrid slightly worse: `pgrl_door` − `pgrl_newton` = +0.017 [+0.004, +0.031] (SENSOR07, 15 min). | Bootstrap table. | Interval excludes 0 on SENSOR07; on SENSOR08 it does not ([−0.000, +0.020]). |

## Claims the evidence does NOT support (do not write them)
- **A benefit of the physical prior.** `pgrl_newton` vs `xgb_delta`: SENSOR07 15 min −0.004 [−0.009, +0.000] (not established); SENSOR08 30 min **+0.022 [+0.012, +0.033]** (prior worse). The app uses `pgrl_newton` only because it had the lowest validation MAE.
- **Any improvement at 30 min over all rows**: every model-vs-persistence interval contains 0 on both sensors.
- **Detection rates or lead-time guarantees**: the 8 °C and 10 °C alarm tables have 5 and 2 test events (median lead 12 and 13.5 min for the residual models); counts are descriptive only. Thresholds are experimental, not safety limits.
- **That door-state features cause the gain**: this rests on the `*_noevents` ablation, which has no bootstrap interval.
- **Generalisation** to other rooms, products, seasons or sensors; anything about product safety or spoilage.

## Robustness and reproducibility
- Rolling-origin folds (5 test days): residual models beat persistence in most folds. Exceptions: the first fold (3714 training rows), where persistence wins on all rows for SENSOR07 at 15 and 30 min and SENSOR08 at 30 min, and SENSOR08 door rows at 15 min in the last fold (2 door openings).
- Door times known 5 min late raise SENSOR07 30-min disturbance MAE 0.551 → 0.768 (Sensitivity table): a real system needs an accurate door signal.
- v0.4 SENSOR07 re-run in session 3 (2026-12-10) matched every compared cell of the committed report (202 cells, tolerance 0.0015, `scripts/check_reproduction.py`). v0.5 bootstrap and phase tables were reproduced exactly in session 4, and alarms, sensitivity and rolling-origin tables in session 5 (349 cells, 0 differences above 0.0015).

## Method facts for the paper
Right-labelled 1-min means, a minute valid only with ≥ 75 % of its 5-s readings, no imputation; causal features only; chronological 60/20/20 split with a 60-min purged gap at each boundary (30-min look-back + 30-min horizon; train 7812, validation 2554, test 2584 origins); hyper-parameters and model choice on validation only; paired block bootstrap with 120-min blocks and 2000 resamples. Details: `docs/MODEL_REPORT.md`, `docs/MODEL_EVALUATION_REPORT.md`, `docs/TECHNICAL_DECISIONS.md`.
