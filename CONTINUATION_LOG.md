# ColdPulse — Continuation Log (handover document)

> Any new Claude session or developer: read this file first, then `PROJECT_STATUS.md`, `docs/TECHNICAL_DECISIONS.md`, `docs/MODEL_EVALUATION_REPORT.md`.
> Keep this file updated after every milestone and before any usage limit is reached. Last updated: 2026-12-10 (v0.6 part 1).

## 1. Objective and research direction
Software-only research project (Team NeuroSquad: Yash Bhalerao, Aarti Jaiswal, Lina Dhande, Vaibhav Khandare; guide Prof. Gopal Deshmukh; VIT Pune).
Multi-horizon (5-30 min) temperature forecasting in a cold-storage room under door-opening disturbances, comparing persistence, Newton-cooling physics,
XGBoost-only and physics-guided residual learning (PGRL) on the public Zenodo dataset 10.5281/zenodo.15130001 (Henrichs, Stoll, Krupitzer 2025, CC BY 4.0).
Deliverables: reproducible pipeline, evaluation, Streamlit app with historical replay (NOT live monitoring), research-paper evidence.
**Rules (from the team):** never fabricate results/citations/sensor mappings/events; no imputed value treated as an observation; door opening = disturbance, not excursion; thresholds 2/4/6/8/10 degC are EXPERIMENTAL only;
no ZIP deliverables; push to `main` of `yashbhalerao-dev/ColdPulse`; keep the dataset in branch `dataset-cache`; communicate in simple English/Hinglish, PowerShell commands for the team.

## 2. Version status
| Version | Status | Evidence |
|---|---|---|
| v0.1 repo + dataset audit | DONE (team ran on real data, all 8 md5 matched) | `docs/DATASET_AUDIT_REPORT.md`, `docs/AUDIT_REVIEW.md` |
| v0.2 preprocessing | DONE (team run + independent reproduction; leakage checks pass) | `docs/DATA_QUALITY_REPORT.md`, `docs/RESEARCH_NOTES.md` D3 |
| v0.3 physics | DONE | `reports/physics/PHYSICS_RESULTS.md`, `docs/PHYSICS_MODEL_REPORT.md` |
| v0.4 XGBoost + PGRL | DONE | `reports/models/MODEL_RESULTS.md`, `docs/MODEL_REPORT.md` |
| v0.5 research evaluation | DONE | `reports/evaluation/EVALUATION_RESULTS.md`, `docs/MODEL_EVALUATION_REPORT.md` |
| v0.6 Streamlit app | IN PROGRESS | section 9 |
| v0.7 integration/reliability | PENDING | |
| v0.8 deployment/demo prep | PENDING (deploy needs the team's Streamlit Cloud account) | |
| v0.9 polish/release | PENDING | |

## 3. Branches and commits
- `main` (code + docs). v0.1: `1ef9d02`..`d0627b9`; v0.2: `4bd38e8`, `70994b3`, `5080eb9` (team run `8dba8e2`); v0.3: `f535906`, `6074d98`, `b1b018a`, `5c2a194`; v0.4: `30e59c0`, `8bd21c1`; v0.5: `411099c`, `02e90f4`; v0.6 part 1: `1b36ca1` and the commit updating this log.
- `dataset-cache` (`abaea28`): copy of the project plus the dataset under `data/external/zenodo_15130001/` (Raw.zip, Preprocessed.zip, experiment_actions.csv, overview.csv, notebooks, .ino, .png). Do not merge into main.
- Repo is PRIVATE; Claude's sandbox cannot `git clone`/`push`. Code is pushed with the GitHub connector tools (`push_files`, text only; no binaries).

## 4. How to resume in a fresh Claude sandbox
1. `get_file_contents` on `refs/heads/dataset-cache`, path `data/external/zenodo_15130001` -> each file has a tokenised `download_url`; `curl -o data/raw/<n> "<url>"` (raw.githubusercontent.com is reachable; zenodo.org is NOT).
2. Zips are byte-identical to Zenodo. `experiment_actions.csv` and `overview.csv` lost CRLF in git: run `sed 's/\r$//; s/$/\r/' f > f.crlf` to restore the published md5 (63507fe8..., 05f16806...).
3. Rebuild the code tree: no git access, so recreate files with `get_file_contents` per directory (read `src/`, `tests/`, `scripts/`, `configs/` into `/home/claude/ColdPulse`), or work only on new files.
4. `pip install --break-system-packages -e . pytest xgboost scipy matplotlib pandas numpy streamlit`. `python scripts/download_dataset.py --files Raw.zip Preprocessed.zip experiment_actions.csv overview.csv` verifies md5 and extracts to `data/raw/extracted/<zip name>/`.
5. `pytest` (70 tests up to v0.5, plus 3 replay tests), then `python scripts/run_v02.py` ... `run_v05.py`. Bash calls are limited to 300 s: `run_v04.py --targets X` takes about 3 min per target; v0.5 parts run separately.
6. Verification: compare local `git hash-object` / `git write-tree` SHAs with `get_file_contents` listings.

## 5. Important files
- Config: `configs/dataset.json` (md5s, licence), `audit.json`, `preprocess.json` (targets, refs, resolutions, windows, split, regime).
- Code: `src/coldpulse/{data,audit,preprocess,physics,evaluation,experiments,models,app}/`; `app/streamlit_app.py`; scripts `run_audit.py|run_v02.py..run_v05.py|download_dataset.py`.
- Reports committed: `docs/*.md`, `reports/{audit,preprocessing,physics,models,evaluation}/*.md`. Not committed (regenerated): CSV tables, SVG figures, `models/` (XGBoost JSON), `data/processed/`, `reports/models/parts/preds_*.csv.gz`.
- Docs for papers: `docs/RESEARCH_GAP.md`, `RESEARCH_NOTES.md`, `TECHNICAL_DECISIONS.md` (30 numbered decisions), `MODEL_EVALUATION_REPORT.md` (claims supported / not supported).

## 6. Experiments actually executed (real dataset, 1-min mean, seed 0)
- Audit: 9 sensors, 5 s sampling. SENSOR07/02/06/08 complete: 156 835 rows in the preprocessed files (raw SENSOR07 has 156 885). SENSOR03/05/09 short; preprocessed = raw trimmed + NaN-padded, nothing imputed; action log has no sensor-move rows.
- Splits (1 min): train 7 812 / val 2 554 / test 2 584 origins; purge 30+30 min; test has about 9 door-open intervals.
- Physics (test MAE, SENSOR07, 15 min, door rows): persistence 0.851, Newton 0.851 (tau -> 5000 = persistence), door-forced 0.704.
- Models (SENSOR07 test, 15 min all rows): persistence 0.271, xgb_direct 0.268, xgb_delta 0.228, pgrl_newton 0.224, pgrl_door 0.241; door rows 30 min: 1.204 -> 0.551-0.620.
- Evaluation: block bootstrap shows learned residual models beat persistence at 15 min (CI excludes 0); **no consistent benefit of the physical prior vs a persistence-residual model**; door-forced base is worse than Newton base (+0.017 [0.004, 0.031]); rolling-origin consistent across days except the first fold; 8 degC alarms detect 4/5 test events (median lead 12 min; descriptive, tiny n); door-time delay of 5 min hurts (30-min door MAE 0.551 -> 0.768).
- Resolution experiment: `1min_mean` best on validation (margin < 2 %).

## 7. Methods, assumptions, formulas
- Newton cooling with forcing: `T(t+h) = Teq + (T - Teq) e^(-h/tau) + F tau (1 - e^(-h/tau))`, `Teq = gain*Tr + offset`, `F = q * door_open(t)`; Tr held constant over the horizon; verified against `solve_ivp`.
- Aggregation: right-labelled bins `(t-step, t]`, bin valid if >= 75 % of nominal samples; NaN otherwise; no imputation.
- Features causal (tested by deleting all data after a cut); door features from state at/before the origin; `lbl_*` columns are evaluation labels only; `lbl_out_of_room_inferred` = T - R_med > 5 degC for 10 min (data-inferred, not logged).
- Selection: fit on train, grid + early stopping on validation, test only for reporting; XGBoost seed 0, single thread.
- Door Start/End semantics are inferred (98 of 99 consecutive door rows chain End -> next Start); not documented by the data authors.

## 8. Known issues / blockers
- Only about 9 door openings in the test period; one 9-day experiment; no generalisation claim.
- SENSOR02 (movable crate) test period is 82 % out-of-room; physical bases fail there; regime-aware modelling not done (optional).
- `git tag` and binary pushes impossible through the connector.
- Streamlit Community Cloud deployment needs the team's own login.
- No external API keys required.

## 9. v0.6 state and next steps
Done: `src/coldpulse/app/replay.py` (causal replay, 75 % bin rule, observed breach and forecast risk separate), one-page `app/streamlit_app.py` reading `data/raw/extracted/Raw/SENSOR07.CSV` (override: `COLDPULSE_CSV`), `tests/test_replay.py`, streamlit in requirements. AppTest run on real data: no exceptions. Forecast is PERSISTENCE ONLY.
1. Connect v0.4 models: reuse repo loader, causal features and door features; train on train split only; pass to `assess(forecast=...)` with a 5-30 min horizon; label the horizon in the UI; mark replay times inside the train split.
2. Remaining pages (6 planned in total), model-loading cache, AppTest in `tests/`, run the full test suite.
3. v0.7: end-to-end tests, input validation, error handling, performance, dependency check; update README.
4. v0.8: `.streamlit/config.toml`, deployment notes, demo replay scenario, local fallback; team deploys on Streamlit Community Cloud.
5. v0.9: UI polish, terminology, final docs, security review (no secrets), checklist.
After every milestone: update this file + `PROJECT_STATUS.md`, push, verify.
