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
