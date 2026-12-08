# Model results (auto-generated)

Measured by `python scripts/run_v04.py` on the real dataset. Fitted on the training split; hyper-parameters (6-point grid: depth 2/3/4 x squared/absolute error) and early stopping chosen on validation; the test split was used only for this report. MAE in degC; every model in a row is scored on the same rows (`n`). Resolution `1min_mean`, seed 0.

Models: `persistence` = T(t); `physics_newton` / `physics_door` = v0.3 physics; `xgb_direct` = XGBoost-only; `xgb_delta` = XGBoost on y - T(t) (ML residual without physics, an ablation); `pgrl_newton` / `pgrl_door` = physics base + XGBoost on the residual y - physics (PGRL).

## Test split, SENSOR02

| slice | horizon_min | n | persistence | physics_newton | physics_door | xgb_direct | xgb_delta | pgrl_newton | pgrl_door |
|---|---|---|---|---|---|---|---|---|---|
| all | 5 | 2579 | 0.107 | 0.511 | 0.626 | 1.306 | 0.074 | 0.099 | 0.078 |
| all | 15 | 2569 | 0.301 | 1.456 | 1.777 | 0.683 | 0.369 | 0.280 | 0.433 |
| all | 30 | 2554 | 0.581 | 2.724 | 3.298 | 1.302 | 0.794 | 1.012 | 3.572 |
| disturbance | 5 | 179 | 0.944 | 0.939 | 0.945 | 0.664 | 0.380 | 0.374 | 0.391 |
| disturbance | 15 | 169 | 2.530 | 2.342 | 2.460 | 1.769 | 1.427 | 1.385 | 1.378 |
| disturbance | 30 | 157 | 4.432 | 3.646 | 4.123 | 2.750 | 2.523 | 2.995 | 1.889 |
| in_room | 5 | 451 | 0.312 | 0.296 | 0.296 | 0.180 | 0.155 | 0.150 | 0.149 |
| in_room | 15 | 441 | 0.857 | 0.802 | 0.810 | 0.609 | 0.534 | 0.530 | 0.511 |
| in_room | 30 | 426 | 1.634 | 1.521 | 1.552 | 1.358 | 1.212 | 1.242 | 1.148 |
| out_of_room | 5 | 2128 | 0.064 | 0.556 | 0.696 | 1.545 | 0.057 | 0.088 | 0.063 |
| out_of_room | 15 | 2128 | 0.186 | 1.591 | 1.978 | 0.698 | 0.335 | 0.228 | 0.417 |
| out_of_room | 30 | 2128 | 0.370 | 2.965 | 3.648 | 1.291 | 0.711 | 0.965 | 4.058 |
| quiet | 5 | 2400 | 0.045 | 0.479 | 0.602 | 1.354 | 0.051 | 0.079 | 0.055 |
| quiet | 15 | 2400 | 0.144 | 1.393 | 1.729 | 0.606 | 0.295 | 0.202 | 0.367 |
| quiet | 30 | 2397 | 0.328 | 2.664 | 3.244 | 1.208 | 0.681 | 0.882 | 3.683 |

## Test split, SENSOR07

| slice | horizon_min | n | persistence | physics_newton | physics_door | xgb_direct | xgb_delta | pgrl_newton | pgrl_door |
|---|---|---|---|---|---|---|---|---|---|
| all | 5 | 2579 | 0.145 | 0.145 | 0.141 | 0.153 | 0.139 | 0.138 | 0.138 |
| all | 15 | 2569 | 0.271 | 0.272 | 0.258 | 0.268 | 0.228 | 0.224 | 0.241 |
| all | 30 | 2554 | 0.386 | 0.389 | 0.382 | 0.405 | 0.360 | 0.359 | 0.376 |
| disturbance | 5 | 179 | 0.340 | 0.340 | 0.277 | 0.254 | 0.239 | 0.238 | 0.243 |
| disturbance | 15 | 169 | 0.851 | 0.851 | 0.704 | 0.504 | 0.510 | 0.495 | 0.533 |
| disturbance | 30 | 157 | 1.204 | 1.205 | 1.043 | 0.620 | 0.553 | 0.551 | 0.605 |
| in_room | 5 | 2579 | 0.145 | 0.145 | 0.141 | 0.153 | 0.139 | 0.138 | 0.138 |
| in_room | 15 | 2569 | 0.271 | 0.272 | 0.258 | 0.268 | 0.228 | 0.224 | 0.241 |
| in_room | 30 | 2554 | 0.386 | 0.389 | 0.382 | 0.405 | 0.360 | 0.359 | 0.376 |
| quiet | 5 | 2400 | 0.130 | 0.130 | 0.131 | 0.145 | 0.132 | 0.130 | 0.131 |
| quiet | 15 | 2400 | 0.230 | 0.231 | 0.226 | 0.252 | 0.208 | 0.205 | 0.220 |
| quiet | 30 | 2397 | 0.333 | 0.335 | 0.338 | 0.391 | 0.347 | 0.346 | 0.361 |

## Test split, SENSOR08

| slice | horizon_min | n | persistence | physics_newton | physics_door | xgb_direct | xgb_delta | pgrl_newton | pgrl_door |
|---|---|---|---|---|---|---|---|---|---|
| all | 5 | 2579 | 0.110 | 0.156 | 0.091 | 0.083 | 0.074 | 0.076 | 0.073 |
| all | 15 | 2569 | 0.271 | 0.369 | 0.228 | 0.240 | 0.214 | 0.210 | 0.220 |
| all | 30 | 2554 | 0.431 | 0.549 | 0.371 | 0.469 | 0.367 | 0.390 | 0.375 |
| disturbance | 5 | 179 | 0.313 | 0.257 | 0.201 | 0.161 | 0.165 | 0.155 | 0.152 |
| disturbance | 15 | 169 | 0.847 | 0.690 | 0.576 | 0.439 | 0.496 | 0.417 | 0.433 |
| disturbance | 30 | 157 | 1.267 | 1.063 | 1.004 | 0.760 | 0.524 | 0.560 | 0.551 |
| in_room | 5 | 2579 | 0.110 | 0.156 | 0.091 | 0.083 | 0.074 | 0.076 | 0.073 |
| in_room | 15 | 2569 | 0.271 | 0.369 | 0.228 | 0.240 | 0.214 | 0.210 | 0.220 |
| in_room | 30 | 2554 | 0.431 | 0.549 | 0.371 | 0.469 | 0.367 | 0.390 | 0.375 |
| quiet | 5 | 2400 | 0.095 | 0.149 | 0.083 | 0.078 | 0.067 | 0.070 | 0.067 |
| quiet | 15 | 2400 | 0.230 | 0.347 | 0.203 | 0.226 | 0.194 | 0.196 | 0.205 |
| quiet | 30 | 2397 | 0.376 | 0.515 | 0.329 | 0.450 | 0.357 | 0.379 | 0.363 |

## Validation split, mean MAE over the five horizons (all rows)

| target | persistence | physics_newton | physics_door | xgb_direct | xgb_delta | pgrl_newton | pgrl_door | xgb_direct_noevents | pgrl_newton_noevents | xgb_direct_norefs |
|---|---|---|---|---|---|---|---|---|---|---|
| SENSOR02 | 0.331 | 0.377 | 0.376 | 0.343 | 0.275 | 0.272 | 0.269 | 0.346 | 0.270 | 0.297 |
| SENSOR07 | 0.241 | 0.241 | 0.239 | 0.174 | 0.167 | 0.167 | 0.168 | 0.202 | 0.197 | 0.175 |
| SENSOR08 | 0.238 | 0.214 | 0.239 | 0.165 | 0.156 | 0.155 | 0.156 | 0.190 | 0.181 | 0.163 |

## Ablations (test MAE, all rows and disturbance slice)

| target | slice | horizon_min | xgb_direct | xgb_direct_noevents | xgb_direct_norefs | pgrl_newton | pgrl_newton_noevents | pgrl_door |
|---|---|---|---|---|---|---|---|---|
| SENSOR02 | all | 5 | 1.306 | 1.157 | 0.191 | 0.099 | 0.073 | 0.078 |
| SENSOR02 | all | 15 | 0.683 | 0.915 | 0.986 | 0.280 | 0.257 | 0.433 |
| SENSOR02 | all | 30 | 1.302 | 1.416 | 1.819 | 1.012 | 0.937 | 3.572 |
| SENSOR02 | disturbance | 5 | 0.664 | 0.637 | 0.408 | 0.374 | 0.366 | 0.391 |
| SENSOR02 | disturbance | 15 | 1.769 | 1.783 | 1.370 | 1.385 | 1.418 | 1.378 |
| SENSOR02 | disturbance | 30 | 2.750 | 3.453 | 2.670 | 2.995 | 3.194 | 1.889 |
| SENSOR07 | all | 5 | 0.153 | 0.137 | 0.157 | 0.138 | 0.139 | 0.138 |
| SENSOR07 | all | 15 | 0.268 | 0.243 | 0.260 | 0.224 | 0.230 | 0.241 |
| SENSOR07 | all | 30 | 0.405 | 0.385 | 0.436 | 0.359 | 0.376 | 0.376 |
| SENSOR07 | disturbance | 5 | 0.254 | 0.236 | 0.275 | 0.238 | 0.233 | 0.243 |
| SENSOR07 | disturbance | 15 | 0.504 | 0.595 | 0.506 | 0.495 | 0.560 | 0.533 |
| SENSOR07 | disturbance | 30 | 0.620 | 0.910 | 0.661 | 0.551 | 0.958 | 0.605 |
| SENSOR08 | all | 5 | 0.083 | 0.084 | 0.080 | 0.076 | 0.074 | 0.073 |
| SENSOR08 | all | 15 | 0.240 | 0.237 | 0.216 | 0.210 | 0.212 | 0.220 |
| SENSOR08 | all | 30 | 0.469 | 0.415 | 0.387 | 0.390 | 0.468 | 0.375 |
| SENSOR08 | disturbance | 5 | 0.161 | 0.155 | 0.165 | 0.155 | 0.141 | 0.152 |
| SENSOR08 | disturbance | 15 | 0.439 | 0.502 | 0.475 | 0.417 | 0.414 | 0.433 |
| SENSOR08 | disturbance | 30 | 0.760 | 0.857 | 0.609 | 0.560 | 1.021 | 0.551 |

`*_noevents` drop the door-state features (physics base without door forcing); `xgb_direct_norefs` drops the reference-sensor features.

## Input-resolution experiment (common target: 1-min mean at t+h; XGBoost-only, full features)

| target | split | horizon_min | MAE_1min_mean | MAE_1min_median | MAE_5s | MAE_disturbance_1min_mean | MAE_disturbance_1min_median | MAE_disturbance_5s |
|---|---|---|---|---|---|---|---|---|
| SENSOR07 | test | 5 | 0.153 | 0.154 | 0.133 | 0.254 | 0.268 | 0.208 |
| SENSOR07 | test | 15 | 0.268 | 0.272 | 0.268 | 0.504 | 0.566 | 0.517 |
| SENSOR07 | test | 30 | 0.405 | 0.424 | 0.399 | 0.620 | 0.683 | 0.592 |
| SENSOR07 | val | 5 | 0.094 | 0.097 | 0.096 | 0.182 | 0.179 | 0.168 |
| SENSOR07 | val | 15 | 0.174 | 0.177 | 0.179 | 0.449 | 0.441 | 0.452 |
| SENSOR07 | val | 30 | 0.255 | 0.254 | 0.257 | 0.655 | 0.639 | 0.650 |

Mean validation MAE over horizons: `1min_mean` 0.1739, `1min_median` 0.1760, `5s` 0.1779.

## Selected hyper-parameters (validation; primary target; all targets in `model_hyperparameters.csv`)

| target | family | horizon_min | max_depth | objective | best_iteration | val_MAE_best | n_train | n_val |
|---|---|---|---|---|---|---|---|---|
| SENSOR07 | xgb_direct | 5 | 4 | reg:absoluteerror | 774 | 0.094 | 7812 | 2554 |
| SENSOR07 | xgb_direct | 10 | 3 | reg:absoluteerror | 799 | 0.144 | 7812 | 2554 |
| SENSOR07 | xgb_direct | 15 | 3 | reg:absoluteerror | 798 | 0.174 | 7812 | 2554 |
| SENSOR07 | xgb_direct | 20 | 3 | reg:absoluteerror | 445 | 0.203 | 7812 | 2554 |
| SENSOR07 | xgb_direct | 30 | 3 | reg:absoluteerror | 522 | 0.255 | 7812 | 2554 |
| SENSOR07 | pgrl_door | 5 | 4 | reg:absoluteerror | 404 | 0.085 | 7812 | 2554 |
| SENSOR07 | pgrl_door | 10 | 4 | reg:absoluteerror | 420 | 0.137 | 7812 | 2554 |
| SENSOR07 | pgrl_door | 15 | 4 | reg:absoluteerror | 545 | 0.170 | 7812 | 2554 |
| SENSOR07 | pgrl_door | 20 | 4 | reg:absoluteerror | 401 | 0.199 | 7812 | 2554 |
| SENSOR07 | pgrl_door | 30 | 3 | reg:absoluteerror | 308 | 0.247 | 7812 | 2554 |

## Top-10 features of `pgrl_door` (gain), primary target, 15-min horizon

| feature | gain |
|---|---|
| open_minutes_win | 2.814 |
| door_open | 2.670 |
| R_SENSOR08 | 2.551 |
| min_since_open_start | 1.318 |
| dT_1m | 1.280 |
| T_rmin_15m | 1.093 |
| T_rmean_5m | 1.037 |
| T_lag_1m | 0.976 |
| n_open_starts_win | 0.854 |
| dT_30m | 0.833 |

Full tables (`model_results.csv`), trained models (`models/`, XGBoost JSON) and figures are regenerated by the script and are not committed.
