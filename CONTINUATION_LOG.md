# ColdPulse — Continuation Log (master handover)

Last updated: 2026-12-10, v0.6 app COMPLETE (session 3).

## 0. Shared-session protocol (two Claude accounts work on this repo)
1. Before any change: `list_commits` on `main`, then read this file and `PROJECT_STATUS.md`. Never overwrite or redo the other session's work; re-read a file right before replacing it.
2. After EVERY meaningful step: push code together with this log (progress, files, tests, errors, decisions, next action). Nothing important stays only in chat or the sandbox.
3. Before stopping or near a usage limit: push all working changes and update both documents.

## NEXT ACTION
v0.7 reliability: README rewrite (current status, app usage, full reproduction), end-to-end real-data checks, input validation review; then v0.8 (`.streamlit/config.toml`, demo scenario) and v0.9 (paper figures from committed tables, final docs, security review, checklist).

## 1. Objective and team rules
Software-only research project, Team NeuroSquad (Yash Bhalerao, Aarti Jaiswal, Lina Dhande, Vaibhav Khandare; guide Prof. Gopal Deshmukh; VIT Pune).
5-30 min temperature forecasting in a cold-storage room under door disturbances: persistence, Newton physics, XGBoost, physics-guided residual learning (PGRL). Dataset: Zenodo 10.5281/zenodo.15130001 (Henrichs, Stoll, Krupitzer 2025, CC BY 4.0). Deliverables: reproducible pipeline, evaluation, Streamlit historical replay (NOT live monitoring), paper evidence.
Rules: never fabricate results, citations, sensor mappings or events; imputed values are never observations; door opening is a disturbance, not an excursion; thresholds 2/4/6/8/10 degC are EXPERIMENTAL; no ZIP deliverables; push to `main`; dataset stays in branch `dataset-cache`; simple English/Hinglish, PowerShell commands.

## 2. Progress
v0.1 audit, v0.2 preprocessing, v0.3 physics, v0.4 models, v0.5 evaluation, v0.6 app: DONE (reports in `docs/` and `reports/`). v0.7 reliability (end-to-end tests, input validation, error handling, README), v0.8 deployment (`.streamlit/config.toml`, demo scenario, local fallback; team deploys with own Streamlit Cloud login), v0.9 polish (docs, security review, checklist): PENDING.

v0.6 app (4 pages, `st.navigation` in `app/streamlit_app.py`; page paths are RELATIVE to `app/`, an absolute Path fails):
- `app/views/replay.py`: SENSOR07 causal replay, validation-selected model, clear errors if data or training fails, threshold line, NaN shown as "—".
- `app/views/model_results.py`: v0.4 test MAE by horizon/slice/sensor (chart + table), validation selection, ablations, resolution, hyper-parameters, feature gain.
- `app/views/evaluation.py`: v0.5 bootstrap CI chart (Altair), alarms, rolling-origin, sensitivity, door phase, largest errors.
- `app/views/about.py`: question, data citation, pipeline, findings, limitations.
- `src/coldpulse/app/results.py`: parses the COMMITTED markdown tables (`reports/models/MODEL_RESULTS.md`, `reports/evaluation/EVALUATION_RESULTS.md`); no recomputation. `replay.data_status()` finds files case-insensitively.
- Tests: `tests/test_results.py` (3), `tests/test_app.py` (7 incl. 1 real-data replay test, skipped without data, about 100 s).
- Decision: 4 pages instead of the earlier "6 planned" (no overlap, no scope expansion). `streamlit>=1.40` (needs `st.navigation`).

Commits: v0.5 `411099c`, `02e90f4`; v0.6 `1b36ca1`, `5dc2f1b`, `a6f3941`, then the commit carrying this log (see `list_commits`).

## 3. Latest verification (2026-12-10, session 3, real data from `dataset-cache`, md5 ok)
- Full suite: **84 passed** (`PYTHONPATH=src pytest`, 106 s; includes real-data replay AppTest). Sandbox: pandas 3.0.6, streamlit 1.68, xgboost 3.4.1.
- `build()` retrained: `pgrl_newton`, mean val MAE 0.1672 (same as session 2), 91 s.
- `streamlit run app/streamlit_app.py` serves (health ok); entry point navigates to all 4 pages without exceptions.
- Errors met and fixed: `st.Page` with an absolute path -> page not found; helper named `test_*` in `src` collected by pytest (renamed `long_test_mae`); download tokens expire after a few minutes (list the folder again right before `curl`).

## 4. Research results and decisions
- Physics, test MAE SENSOR07 15 min door rows: persistence 0.851, Newton 0.851, door-forced 0.704.
- 15 min all rows: persistence 0.271, xgb_direct 0.268, xgb_delta 0.228, pgrl_newton 0.224, pgrl_door 0.241; door rows 30 min 1.204 -> 0.551-0.620.
- Block bootstrap: residual models beat persistence at 15 min. **No consistent benefit of the physical prior over a persistence-residual model**, so the app and paper must not claim one even though `pgrl_newton` is selected. Door-forced base worse than Newton base (+0.017 [0.004, 0.031]).
- Rolling origin consistent except first fold; 8 degC alarms caught 4/5 test events (median lead 12 min, tiny n); 5 min door-time delay raises 30-min door MAE 0.551 -> 0.768; `1min_mean` best resolution on validation (< 2 % margin).
- Splits (1 min): train 7812, val 2554, test 2584 origins, purge 30+30 min; about 9 door openings in test.
- Assumptions: right-labelled bins, valid if >= 75 % samples, no imputation; causal features; Tr constant over horizon; door Start/End meaning inferred; `lbl_out_of_room_inferred` is data-inferred.
- SENSOR07/02/06/08 complete (156835 preprocessed rows; raw SENSOR07 156885); 03/05/09 short.
- Limits: one 9-day experiment, no generalisation claim; SENSOR02 test period 82 % out-of-room.

## 5. Resume in a fresh sandbox
- Repo is PRIVATE: no `git clone`/`push`. Read and push with the GitHub connector (`push_files`, text only).
- To run code: list each folder under `src/coldpulse/` and `configs/` with `get_file_contents` (fields name, download_url) and `curl` the tokenised URLs (raw.githubusercontent.com works, zenodo.org does not).
- Data: same method on `dataset-cache`, `data/external/zenodo_15130001/`. Unzip Raw.zip into `data/raw/extracted/Raw/`; put `experiment_actions.csv` in `data/raw/` and restore CRLF (`sed 's/\r$//; s/$/\r/'`, md5 63507fe8...).
- `pip install --break-system-packages xgboost scipy streamlit pytest`; `PYTHONPATH=src pytest`. Pipeline scripts `scripts/run_v02.py` .. `run_v05.py` (bash limit 300 s; v0.4 about 3 min per target).
- Team (PowerShell): `pip install -r requirements.txt`; `python scripts/download_dataset.py --files Raw.zip experiment_actions.csv`; `streamlit run app/streamlit_app.py`.
- Decisions and paper notes: `docs/TECHNICAL_DECISIONS.md`, `RESEARCH_GAP.md`, `RESEARCH_NOTES.md`, `MODEL_EVALUATION_REPORT.md`.
