# Technical Decisions

| # | Decision | Reason | Alternatives rejected |
|---|----------|--------|-----------------------|
| 1 | `src/` layout with `pip install -e .` (via `requirements.txt`) | Clean imports, runs from a fresh clone, no path hacks in tests | Flat scripts with sys.path edits only |
| 2 | v0.1 requirements limited to numpy, pandas, matplotlib, pytest | Only declare dependencies the code actually uses; XGBoost/SciPy/Streamlit etc. are added when used | Pinning the full final stack now |
| 3 | Dataset downloaded by script, md5-verified, never committed | CC BY 4.0 permits redistribution, but a download script keeps provenance explicit and the repo small | Committing the 11 MB raw files |
| 4 | Sensor id = file-name stem; no placement mapping assumed | Placement is not in the logger CSVs; guessing would be invented provenance | Hard-coding "7 fixed + 2 movable" |
| 5 | Loader preserves row order | So out-of-order timestamps are detectable | Sorting on load |
| 6 | Threshold crossings use experimental thresholds in `configs/audit.json` with a minimum duration | Avoid treating one noisy DHT22 sample as an excursion; no universal limit assumed | Fixed 8 °C |
| 7 | Audit does not pick a target sensor | Target choice is a methodology decision requiring team approval | Auto-selecting the most complete sensor |
| 8 | MIT licence for original code | Permissive, simple; dataset keeps CC BY 4.0 separately | Apache-2.0 (also fine; change if the team prefers) |
| 9 | Dedicated parser for the action-log layout (`Date`, `Action`, `Start Time`, `End Time`); time-only columns are refused | The real `experiment_actions.csv` has a time-only column that a generic parser silently dated as "today" (caught while testing on the real file) | Generic timestamp guessing only |
| 10 | Targets: SENSOR07 primary, SENSOR02 secondary, SENSOR08 comparison; 03/05/09 excluded | Team decision based on audit coverage; keeps a fixed sensor as the primary (continuous, no relocation) | Auto-selecting by variance |
| 11 | All datasets are built from the RAW logger files; raw 5 s values are preserved | Authors' preprocessed files are only used for a cross-check, so imputed values cannot leak in | Training on the preprocessed files |
| 12 | Right-labelled bins `(t-step, t]`; bins with < 75 % of nominal readings are NaN; no interpolation | The value at t uses no later reading; missing stays missing | Left-labelled bins; forward-fill |
| 13 | Resolutions `5s`, `1min_mean`, `1min_median` all built; the final one is chosen from experiment results | Team instruction; avoids deciding by assumption | Fixing 1 min now |
| 14 | Chronological 60/20/20 split with purge: an origin is kept only if [t-30 min, t+30 min] lies inside its split | No shared information across splits; no random shuffling | Plain fractions; random K-fold |
| 15 | Door features use door state at/before the origin only (open now, minutes since open/close, openings and open-minutes in the last 60 min, product moves in the last 60 min); `lbl_disturbance` is an evaluation label, not an input | Causal; also lets us report results with and without event features | Using future End times |
| 16 | Leakage is tested by deleting all observations after a cut and requiring identical features at every earlier origin (also demonstrated to fail on a deliberately leaky feature) | Direct test of "no future information" | Review by eye |
| 17 | High-temperature periods are described (data-inferred segments), never deleted | Team instruction; they may be real relocation/out-of-room periods | Automatic outlier removal |
| 18 | Physics family: Newton cooling with variants (`tau`, `tau_offset`, `tau_affine`) plus a door-open forcing variant (`tau_door`); parameters fitted on train, variant/reference chosen on validation | Plain relaxation toward other room sensors did not beat persistence on validation; the forcing term is physically motivated and tested against an ODE solver. Disclosed: the idea came from validation-only exploration | Using test results to tune; PINNs/LSTM (not mandatory) |
| 19 | `lbl_out_of_room_inferred` (causal rule: sensor > 5 degC above room reference for the last 10 min) is an EVALUATION label only | SENSOR02 spends most of the test split near ambient; results must be stratified | Deleting those periods (team instruction: keep them) |
| 20 | Large generated artefacts (full result CSVs, SVG figures, processed datasets) are re-created by scripts and not committed; summaries, reports and the code are committed | Everything is reproducible from the dataset in minutes; keeps the repository small and reviewable | Committing every output |
| 21 | Dataset obtained from the `dataset-cache` branch: zips are byte-identical to Zenodo (md5 verified); the two CSV files lost their CRLF line endings in git and match the published md5 again after restoring CRLF | Provenance documented rather than assumed | Treating the branch copy as authoritative |
| 22 | Logger CSV discovery is case-insensitive (`SENSOR01.CSV`) | The real files use upper-case `.CSV`; found when running on Linux | Case-sensitive glob |
