# ColdPulse — Continuation Log (handover document)

> Any new Claude session or developer: read this file first, then `PROJECT_STATUS.md`, `docs/TECHNICAL_DECISIONS.md`, `docs/MODEL_EVALUATION_REPORT.md`.
> Keep this file updated after every milestone and before any usage limit is reached. Last updated: 2026-12-09 (see "Latest commits").

## 1. Objective and research direction
Software-only research project (Team NeuroSquad: Yash Bhalerao, Aarti Jaiswal, Lina Dhande, Vaibhav Khandare; guide Prof. Gopal Deshmukh; VIT Pune).
Multi-horizon (5-30 min) temperature forecasting in a cold-storage room under door-opening disturbances, comparing persistence, Newton-cooling physics,
XGBoost-only and physics-guided residual learning (PGRL) on the public Zenodo dataset 10.5281/zenodo.15130001 (Henrichs, Stoll, Krupitzer 2025, CC BY 4.0).
Deliverables: reproducible pipeline, evaluation, Streamlit app with historical replay (NOT live monitoring), research-paper evidence.
**Rules (from the team):** never fabricate results/citations/sensor mappings/events; no imputed value treated as an observation; door opening = disturbance, not excursion; thresholds 2/4/6/8/10 degC are EXPERIMENTAL only;
no ZIP deliverables; push to `main` of `yashbhalerao-dev/ColdPulse`; keep the dataset in branch `dataset-cache`; communicate in simple English/Hinglish, PowerShell commands for the team.

## 2. Version status (verified against GitHub + real-data runs)
| Version | Status | Evidence |
|---|---|---|
| v0.1 repo + dataset audit | DONE (team ran on real data, all 8 md5 matched) | `docs/DATASET_AUDIT_REPORT.md`, `docs/AUDIT_REVIEW.md` |
| v0.2 preprocessing | DONE (team run + independent reproduction; leakage checks pass) | `docs/DATA_QUALITY_REPORT.md`, `docs/RESEARCH_NOTES.md` D3 |
| v0.3 physics | DONE | `reports/physics/PHYSICS_RESULTS.md`, `docs/PHYSICS_MODEL_REPORT.md` |
| v0.4 XGBoost + PGRL | DONE | `reports/models/MODEL_RESULTS.md`, `docs/MODEL_REPORT.md` |
| v0.5 research evaluation | DONE | `reports/evaluation/EVALUATION_RESULTS.md`, `docs/MODEL_EVALUATION_REPORT.md` |
| v0.6 Streamlit app | PENDING (next) | see section 9 |
| v0.7 integration/reliability | PENDING | |
| v0.8 deployment/demo prep | PENDING (deploy needs the team's Streamlit Cloud account) | |
| v0.9 polish/release | PENDING | |

## 3. Branches and commits
- `main` (code + docs). v0.1: `1ef9d02`..`d0627b9`; v0.2: `4bd38e8`, `70994b3`, `5080eb9` (team run `8dba8e2`); v0.3: `f535906`, `6074d98`, `b1b018a`, `5c2a194`; v0.4: `30e59c0`, `8bd21c1`; v0.5 code `411099c`; later commits: see `git log` / PROJECT_STATUS.md.
- `dataset-cache` (`abaea28`): contains a copy of the project plus the dataset under `data/external/zenodo_15130001/` (Raw.zip, Preprocessed.zip, experiment_actions.csv, overview.csv, notebooks, .ino, .png). Do not merge into main.
- Repo is PRIVATE; Claude's sandbox cannot `git clone`/`push`. Code is pushed with the GitHub connector tools (`push_files`, text only; no binaries).

## 4. How to resume in a fresh Claude sandbox (about 5 minutes)
1. `get_file_contents` on branch `refs/heads/dataset-cache`, path `data/external/zenodo_15130001` -> each file has a tokenised `download_url`; `curl -o data/raw/<name> "<url>"` (raw.githubusercontent.com is reachable; zenodo.org is NOT).
2. Zips are byte-identical to Zenodo. `experiment_actions.csv` and `overview.csv` lost CRLF in git: run `sed 's/\r$//; s/$/\r/' f > f.crlf` to restore the published md5 (63507fe8..., 05f16806...).
3. Rebuild the code tree: there is no git access, so recreate files from GitHub with `get_file_contents` per directory (or work only on new files and push them). Prefer doing this at the start of a session: read `src/`, `tests/`, `scripts/`, `configs/` and write them into `/home/claude/ColdPulse`.
4. `pip install --break-system-packages -e . pytest xgboost scipy matplotlib pandas numpy` (+ `streamlit plotly` from v0.6). `python scripts/download_dataset.py --files Raw.zip Preprocessed.zip experiment_actions.csv overview.csv` verifies md5 and extracts to `data/raw/extracted/`.
5. `pytest` (70 tests), then `python scripts/run_v02.py` ... `run_v05.py` (see README). Bash calls are limited to 300 s: `run_v04.py --targets X` takes about 3 min per target; v0.5 parts run separately.
6. Verification trick: compare local `git hash-object` / `git write-tree` SHAs with the directory listings from `get_file_contents` to prove GitHub equals the tested local copy.

## 5. Important files
- Config: `configs/dataset.json` (md5s, licence), `audit.json`, `preprocess.json` (targets, refs, resolutions, windows, split, regime).
- Code: `src/coldpulse/{data,audit,preprocess,physics,evaluation,experiments,models}/`; scripts `scripts/run_audit.py|run_v02.py..run_v05.py|download_dataset.py`.
- Reports committed: `docs/*.md`, `reports/{audit,preprocessing,physics,models,evaluation}/*.md`. Not committed (regenerated): CSV tables, SVG figures, `models/` (XGBoost JSON), `data/processed/`, `reports/models/parts/preds_*.csv.gz`.
- Docs for papers: `docs/RESEARCH_GAP.md`, `RESEARCH_NOTES.md` (verified facts by source), `TECHNICAL_DECISIONS.md` (30 numbered decisions), `MODEL_EVALUATION_REPORT.md` (claims supported / not supported).

## 6. Experiments actually executed (all on the real dataset, 1-min mean, seed 0)
- Audit: 9 sensors, 5 s sampling, SENSOR07/02/06/08 complete (156 835 rows); SENSOR03/05/09 short; preprocessed files = raw trimmed + NaN-padded, nothing imputed; action log has no sensor-move rows.
- Splits (1 min): train 7 812 / val 2 554 / test 2 584 origins; purge 30+30 min; test has about 9 door-open intervals.
- Physics (test MAE, SENSOR07, 15 min, door rows): persistence 0.851, Newton 0.851 (tau -> 5000 = persistence), door-forced 0.704.
- Models (SENSOR07 test, 15 min all rows): persistence 0.271, xgb_direct 0.268, xgb_delta 0.228, pgrl_newton 0.224, pgrl_door 0.241; door rows 30 min: 1.204 -> 0.551-0.620.
- Evaluation: block bootstrap shows learned residual models beat persistence at 15 min (CI excludes 0); **no consistent benefit of the physical prior vs a persistence-residual model**; door-forced base is worse than Newton base (+0.017 [0.004, 0.031]); rolling-origin consistent across days except the first fold; 8 degC alarms detect 4/5 test events (median lead 12 min; descriptive, tiny n); door-time delay of 5 min hurts (30-min door MAE 0.551 -> 0.768).
- Resolution experiment: `1min_mean` best on validation (margin < 2 %).

## 7. Methods, assumptions, formulas
- Newton cooling with forcing: `T(t+h) = Teq + (T - Teq) e^(-h/tau) + F tau (1 - e^(-h/tau))`, `Teq = gain*Tr + offset`, `F = q * door_open(t)`; Tr held constant over the horizon; verified against `solve_ivp`.
- Aggregation: right-labelled bins `(t-step, t]`, bin valid if >= 75 % of nominal samples; NaN otherwise; no imputation.
- Features causal (tested by deleting all data after a cut); door features from state at/before the origin; `lbl_*` columns are evaluation labels only; `lbl_out_of_room_inferred` = T - R_med > 5 degC for 10 min (data-inferred, not logged).
- Selection: fit on train, grid + early stopping on validation, test only for reporting; XGBoost seed 0, single thread (bit-for-bit reproducible).
- Door Start/End semantics are inferred (98 of 99 consecutive door rows chain End -> next Start); not documented by the data authors.

## 8. Known issues / blockers
- Only about 9 door openings in the test period; one 9-day experiment; no generalisation claim.
- SENSOR02 (movable crate) test period is 82 % out-of-room; physical bases fail there; needs regime-aware modelling (not done; optional).
- `git tag` and binary pushes impossible through the connector; large outputs regenerated by scripts.
- Streamlit Community Cloud deployment needs the team's GitHub/Streamlit login (only they can do it).
- No external API keys required anywhere.

## 9. Exact next steps (execution order)
1. v0.6: `src/coldpulse/app/` services (data+model loading with caching, risk engine, replay engine) + `app/streamlit_app.py` (6 pages) + tests (unit + `streamlit.testing.v1.AppTest`). Models from `models/*.json` or trained at first start (train split only). Replay must reveal data only up to the replay time; forecasts from causal features; banner "historical replay, not live monitoring"; forecast risk and observed breach shown separately; user-set EXPERIMENTAL thresholds.
2. v0.7: end-to-end tests, input validation, error handling, performance (cache), dependency check; update README.
3. v0.8: `.streamlit/config.toml`, deployment notes, demo replay scenario, local fallback; ask the team to deploy on Streamlit Community Cloud.
4. v0.9: UI polish, consistent terminology, final README/architecture/methodology docs, security review (no secrets), cleanup, final checklist.
5. After every milestone: update this file + `PROJECT_STATUS.md`, push, verify checksums.
