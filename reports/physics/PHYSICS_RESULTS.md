# Physics baseline results (auto-generated)

Measured by `python scripts/run_v03.py`. Parameters fitted on the training split; model variants chosen on validation; the test split was never used for any choice. MAE in degC; `n` = scored rows (identical for all models). Results at different resolutions use different targets and are **not comparable with each other**; the detailed tables below use `1min_mean`.

## Test split, `1min_mean`

### SENSOR02

| slice | horizon_min | n | persistence | physics_newton | physics_door |
|---|---|---|---|---|---|
| all | 5 | 2579 | 0.107 | 0.511 | 0.626 |
| all | 15 | 2569 | 0.301 | 1.456 | 1.777 |
| all | 30 | 2554 | 0.581 | 2.724 | 3.298 |
| disturbance | 5 | 179 | 0.944 | 0.939 | 0.945 |
| disturbance | 15 | 169 | 2.530 | 2.342 | 2.460 |
| disturbance | 30 | 157 | 4.432 | 3.646 | 4.123 |
| in_room | 5 | 451 | 0.312 | 0.296 | 0.296 |
| in_room | 15 | 441 | 0.857 | 0.802 | 0.810 |
| in_room | 30 | 426 | 1.634 | 1.521 | 1.552 |
| out_of_room | 5 | 2128 | 0.064 | 0.556 | 0.696 |
| out_of_room | 15 | 2128 | 0.186 | 1.591 | 1.978 |
| out_of_room | 30 | 2128 | 0.370 | 2.965 | 3.648 |
| quiet | 5 | 2400 | 0.045 | 0.479 | 0.602 |
| quiet | 15 | 2400 | 0.144 | 1.393 | 1.729 |
| quiet | 30 | 2397 | 0.328 | 2.664 | 3.244 |

### SENSOR07

| slice | horizon_min | n | persistence | physics_newton | physics_door |
|---|---|---|---|---|---|
| all | 5 | 2579 | 0.145 | 0.145 | 0.141 |
| all | 15 | 2569 | 0.271 | 0.272 | 0.258 |
| all | 30 | 2554 | 0.386 | 0.389 | 0.382 |
| disturbance | 5 | 179 | 0.340 | 0.340 | 0.277 |
| disturbance | 15 | 169 | 0.851 | 0.851 | 0.704 |
| disturbance | 30 | 157 | 1.204 | 1.205 | 1.043 |
| in_room | 5 | 2579 | 0.145 | 0.145 | 0.141 |
| in_room | 15 | 2569 | 0.271 | 0.272 | 0.258 |
| in_room | 30 | 2554 | 0.386 | 0.389 | 0.382 |
| quiet | 5 | 2400 | 0.130 | 0.130 | 0.131 |
| quiet | 15 | 2400 | 0.230 | 0.231 | 0.226 |
| quiet | 30 | 2397 | 0.333 | 0.335 | 0.338 |

### SENSOR08

| slice | horizon_min | n | persistence | physics_newton | physics_door |
|---|---|---|---|---|---|
| all | 5 | 2579 | 0.110 | 0.156 | 0.091 |
| all | 15 | 2569 | 0.271 | 0.369 | 0.228 |
| all | 30 | 2554 | 0.431 | 0.549 | 0.371 |
| disturbance | 5 | 179 | 0.313 | 0.257 | 0.201 |
| disturbance | 15 | 169 | 0.847 | 0.690 | 0.576 |
| disturbance | 30 | 157 | 1.267 | 1.063 | 1.004 |
| in_room | 5 | 2579 | 0.110 | 0.156 | 0.091 |
| in_room | 15 | 2569 | 0.271 | 0.369 | 0.228 |
| in_room | 30 | 2554 | 0.431 | 0.549 | 0.371 |
| quiet | 5 | 2400 | 0.095 | 0.149 | 0.083 |
| quiet | 15 | 2400 | 0.230 | 0.347 | 0.203 |
| quiet | 30 | 2397 | 0.376 | 0.515 | 0.329 |

## Robustness across resolutions (test MAE, horizon 15 min; each resolution has its own target)

| target | resolution | slice | persistence | physics_newton | physics_door |
|---|---|---|---|---|---|
| SENSOR02 | 1min_mean | all | 0.301 | 1.456 | 1.777 |
| SENSOR02 | 1min_mean | disturbance | 2.530 | 2.342 | 2.460 |
| SENSOR02 | 1min_median | all | 0.301 | 1.457 | 1.779 |
| SENSOR02 | 1min_median | disturbance | 2.530 | 2.343 | 2.463 |
| SENSOR02 | 5s | all | 0.304 | 1.457 | 1.735 |
| SENSOR02 | 5s | disturbance | 2.480 | 2.298 | 2.410 |
| SENSOR07 | 1min_mean | all | 0.271 | 0.272 | 0.258 |
| SENSOR07 | 1min_mean | disturbance | 0.851 | 0.851 | 0.704 |
| SENSOR07 | 1min_median | all | 0.271 | 0.272 | 0.260 |
| SENSOR07 | 1min_median | disturbance | 0.849 | 0.850 | 0.705 |
| SENSOR07 | 5s | all | 0.272 | 0.273 | 0.263 |
| SENSOR07 | 5s | disturbance | 0.838 | 0.838 | 0.727 |
| SENSOR08 | 1min_mean | all | 0.271 | 0.369 | 0.228 |
| SENSOR08 | 1min_mean | disturbance | 0.847 | 0.690 | 0.576 |
| SENSOR08 | 1min_median | all | 0.271 | 0.370 | 0.229 |
| SENSOR08 | 1min_median | disturbance | 0.848 | 0.690 | 0.577 |
| SENSOR08 | 5s | all | 0.271 | 0.368 | 0.234 |
| SENSOR08 | 5s | disturbance | 0.838 | 0.686 | 0.602 |

## Fitted parameters (training split only, `1min_mean`)

| target | model | variant | reference | tau_min | offset_c | gain | forcing_c_per_min | train_rmse | n_train_rows |
|---|---|---|---|---|---|---|---|---|---|
| SENSOR07 | physics_newton | tau | R_med | 5000.000 | 0.000 | 1.000 | 0.000 | 0.627 | 7812 |
| SENSOR07 | physics_door | tau_door | R_SENSOR08 | 46.913 | -3.428 | 1.000 | 0.044 | 0.601 | 7812 |
| SENSOR02 | physics_newton | tau | R_SENSOR07 | 141.645 | 0.000 | 1.000 | 0.000 | 2.169 | 7812 |
| SENSOR02 | physics_door | tau_door | R_SENSOR06 | 107.460 | 1.046 | 1.000 | 0.078 | 2.133 | 7812 |
| SENSOR08 | physics_newton | tau_affine | R_SENSOR06 | 15.311 | 4.807 | 0.886 | 0.000 | 0.551 | 7812 |
| SENSOR08 | physics_door | tau_door | R_SENSOR07 | 21.339 | 2.965 | 1.000 | 0.063 | 0.530 | 7812 |

A fitted tau at the upper bound (5000 min) means the data prefer no relaxation at all (the model collapses to persistence).

## Consistency check: median implied time constant per horizon (min, training split)

| target | model | 5 | 10 | 15 | 20 | 30 |
|---|---|---|---|---|---|---|
| SENSOR02 | physics_door | 15.152 | 21.326 | 27.990 | 32.301 | 49.845 |
| SENSOR02 | physics_newton | 10.841 | 18.297 | 23.279 | 28.854 | 38.049 |
| SENSOR07 | physics_door | 9.923 | 17.285 | 25.229 | 33.739 | 48.821 |
| SENSOR07 | physics_newton | 44.569 | 53.043 | 73.592 | 83.958 | 115.892 |
| SENSOR08 | physics_door | 9.025 | 15.090 | 21.941 | 30.532 | 49.756 |
| SENSOR08 | physics_newton | 10.315 | 13.865 | 18.651 | 25.547 | 51.639 |

If a single first-order exponential were exact, the values in a row would be equal. Strong spread = weak first-order assumption.

Figures (`physics_*.svg`) and the full tables (`physics_results.csv`, `physics_candidates_validation.csv`) are written to this folder by the script and are not committed. All parameters for all resolutions are in `physics_params.json`.
