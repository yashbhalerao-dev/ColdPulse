# Research evaluation results (auto-generated)

Produced by `python scripts/run_v05.py` from the v0.4 predictions (resolution `1min_mean`, test split unless stated). All models in a comparison are scored on identical rows. Intervals are 95 % percentile intervals of a paired block bootstrap (120-min blocks, 2000 resamples, seed 0) of MAE(candidate) - MAE(reference); negative = candidate better. **With about 9 door-open intervals in the test period these are small-sample results; an interval containing 0 means the difference is not established.**

## 1. Paired block-bootstrap comparisons

Key comparisons for SENSOR07 and SENSOR08 (all pairs and SENSOR02 are in `bootstrap.csv`).

### SENSOR07

| comparison | slice | horizon_min | n | n_blocks | MAE_candidate | MAE_reference | mean_diff | CI95 | p_candidate_better |
|---|---|---|---|---|---|---|---|---|---|
| pgrl_door vs persistence | all | 15 | 2569 | 22 | 0.241 | 0.271 | -0.030 | [-0.078, +0.017] | 0.898 |
| pgrl_door vs pgrl_newton | all | 15 | 2569 | 22 | 0.241 | 0.224 | 0.017 | [+0.004, +0.031] | 0.001 |
| pgrl_newton vs persistence | all | 15 | 2569 | 22 | 0.224 | 0.271 | -0.047 | [-0.090, -0.009] | 0.991 |
| pgrl_newton vs xgb_delta | all | 15 | 2569 | 22 | 0.224 | 0.228 | -0.004 | [-0.009, +0.000] | 0.966 |
| xgb_delta vs persistence | all | 15 | 2569 | 22 | 0.228 | 0.271 | -0.043 | [-0.087, -0.003] | 0.984 |
| pgrl_door vs persistence | all | 30 | 2554 | 22 | 0.376 | 0.386 | -0.010 | [-0.077, +0.063] | 0.641 |
| pgrl_door vs pgrl_newton | all | 30 | 2554 | 22 | 0.376 | 0.359 | 0.017 | [+0.003, +0.033] | 0.007 |
| pgrl_newton vs persistence | all | 30 | 2554 | 22 | 0.359 | 0.386 | -0.028 | [-0.093, +0.043] | 0.805 |
| pgrl_newton vs xgb_delta | all | 30 | 2554 | 22 | 0.359 | 0.360 | -0.001 | [-0.007, +0.005] | 0.680 |
| xgb_delta vs persistence | all | 30 | 2554 | 22 | 0.360 | 0.386 | -0.026 | [-0.088, +0.040] | 0.811 |
| pgrl_door vs persistence | disturbance | 15 | 169 | 7 | 0.533 | 0.851 | -0.317 | [-0.768, +0.273] | 0.884 |
| pgrl_door vs pgrl_newton | disturbance | 15 | 169 | 7 | 0.533 | 0.495 | 0.038 | [+0.008, +0.059] | 0.009 |
| pgrl_newton vs persistence | disturbance | 15 | 169 | 7 | 0.495 | 0.851 | -0.356 | [-0.803, +0.242] | 0.901 |
| pgrl_newton vs xgb_delta | disturbance | 15 | 169 | 7 | 0.495 | 0.510 | -0.015 | [-0.023, -0.008] | 1.000 |
| xgb_delta vs persistence | disturbance | 15 | 169 | 7 | 0.510 | 0.851 | -0.341 | [-0.787, +0.264] | 0.893 |
| pgrl_door vs persistence | disturbance | 30 | 157 | 6 | 0.605 | 1.204 | -0.599 | [-1.050, -0.045] | 0.980 |
| pgrl_door vs pgrl_newton | disturbance | 30 | 157 | 6 | 0.605 | 0.551 | 0.054 | [-0.046, +0.127] | 0.142 |
| pgrl_newton vs persistence | disturbance | 30 | 157 | 6 | 0.551 | 1.204 | -0.653 | [-1.077, -0.021] | 0.980 |
| pgrl_newton vs xgb_delta | disturbance | 30 | 157 | 6 | 0.551 | 0.553 | -0.002 | [-0.022, +0.011] | 0.559 |
| xgb_delta vs persistence | disturbance | 30 | 157 | 6 | 0.553 | 1.204 | -0.651 | [-1.086, +0.002] | 0.975 |

### SENSOR08

| comparison | slice | horizon_min | n | n_blocks | MAE_candidate | MAE_reference | mean_diff | CI95 | p_candidate_better |
|---|---|---|---|---|---|---|---|---|---|
| pgrl_door vs persistence | all | 15 | 2569 | 22 | 0.220 | 0.271 | -0.051 | [-0.109, -0.000] | 0.975 |
| pgrl_door vs pgrl_newton | all | 15 | 2569 | 22 | 0.220 | 0.210 | 0.009 | [-0.000, +0.020] | 0.027 |
| pgrl_newton vs persistence | all | 15 | 2569 | 22 | 0.210 | 0.271 | -0.060 | [-0.117, -0.012] | 0.996 |
| pgrl_newton vs xgb_delta | all | 15 | 2569 | 22 | 0.210 | 0.214 | -0.004 | [-0.013, +0.004] | 0.799 |
| xgb_delta vs persistence | all | 15 | 2569 | 22 | 0.214 | 0.271 | -0.057 | [-0.116, -0.006] | 0.988 |
| pgrl_door vs persistence | all | 30 | 2554 | 22 | 0.375 | 0.431 | -0.056 | [-0.130, +0.013] | 0.943 |
| pgrl_door vs pgrl_newton | all | 30 | 2554 | 22 | 0.375 | 0.390 | -0.015 | [-0.034, +0.002] | 0.959 |
| pgrl_newton vs persistence | all | 30 | 2554 | 22 | 0.390 | 0.431 | -0.041 | [-0.123, +0.035] | 0.866 |
| pgrl_newton vs xgb_delta | all | 30 | 2554 | 22 | 0.390 | 0.367 | 0.022 | [+0.012, +0.033] | 0.000 |
| xgb_delta vs persistence | all | 30 | 2554 | 22 | 0.367 | 0.431 | -0.063 | [-0.143, +0.014] | 0.946 |
| pgrl_door vs persistence | disturbance | 15 | 169 | 7 | 0.433 | 0.847 | -0.414 | [-0.943, +0.250] | 0.910 |
| pgrl_door vs pgrl_newton | disturbance | 15 | 169 | 7 | 0.433 | 0.417 | 0.016 | [+0.005, +0.032] | 0.001 |
| pgrl_newton vs persistence | disturbance | 15 | 169 | 7 | 0.417 | 0.847 | -0.430 | [-0.952, +0.227] | 0.916 |
| pgrl_newton vs xgb_delta | disturbance | 15 | 169 | 7 | 0.417 | 0.496 | -0.079 | [-0.169, -0.020] | 0.997 |
| xgb_delta vs persistence | disturbance | 15 | 169 | 7 | 0.496 | 0.847 | -0.351 | [-0.914, +0.379] | 0.855 |
| pgrl_door vs persistence | disturbance | 30 | 157 | 6 | 0.551 | 1.267 | -0.716 | [-1.194, -0.123] | 0.986 |
| pgrl_door vs pgrl_newton | disturbance | 30 | 157 | 6 | 0.551 | 0.560 | -0.009 | [-0.161, +0.126] | 0.571 |
| pgrl_newton vs persistence | disturbance | 30 | 157 | 6 | 0.560 | 1.267 | -0.707 | [-1.289, -0.002] | 0.977 |
| pgrl_newton vs xgb_delta | disturbance | 30 | 157 | 6 | 0.560 | 0.524 | 0.035 | [+0.005, +0.086] | 0.009 |
| xgb_delta vs persistence | disturbance | 30 | 157 | 6 | 0.524 | 1.267 | -0.743 | [-1.333, -0.041] | 0.983 |

## 2. Threshold alarms on SENSOR07 (EXPERIMENTAL thresholds, test split)

True up-crossing events (stay above the threshold >= 5 min), by split:

| split | threshold_c | true_events |
|---|---|---|
| train | 6.000 | 1 |
| train | 8.000 | 5 |
| train | 10.000 | 31 |
| val | 6.000 | 1 |
| val | 8.000 | 1 |
| val | 10.000 | 3 |
| test | 6.000 | 0 |
| test | 8.000 | 5 |
| test | 10.000 | 2 |

Alarm = currently <= threshold and forecast for t+h > threshold. Event recall counts true events with an alarm in the h minutes before the start; false-alarm episodes merge consecutive alarms (gap <= 5 min).

Horizon 15 min shown (other horizons and models in `alarms.csv`).

| model | threshold_c | horizon_min | n_events | events_detected | median_lead_min | origin_positives | TP | FP | FN | precision | recall | F1 | false_alarm_episodes | false_alarm_episodes_per_day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| linear_trend | 8.000 | 15 | 5 | 4 | 8.000 | 59 | 18 | 51 | 41 | 0.261 | 0.305 | 0.281 | 13 | 7.247 |
| persistence | 8.000 | 15 | 5 | 0 |  | 59 | 0 | 0 | 59 |  | 0.000 | 0.000 | 0 | 0.000 |
| pgrl_door | 8.000 | 15 | 5 | 4 | 12.000 | 59 | 33 | 38 | 26 | 0.465 | 0.559 | 0.508 | 3 | 1.672 |
| pgrl_newton | 8.000 | 15 | 5 | 4 | 12.000 | 59 | 29 | 24 | 30 | 0.547 | 0.492 | 0.518 | 3 | 1.672 |
| xgb_delta | 8.000 | 15 | 5 | 4 | 12.000 | 59 | 31 | 33 | 28 | 0.484 | 0.525 | 0.504 | 4 | 2.230 |
| linear_trend | 10.000 | 15 | 2 | 2 | 15.000 | 27 | 23 | 46 | 4 | 0.333 | 0.852 | 0.479 | 8 | 4.460 |
| persistence | 10.000 | 15 | 2 | 0 |  | 27 | 0 | 0 | 27 |  | 0.000 | 0.000 | 0 | 0.000 |
| pgrl_door | 10.000 | 15 | 2 | 2 | 13.500 | 27 | 20 | 16 | 7 | 0.556 | 0.741 | 0.635 | 1 | 0.557 |
| pgrl_newton | 10.000 | 15 | 2 | 2 | 13.500 | 27 | 20 | 14 | 7 | 0.588 | 0.741 | 0.656 | 1 | 0.557 |
| xgb_delta | 10.000 | 15 | 2 | 2 | 13.500 | 27 | 20 | 20 | 7 | 0.500 | 0.741 | 0.597 | 1 | 0.557 |

## 3. Rolling-origin folds (train on all earlier days, test on one day; fixed hyper-parameters)

### SENSOR07 (MAE; `all` = all rows, `dist` = door-disturbance rows)

| fold | h | door_openings | n_train | persistence_all | xgb_delta_all | pgrl_newton_all | pgrl_door_all | persistence_dist | xgb_delta_dist | pgrl_newton_dist | pgrl_door_dist |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2024-09-05 | 15 | 9 | 3714 | 0.374 | 0.418 | 0.411 | 0.426 | 0.674 | 0.600 | 0.605 | 0.581 |
| 2024-09-05 | 30 | 9 | 3714 | 0.578 | 0.702 | 0.708 | 0.726 | 0.920 | 0.916 | 0.946 | 0.972 |
| 2024-09-06 | 15 | 7 | 5154 | 0.385 | 0.331 | 0.328 | 0.331 | 0.759 | 0.365 | 0.373 | 0.405 |
| 2024-09-06 | 30 | 7 | 5154 | 0.587 | 0.469 | 0.469 | 0.467 | 0.990 | 0.596 | 0.608 | 0.624 |
| 2024-09-09 | 15 | 12 | 9474 | 0.368 | 0.259 | 0.257 | 0.258 | 0.709 | 0.432 | 0.427 | 0.429 |
| 2024-09-09 | 30 | 12 | 9474 | 0.532 | 0.354 | 0.353 | 0.349 | 0.957 | 0.565 | 0.559 | 0.558 |
| 2024-09-10 | 15 | 3 | 10914 | 0.290 | 0.234 | 0.235 | 0.236 | 0.929 | 0.445 | 0.448 | 0.434 |
| 2024-09-10 | 30 | 3 | 10914 | 0.425 | 0.417 | 0.420 | 0.418 | 1.267 | 0.610 | 0.612 | 0.628 |
| 2024-09-11 | 15 | 2 | 12354 | 0.228 | 0.191 | 0.192 | 0.195 | 0.666 | 0.625 | 0.634 | 0.717 |
| 2024-09-11 | 30 | 2 | 12354 | 0.315 | 0.314 | 0.302 | 0.318 | 1.012 | 0.393 | 0.380 | 0.452 |

### SENSOR08 (MAE; `all` = all rows, `dist` = door-disturbance rows)

| fold | h | door_openings | n_train | persistence_all | xgb_delta_all | pgrl_newton_all | pgrl_door_all | persistence_dist | xgb_delta_dist | pgrl_newton_dist | pgrl_door_dist |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2024-09-05 | 15 | 9 | 3714 | 0.375 | 0.340 | 0.338 | 0.327 | 0.683 | 0.507 | 0.514 | 0.481 |
| 2024-09-05 | 30 | 9 | 3714 | 0.598 | 0.691 | 0.682 | 0.761 | 0.946 | 0.893 | 0.863 | 1.096 |
| 2024-09-06 | 15 | 7 | 5154 | 0.411 | 0.336 | 0.340 | 0.349 | 0.821 | 0.241 | 0.248 | 0.255 |
| 2024-09-06 | 30 | 7 | 5154 | 0.646 | 0.574 | 0.593 | 0.575 | 1.083 | 0.512 | 0.519 | 0.547 |
| 2024-09-09 | 15 | 12 | 9474 | 0.353 | 0.222 | 0.222 | 0.220 | 0.664 | 0.378 | 0.374 | 0.362 |
| 2024-09-09 | 30 | 12 | 9474 | 0.558 | 0.349 | 0.350 | 0.362 | 0.983 | 0.546 | 0.547 | 0.594 |
| 2024-09-10 | 15 | 3 | 10914 | 0.305 | 0.208 | 0.208 | 0.216 | 0.964 | 0.302 | 0.298 | 0.294 |
| 2024-09-10 | 30 | 3 | 10914 | 0.470 | 0.429 | 0.434 | 0.451 | 1.340 | 0.576 | 0.567 | 0.593 |
| 2024-09-11 | 15 | 2 | 12354 | 0.215 | 0.177 | 0.177 | 0.178 | 0.600 | 0.679 | 0.675 | 0.612 |
| 2024-09-11 | 30 | 2 | 12354 | 0.349 | 0.258 | 0.256 | 0.256 | 1.076 | 0.409 | 0.390 | 0.508 |

## 4. Sensitivity (SENSOR07, test; labels and targets of the baseline)

| model | variant | all_15min | all_30min | disturbance_15min | disturbance_30min |
|---|---|---|---|---|---|
| pgrl_newton | baseline (v0.4) | 0.224 | 0.359 | 0.495 | 0.551 |
| pgrl_newton | door times shifted +5 min | 0.245 | 0.383 | 0.476 | 0.768 |
| pgrl_newton | door times shifted -5 min | 0.217 | 0.322 | 0.488 | 0.493 |
| pgrl_newton | tree cap 1500 | 0.224 | 0.359 | 0.495 | 0.551 |
| xgb_delta | baseline (v0.4) | 0.228 | 0.360 | 0.510 | 0.553 |
| xgb_delta | tree cap 1500 | 0.228 | 0.360 | 0.510 | 0.553 |

## 5. Error analysis by door phase (SENSOR07, 15 min horizon, test)

| phase | n | persistence | pgrl_door | pgrl_newton | xgb_delta |
|---|---|---|---|---|---|
| 0-15 min after door closed | 72 | 0.624 | 0.394 | 0.361 | 0.366 |
| 15-60 min after door closed | 225 | 0.304 | 0.388 | 0.307 | 0.325 |
| door open | 102 | 0.999 | 0.621 | 0.578 | 0.599 |
| quiet (>60 min since last door close) | 2170 | 0.221 | 0.202 | 0.194 | 0.196 |

Largest 15-min errors of `pgrl_newton` on the test split:

| t | T_now | actual_t_plus_15 | pgrl_newton_pred | abs_error | door_open | min_since_door_closed |
|---|---|---|---|---|---|---|
| 2024-09-11 11:01:00 | 6.725 | 6.408 | 8.753 | 2.344 | 1 | 126.000 |
| 2024-09-11 11:00:00 | 6.725 | 6.500 | 8.786 | 2.286 | 1 | 125.000 |
| 2024-09-11 11:02:00 | 6.650 | 6.400 | 8.638 | 2.238 | 1 | 127.000 |
| 2024-09-11 11:03:00 | 6.608 | 6.400 | 8.584 | 2.184 | 1 | 128.000 |
| 2024-09-10 07:59:00 | 6.392 | 8.683 | 6.523 | 2.160 | 0 | 944.000 |
| 2024-09-10 07:58:00 | 6.308 | 8.550 | 6.454 | 2.096 | 0 | 943.000 |
| 2024-09-11 11:04:00 | 6.642 | 6.400 | 8.431 | 2.031 | 1 | 129.000 |
| 2024-09-10 13:13:00 | 9.358 | 9.392 | 11.405 | 2.013 | 1 | 163.000 |

Full tables are written to this folder as CSV by the script and are not committed.
