# ColdPulse — Continuation Log (master handover)

Last updated: 2026-12-10, v0.7 / v0.8 in progress.

## 0. Shared-session protocol (two Claude accounts work on this repo)
1. Before any change: `list_commits` on `main`, then read this file and `PROJECT_STATUS.md`. Never overwrite or redo the other session's work; re-read a file right before replacing it.
2. After EVERY meaningful step: push code together with this log (progress, files, tests, errors, decisions, next action). Nothing important stays only in chat or the sandbox.
3. Before stopping or near a usage limit: push all working changes and update both documents.

## NEXT ACTION
1. v0.8 blocker: the dataset is git-ignored and not on `main`, so a Streamlit Cloud deployment has no data. Make the replay page fetch `Raw.zip` and `experiment_actions.csv` from Zenodo when missing, reusing `src/coldpulse/data/download.py` (md5-checked); test it; add deployment notes. The team deploys with its own login.
2. Finish v0.7: input validation review; run the full test suite again.
3. v0.9: paper figures from committed tables, security review (no secrets or tokens), final checklist.

## 1. Objective and team rules
Software-only research project, Team NeuroSquad (Yash Bhalerao, Aarti Jaiswal, Lina Dhande, Vaibhav Khandare; guide Prof. Gopal Deshmukh; VIT Pune).
5-30 min temperature forecasting under door disturbances: persistence, Newton physics, XGBoost, PGRL. Dataset: Zenodo 10.5281/zenodo.15130001 (Henrichs, Stoll, Krupitzer 2025, CC BY 4.0). Deliverables: reproducible pipeline, evaluation, Streamlit historical replay (NOT live monitoring), paper evidence.
Rules: never fabricate results, citations, sensor mappings or events; imputed values are never observations; door opening is a disturbance, not an excursion; thresholds 2/4/6/8/10 degC are EXPERIMENTAL; no ZIP deliverables; push to `main`; dataset stays in branch `dataset-cache`; simple English/Hinglish, PowerShell commands.

## 2. Progress
v0.1-v0.6 DONE. v0.7, v0.8 IN PROGRESS. v0.9 PENDING.
- App: `app/streamlit_app.py` (`st.navigation`, page paths RELATIVE to `app/`), `app/views/{replay,model_results,evaluation,about}.py`, `src/coldpulse/app/{replay,forecast,results}.py`, `tests/test_{replay,forecast,results,app}.py`.
- v0.7: `scripts/export_preds.py` (v0.5 needs it), README rewritten, overclaim fixed in `about.py`.
- v0.8: `.streamlit/config.toml`, `docs/DEMO.md` (all 5 test crossings incl. the miss, plus a failure case).

Commits: v0.6 `1b36ca1`, `5dc2f1b`, `a6f3941`, `a29c589`; v0.7 `1d5bfb3`, then the commit carrying this log.

## 3. Latest verification (real data)
- Predictions exported for SENSOR07, 08, 02; v0.5 bootstrap: all 40 rows identical to the committed report. Phase table (16 MAE values) also reproduced. Alarms, rolling and sensitivity parts not re-run.
- Demo timestamps computed from those predictions (4 of 5 events alarmed, as in the report).
- Full suite last run at `a29c589`: 84 passed. Not re-run after the `about.py` text edit.
- App model: `pgrl_newton`, chosen on validation (mean val MAE 0.1672).
- Known: `export_preds.py` takes too long for 2 sensors in one 300 s call, run one at a time; download tokens expire after a few minutes.

## 4. Research results and decisions
- 15 min all rows SENSOR07: persistence 0.271, xgb_direct 0.268, xgb_delta 0.228, pgrl_newton 0.224, pgrl_door 0.241. Door rows 30 min: 1.204 -> 0.551-0.620. Physics door rows 15 min: persistence 0.851, Newton 0.851, door-forced 0.704.
- Claims: `xgb_delta` and `pgrl_newton` beat persistence at 15 min (SENSOR07, 08); `pgrl_door` not established on SENSOR07 at 15 min; nothing established at 30 min over all rows. No consistent benefit of the physical prior. Door-forced base worse than Newton base (+0.017 [0.004, 0.031]).
- Paper caution: a claim that door-STATE features cause the gain (report section 3, point i) rests on the `*_noevents` ablation, which has no bootstrap interval. Check before writing it.
- Rolling origin consistent except first fold; 5 min door-time delay raises 30-min door MAE 0.551 -> 0.768; `1min_mean` best on validation (< 2 % margin).
- Splits: train 7812, val 2554, test 2584 origins, purge 30+30 min; about 9 door openings in test.
- Assumptions: right-labelled bins, valid if >= 75 % samples, no imputation; causal features; Tr constant over horizon; door Start/End meaning inferred; `lbl_out_of_room_inferred` is data-inferred.
- SENSOR07/02/06/08 complete (156835 preprocessed rows; raw SENSOR07 156885); 03/05/09 short. One 9-day experiment; SENSOR02 test period 82 % out-of-room.

## 5. Resume in a fresh sandbox
- Repo is PRIVATE: no `git clone`/`push`. Read and push with the GitHub connector (`push_files`, text only).
- To run code: list folders with `get_file_contents` (fields name, download_url) and `curl` the tokenised URLs (raw.githubusercontent.com works, zenodo.org does not).
- Data: same method on `dataset-cache`, `data/external/zenodo_15130001/`. Unzip Raw.zip into `data/raw/extracted/Raw/`; put `experiment_actions.csv` in `data/raw/` and restore CRLF (`sed 's/\r$//; s/$/\r/'`, md5 63507fe8...).
- `pip install --break-system-packages xgboost scipy streamlit pytest`; `PYTHONPATH=src pytest`.
- Team commands: see `README.md`.
