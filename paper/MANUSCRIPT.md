# Physics-Guided Residual Learning for Multi-Horizon Temperature Forecasting under Disturbance Events in a Cold Storage Environment

**Team NeuroSquad:** Yash Bhalerao, Aarti Jaiswal, Lina Dhande, Vaibhav Khandare. **Supervisor:** Prof. Gopal Deshmukh. **Affiliation:** Vishwakarma Institute of Technology (VIT), Pune, India. *(Names, affiliation and supervisor are taken from the project README; the team confirms author order, e-mail addresses and ORCIDs before submission.)*

*Draft v1.1 (2026-12-12; figures 2-4 and prediction-interval result added). Every number below is copied from a committed result file (`reports/models/MODEL_RESULTS.md`, `reports/models/RMSE_RESULTS.md`, `reports/evaluation/EVALUATION_RESULTS.md`, `docs/DATA_QUALITY_REPORT.md`). Claim limits: `docs/PAPER_EVIDENCE.md`. Reference verification status: `paper/REFERENCES.md`. Convert to the target venue's template (blueprint section 14) before submission.*

## Abstract

We study short-horizon (5 to 30 min) air-temperature forecasting in one cold room with logged door openings, using a public nine-sensor data set [1]. We compare persistence, a first-order Newton-cooling model, XGBoost on the level, XGBoost on the change (a residual model without physics), and a physics-guided residual learner (PGRL) in which XGBoost predicts the error of the physical base. All models use causal features and are scored on identical rows under a chronological split with a purge gap; model choice used the validation split only. On the primary sensor (SENSOR07) the residual models lower the 15-min test MAE from 0.271 to 0.228 (XGBoost on the change) and 0.224 °C (PGRL with the Newton base); the paired block-bootstrap interval of the PGRL difference to persistence is [-0.090, -0.009] °C. In door-disturbance rows at 30 min the MAE falls from 1.204 to 0.551 °C. The physical prior did not add a measurable benefit: PGRL and XGBoost on the change differ by -0.004 [-0.009, +0.000] °C at 15 min, and on the comparison sensor PGRL is worse at 30 min (+0.022 [+0.012, +0.033] °C). No model improves on persistence over all rows at 30 min. The test period holds about nine door openings in one room over about nine days, so the results are small-sample and do not generalise beyond this experiment.

**Keywords:** cold storage, temperature forecasting, physics-guided machine learning, residual learning, gradient boosting, door-opening disturbance.

## 1. Introduction

Temperature excursions in cold storage are normally detected after a threshold is crossed. A forecast of the next 5 to 30 minutes could give operators a trajectory instead of a single reading, especially after disturbances such as door openings. Whether a physically motivated model combined with a learned correction helps for such a forecast, compared with a plain persistence or a purely learned model, is an empirical question that depends on the data.

This paper does not present a dashboard as its contribution. It evaluates, on one public data set, whether learning the residual of a Newton-cooling-style base with XGBoost improves multi-horizon forecasts over persistence, over a learned model without the physical base, and especially in door-disturbance periods. A software demonstration (a Streamlit application that replays the recorded data without exposing future rows to the forecast engine) accompanies the code but is not part of the scientific claims.

## 2. Related work

The data set was collected and described by Henrichs et al. [1], with the associated work on self-adaptive monitoring [2] and on sampling-rate adaptation for critical-event detection [3]. That work addresses how often to sample and how to detect critical events; it is not a forecasting study, which is the task here.

Newton's law of cooling has been used for real-time temperature prediction in a cold supply chain [4], so a physical base alone is not new; any novelty here is limited to the residual-learning comparison on this data set under the stated protocol. For cold-storage temperature management, hybrids of computational fluid dynamics and machine learning have been reported [5]; they differ in using simulated training data.

Residual modelling, in which a learned model predicts the error of a physics-based model, is described as a common way to correct imperfect physical models in physics-guided machine learning, for example for lake temperature [6]. Gradient-boosted trees are implemented in XGBoost [7]. For time series, the exchangeability assumption behind standard conformal prediction ceases to hold because of temporal correlation [9]; we therefore use a block bootstrap [8] and do not claim calibrated prediction intervals.

| Work | Task / scope | Relation to this paper |
|---|---|---|
| [1]-[3] | Same data set; monitoring and adaptive sampling | Source of data; different task |
| [4] | Newton-cooling temperature prediction in a cold supply chain | Physical-base idea exists; we add the residual comparison |
| [5] | CFD plus machine learning for cold storage | Simulation-trained; not this data |
| [6] | Physics-guided learning, residual modelling, lake temperature | Method family; different domain |

The literature search behind this section is limited to the sources listed in `paper/REFERENCES.md`; a systematic search is still required before submission (blueprint section 22).

## 3. Research gap and questions

We do not claim to be first. The bounded gap is an evaluation, on this public data set and under a leakage-safe protocol, of Newton-base residual learning against persistence and against a residual learner without the physical base. Questions:

- **RQ1.** Do residual models beat persistence at 5 to 30 min?
- **RQ2.** Does the physical base add value beyond residual learning without it?
- **RQ3.** Is the gain concentrated in door-disturbance periods?
- **RQ4.** Do door-state features matter?

## 4. Data set and preprocessing

**Source.** Zenodo record 10.5281/zenodo.15130001 [1], CC BY 4.0; nine DHT22 loggers at a nominal 5-s interval. Sensors 3 to 9 are fixed in the room; sensors 1 and 2 are movable and placed with water crates [3]. The record was checked against the md5 values stored in `configs/dataset.json`. The authors' preprocessed files contain only values that exist in the raw files (zero differing temperatures in all nine sensors, `docs/DATA_QUALITY_REPORT.md`).

**Table 1. Valid readings per sensor** (`docs/DATA_QUALITY_REPORT.md`, section 2; 156,835 rows on the common 5-s grid).

| Sensor | Valid readings | Role in this study |
|---|---|---|
| SENSOR01 | 155,869 | movable; not a target |
| SENSOR02 | 156,835 | movable crate; secondary target |
| SENSOR03 | 84,444 | fixed; excluded (coverage) |
| SENSOR04 | 151,168 | fixed; not used as target or reference |
| SENSOR05 | 31,101 | fixed; excluded (coverage) |
| SENSOR06 | 156,835 | fixed; reference sensor |
| SENSOR07 | 156,835 | fixed; **primary target** |
| SENSOR08 | 156,835 | fixed; comparison target |
| SENSOR09 | 32,700 | fixed; excluded (coverage) |

**Table 2. Target selection** (`configs/preprocess.json`; team decision of 2026-12-07).

| Target | Why | Physical interpretation |
|---|---|---|
| SENSOR07 (primary) | complete coverage, fixed position | room air temperature at one location; no product temperature is claimed |
| SENSOR08 (comparison) | complete coverage, fixed position | second air location |
| SENSOR02 (secondary) | complete coverage, movable | crate-top sensor; 82 % of test origins are data-inferred out of the room (sensor more than 5 °C above the room reference for 10 min), so it is analysed separately |

![Figure 2. Sensor data coverage per hour.](../reports/figures/paper_fig2_sensor_coverage.svg)

*Figure 2. Share of minutes with a reading, per sensor and hour (`scripts/make_data_figures.py`). SENSOR03, 05 and 09 start late and are excluded (Table 1). This figure replaces the sensor layout map: positions in the room are not verified in this repository, and the authors' sketch is not reused without permission.*

![Figure 3. SENSOR07 timeline with door openings.](../reports/figures/paper_fig3_target_timeline.svg)

*Figure 3. SENSOR07 1-min means with logged door-open periods (red). SENSOR07 has no missing minutes at this resolution; temperature rises follow door openings and decay over hours.*

**Processing.** Raw 5-s readings are aggregated into right-labelled 1-min means: the value at t uses no later reading. A minute is valid only with at least 75 % of its readings; invalid minutes stay missing and nothing is interpolated. The 1-min mean was kept after a validation comparison with the 5-s and 1-min median inputs (mean validation MAE 0.1739, 0.1779 and 0.1760; differences under 2 %, not a conclusive result). Door state comes from the experiment action log; the Start/End semantics were inferred from its structure, which is a documented assumption. A door-disturbance row is an origin inside a logged door-open interval or within 15 min after it; this label is experimental. A real-data leakage check (features at origins before a cut are unchanged when later observations are removed) passed for all three resolutions.

## 5. Method

**Physical base.** A first-order thermal model with optional forcing,

`dT/dt = (Teq - T)/tau + F`, `Teq = gain * Tr + offset`,

gives `T(t+h) = Teq + (T(t) - Teq) * exp(-h/tau) + F * tau * (1 - exp(-h/tau))`, verified against a numerical ODE solver in the tests. `Tr` is a room reference temperature held constant over the horizon (no future value). `physics_newton` sets `F = 0`; `physics_door` sets `F = q * door_open(t)` with the door state at the origin assumed to persist over the horizon, an assumption rather than a measured constant. Parameters are fitted by bounded least squares on the training split over all horizons jointly. For SENSOR07 the fitted `tau` of `physics_newton` runs to its bound of 5000 min, so this base is effectively persistence; `physics_door` gives `tau` = 46.9 min and `q` = 0.0437 °C/min (`run_metadata_v04.json`).

**Residual learner (PGRL).** For each horizon h, XGBoost [7] predicts `y(t+h) - base(t+h)` from causal features; the forecast is `base + predicted residual`. `pgrl_newton` and `pgrl_door` use the two bases above. Two ablations isolate the physics: `xgb_delta` predicts `y - T(t)` (a residual model whose base is persistence, no physics) and `xgb_direct` predicts `y` itself.

**Table 3. Feature groups and selected hyper-parameters.** Features (all causal): lags at 1, 2, 3, 5, 10, 15, 30 min; rolling statistics over 5, 15, 30 min; reference-sensor temperatures and 5/15-min differences (SENSOR06 and SENSOR08 for SENSOR07); door-state features (`door_open`, `min_since_open_start`, `open_minutes_win`, `n_open_starts_win`); base-minus-T for the residual models. Hyper-parameters come from a 6-point grid (maximum depth 2, 3, 4 and squared or absolute error) with early stopping on the validation split (cap 800 trees, seed 0). Selected values for SENSOR07 (`model_hyperparameters.csv`):

| Model | Horizon (min) | Depth | Objective | Best iteration | Validation MAE |
|---|---|---|---|---|---|
| xgb_direct | 5 / 10 / 15 / 20 / 30 | 4 / 3 / 3 / 3 / 3 | absolute error | 774 / 799 / 798 / 445 / 522 | 0.094 / 0.144 / 0.174 / 0.203 / 0.255 |
| pgrl_door | 5 / 10 / 15 / 20 / 30 | 4 / 4 / 4 / 4 / 3 | absolute error | 404 / 420 / 545 / 401 / 308 | 0.085 / 0.137 / 0.170 / 0.199 / 0.247 |

![Figure 1. Research architecture.](figures/fig1_architecture.svg)

*Figure 1. Data, causal features, physical base and XGBoost residual, forecast, and chronological evaluation.*

## 6. Experimental setup

**Table 4. Chronological split** (SENSOR07, `1min_mean`; `docs/DATA_QUALITY_REPORT.md`). An origin belongs to a split only if its 30-min look-back and its 30-min horizon both lie inside that split, which leaves a 60-min gap at each boundary (120 purged origins). No shuffling is used.

| Split | Origins | First origin | Last origin |
|---|---|---|---|
| Train (60 %) | 7812 | 2024-09-02 09:37 | 2024-09-07 19:48 |
| Validation (20 %) | 2554 | 2024-09-07 20:49 | 2024-09-09 15:22 |
| Test (20 %) | 2584 | 2024-09-09 16:23 | 2024-09-11 11:26 |

Hyper-parameters and model selection used only the validation split; the test split produced the reported numbers. Horizons are 5, 10, 15, 20 and 30 min. In each comparison every model is scored on exactly the same rows. Metrics are MAE and RMSE in °C. Slices: all rows, door-disturbance rows, quiet rows. Uncertainty: a paired block bootstrap of the MAE difference (120-min blocks, 2000 resamples, seed 0) [8]; intervals are 95 % percentile intervals, and an interval containing 0 means the difference is not established. Robustness: five rolling-origin folds (train on all earlier days, test on one day, fixed hyper-parameters), a +/-5 min door-time shift, and a tree-cap check.

## 7. Results

**Table 5. Test MAE and RMSE, SENSOR07** (degC; `reports/models/MODEL_RESULTS.md`, `reports/models/RMSE_RESULTS.md`; SENSOR08 and SENSOR02 are in the same files).

| Slice | h (min) | n | Metric | persistence | physics_newton | physics_door | xgb_direct | xgb_delta | pgrl_newton | pgrl_door |
|---|---|---|---|---|---|---|---|---|---|---|
| all | 5 | 2579 | MAE | 0.145 | 0.145 | 0.141 | 0.153 | 0.139 | 0.138 | 0.138 |
| all | 5 | 2579 | RMSE | 0.208 | 0.208 | 0.198 | 0.204 | 0.191 | 0.190 | 0.191 |
| all | 15 | 2569 | MAE | 0.271 | 0.272 | 0.258 | 0.268 | 0.228 | 0.224 | 0.241 |
| all | 15 | 2569 | RMSE | 0.412 | 0.412 | 0.384 | 0.385 | 0.352 | 0.346 | 0.366 |
| all | 30 | 2554 | MAE | 0.386 | 0.389 | 0.382 | 0.405 | 0.360 | 0.359 | 0.376 |
| all | 30 | 2554 | RMSE | 0.609 | 0.610 | 0.601 | 0.635 | 0.591 | 0.585 | 0.598 |
| disturbance | 5 | 179 | MAE | 0.340 | 0.340 | 0.277 | 0.254 | 0.239 | 0.238 | 0.243 |
| disturbance | 5 | 179 | RMSE | 0.436 | 0.435 | 0.366 | 0.331 | 0.351 | 0.348 | 0.356 |
| disturbance | 15 | 169 | MAE | 0.851 | 0.851 | 0.704 | 0.504 | 0.510 | 0.495 | 0.533 |
| disturbance | 15 | 169 | RMSE | 1.028 | 1.027 | 0.835 | 0.651 | 0.755 | 0.739 | 0.769 |
| disturbance | 30 | 157 | MAE | 1.204 | 1.205 | 1.043 | 0.620 | 0.553 | 0.551 | 0.605 |
| disturbance | 30 | 157 | RMSE | 1.406 | 1.406 | 1.208 | 0.817 | 0.749 | 0.735 | 0.755 |

**RQ1.** At 15 min the residual models beat persistence on all rows: SENSOR07 MAE 0.271 to 0.228 (`xgb_delta`) and 0.224 (`pgrl_newton`), about 17 %; RMSE 0.412 to 0.346 for `pgrl_newton`, about 16 %. On SENSOR08 the 15-min MAE falls from 0.271 to 0.214 and 0.210. The bootstrap (Table 6) excludes zero for these differences at 15 min on both sensors. At 30 min over all rows every model-versus-persistence interval contains zero on both sensors, so no 30-min improvement is established. In quiet rows at 30 min the learned models are slightly worse than persistence on SENSOR07 (0.346 to 0.361 against 0.333).

**Table 6. Paired block-bootstrap differences of MAE, SENSOR07** (negative = first model better; `reports/evaluation/EVALUATION_RESULTS.md`).

| Comparison | Slice | h (min) | Blocks | Mean difference | 95 % interval |
|---|---|---|---|---|---|
| pgrl_newton vs persistence | all | 15 | 22 | -0.047 | [-0.090, -0.009] |
| xgb_delta vs persistence | all | 15 | 22 | -0.043 | [-0.087, -0.003] |
| pgrl_newton vs xgb_delta | all | 15 | 22 | -0.004 | [-0.009, +0.000] |
| pgrl_door vs pgrl_newton | all | 15 | 22 | +0.017 | [+0.004, +0.031] |
| pgrl_newton vs persistence | all | 30 | 22 | -0.028 | [-0.093, +0.043] |
| pgrl_newton vs xgb_delta | all | 30 | 22 | -0.001 | [-0.007, +0.005] |
| pgrl_newton vs persistence | disturbance | 15 | 7 | -0.356 | [-0.803, +0.242] |
| pgrl_newton vs xgb_delta | disturbance | 15 | 7 | -0.015 | [-0.023, -0.008] |
| pgrl_newton vs persistence | disturbance | 30 | 6 | -0.653 | [-1.077, -0.021] |
| xgb_delta vs persistence | disturbance | 30 | 6 | -0.651 | [-1.086, +0.002] |

On SENSOR08 the all-rows 15-min differences to persistence are -0.060 [-0.117, -0.012] (`pgrl_newton`) and -0.057 [-0.116, -0.006] (`xgb_delta`); at 30 min `pgrl_newton` minus `xgb_delta` is +0.022 [+0.012, +0.033], so there the physical base is worse.

**RQ3.** The gain is concentrated in door-disturbance rows. At 30 min on SENSOR07 the disturbance MAE falls from 1.204 (persistence) to 0.551 (`pgrl_newton`) and 0.553 (`xgb_delta`); the 15-min disturbance interval to persistence still contains zero, and the disturbance rows come from few door events (6 to 7 bootstrap blocks), so these are descriptive. By door phase at 15 min on SENSOR07 (n = 2569; Table 7), persistence is worst while the door is open (0.999) and in the 15 min after closing (0.624), where the residual models reach 0.578 to 0.621 and 0.361 to 0.394. In the 15 to 60 min after closing, persistence (0.304) is as good as or better than the residual models (0.307 to 0.388).

**Table 7. 15-min MAE by door phase, SENSOR07, test.**

| Phase | n | persistence | pgrl_door | pgrl_newton | xgb_delta |
|---|---|---|---|---|---|
| door open | 102 | 0.999 | 0.621 | 0.578 | 0.599 |
| 0-15 min after door closed | 72 | 0.624 | 0.394 | 0.361 | 0.366 |
| 15-60 min after door closed | 225 | 0.304 | 0.388 | 0.307 | 0.325 |
| quiet (more than 60 min since last close) | 2170 | 0.221 | 0.202 | 0.194 | 0.196 |

**RQ2.** The physical base did not add a measurable benefit. A plain Newton base alone does not improve on persistence on SENSOR07 (differences at most 0.003 °C; `tau` at its bound) and is worse than persistence on SENSOR08 (15 min 0.369 against 0.271). `pgrl_newton` against `xgb_delta` is -0.004 [-0.009, +0.000] at 15 min on SENSOR07 (not established). Adding door forcing to the base makes the hybrid slightly worse on SENSOR07 (+0.017 [+0.004, +0.031] at 15 min). On the movable sensor SENSOR02 (82 % of test origins out of the room) room-referenced physical bases fail out of the room (`pgrl_door` 30-min out-of-room MAE 4.058 against 0.370 for persistence), while `xgb_delta` stays robust (0.711 at 30 min).

**RQ4.** Removing the door-state features (ablation, no bootstrap interval) raises the 30-min disturbance MAE of `pgrl_newton` on SENSOR07 from 0.551 to 0.958 and the 15-min disturbance MAE of `xgb_direct` from 0.504 to 0.595; they slightly hurt `xgb_direct` over all rows at 15 min (0.268 to 0.243 without them). The largest-gain features of `pgrl_door` at 15 min are `open_minutes_win`, `door_open`, the reference sensor `R_SENSOR08` and `min_since_open_start`.

**Robustness.** In rolling-origin folds (test days 2024-09-05 to 2024-09-11) the residual models beat persistence on all rows in most folds. In the first fold, with 3714 training rows, persistence is better on all rows (SENSOR07 15 min 0.374 against 0.418 for `xgb_delta` and 0.411 for `pgrl_newton`); on SENSOR08 persistence also wins at 30 min in that fold. Door times known 5 min late raise the SENSOR07 30-min disturbance MAE of `pgrl_newton` from 0.551 to 0.768; known 5 min early, it is 0.493. Raising the tree cap to 1500 changed nothing at the reported precision.

**Threshold alarms (experimental).** For SENSOR07 an alarm is raised when the current value is at or below a threshold and the forecast for t+h exceeds it. The thresholds of 8 and 10 °C are experimental and are not safety limits. The test split holds 5 and 2 true events respectively; at 15 min the residual models detect 4 of 5 and 2 of 2 events, with median lead 12 and 13.5 min, while persistence detects none by construction. These counts are descriptive only and support no detection-rate or lead-time claim.

**Predicted versus actual.**

![Figure 4. Predicted versus actual, test split.](../reports/figures/paper_fig4_pred_vs_actual.svg)

*Figure 4. SENSOR07, test split, 15-min horizon. Both forecasters follow the decay; after door openings both lag the rise, and PGRL overshoots at some events (e.g. around 10 Sep 13:00). A figure illustrates, it does not replace the tables.*

**Exploratory prediction intervals.** Split-conformal 90 % intervals for PGRL (Newton base) on SENSOR07 were calibrated on the validation split and scored once on the test split (`reports/uncertainty/INTERVAL_RESULTS.md`, `scripts/run_intervals.py`). They under-cover:

| h (min) | half-width (°C) | coverage, all rows | coverage, disturbance rows |
|---|---|---|---|
| 5 | 0.175 | 0.720 | 0.542 |
| 10 | 0.297 | 0.834 | 0.540 |
| 15 | 0.418 | 0.870 | 0.633 |
| 20 | 0.529 | 0.856 | 0.646 |
| 30 | 0.638 | 0.834 | 0.713 |

*Table 6. Nominal coverage 0.90. Calibration residuals are dependent and mostly from quiet periods, so the fixed width is too narrow when doors open. We therefore make no claim of calibrated uncertainty.*

## 8. Discussion

The measured improvement comes from the learned residual and its features, chiefly door state and a reference sensor, and not from the physical prior: a residual model with a persistence base is as good as the Newton-base PGRL within bootstrap noise. This is consistent with the thermal model collapsing to persistence on SENSOR07. The benefit is largest when something happens (door open or just closed) and absent or slightly negative in steady state at 30 min. Multi-step forecasting past 15 min over all rows gives no established gain. The single first-order exponential is only a rough description (the implied time constant of the door model grows from 9.9 min at 5 min to 48.8 min at 30 min), which makes a learned correction plausible but not guaranteed.

A deployed system would need a reliable door signal: shifting door times by 5 min moves the 30-min disturbance MAE by a large amount.

## 9. Limitations and threats to validity

- One cold room, one nine-day experiment, one sensor set; the test period holds about nine door-open intervals, and disturbance rows are strongly autocorrelated. No generalisation to other rooms, products, seasons or sensors is claimed.
- SENSOR07 measures air temperature at one location. Nothing is claimed about product temperature, safety or spoilage.
- Door state comes from the experiment action log with inferred Start/End semantics; the disturbance label is experimental.
- Out-of-room labels for the movable sensors are data-inferred, not logged relocations.
- Several models stopped near the 800-tree cap; the cap check changed nothing at the reported precision.
- The door-feature attribution rests on an ablation without a bootstrap interval.
- Alarm tables rest on 5 and 2 events; the thresholds are experimental.
- XGBoost results are deterministic for a fixed library version and single thread; small differences across versions or platforms are possible.
- Prediction intervals are exploratory and under-cover (Table 6); an adaptive or block-aware method on a longer series is future work.
- The related-work search is limited to the sources in `paper/REFERENCES.md`.

## 10. Conclusion and future work

On this data set, residual models lower the 15-min forecast error of persistence on both fixed air sensors, with the largest gains during door disturbances, and do not improve on persistence over all rows at 30 min. The physical Newton base added no measurable benefit beyond a learned residual with a persistence base. Future work: more rooms and longer series, a measured door signal, regime-aware handling of movable sensors, and uncertainty methods suited to dependent series [9].

## Reproducibility and data availability

Code, configurations and committed result tables are in the project repository; the data set is downloaded from Zenodo with md5 verification (CC BY 4.0, 10.5281/zenodo.15130001) [1]. Commands: `python scripts/download_dataset.py`, `python scripts/run_v02.py` to `run_v05.py`, `python scripts/make_paper_tables.py`, `python scripts/make_figures.py`, `python scripts/check_reproduction.py`. A clean-sandbox re-run of `scripts/run_v04.py` for SENSOR07, SENSOR08 and SENSOR02 on 2026-12-11 matched `reports/models/MODEL_RESULTS.md` in all 577 compared numeric cells (maximum absolute difference 0.0000; XGBoost 3.4.1, Python 3.12.3).

## Figures and tables status

Committed: Figure 1 (`paper/figures/fig1_architecture.svg`); Figures 2-4 (`reports/figures/paper_fig2_sensor_coverage.svg`, `paper_fig3_target_timeline.svg`, `paper_fig4_pred_vs_actual.svg`, from `scripts/make_data_figures.py`, which needs the data set and `export_preds.py SENSOR07`); result figures `paper_mae_by_horizon.svg`, `paper_door_phase.svg`, `paper_bootstrap_15min.svg` (from the committed tables by `scripts/make_figures.py`). Tables 1-6 are in the text.
**Not produced, by decision:** a sensor layout map (no verified positions, no reuse permission for the authors' sketch; Figure 2 is used instead) and a replay/warning illustration (warning logic is not validated as a warning system; alarm tables are descriptive).
**Before submission (team):** author order and contact details, venue template, final citation style, similarity check, systematic literature search (master guide section 22).
