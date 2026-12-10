# ColdPulse — Continuation Log (master handover)

Last updated: 2026-12-10, session 6: figures committed, deployment rehearsed locally; only the Cloud deployment (team login) is left.

## 0. Shared-session protocol (two Claude accounts work on this repo)
1. Before any change: `list_commits` on `main`, then read this file and `PROJECT_STATUS.md`. Never overwrite or redo the other session's work; re-read a file right before replacing it.
2. After EVERY meaningful step: push code together with this log (progress, files, tests, errors, decisions, next action). Nothing important stays only in chat or the sandbox.
3. Before stopping or near a usage limit: push all working changes and update both documents.

## NEXT ACTION
1. Team: deploy per `docs/DEPLOYMENT.md` and report the app URL or any Cloud error (only blocker left; needs their Streamlit login, cannot be done from a Claude session).
2. After a successful deployment, set v0.8 to done in `PROJECT_STATUS.md` and the Cloud row in `docs/RELEASE_CHECKLIST.md`. No new features planned; any further session should only fix reported bugs.
3. Do NOT start new research analyses (e.g. extra multi-horizon reports): every claim is already backed and mapped in `docs/PAPER_EVIDENCE.md`.

## 1. Objective and team rules
Software-only research project, Team NeuroSquad (Yash Bhalerao, Aarti Jaiswal, Lina Dhande, Vaibhav Khandare; guide Prof. Gopal Deshmukh; VIT Pune).
5-30 min temperature forecasting under door disturbances: persistence, Newton physics, XGBoost, PGRL. Dataset: Zenodo 10.5281/zenodo.15130001 (Henrichs, Stoll, Krupitzer 2025, CC BY 4.0). Deliverables: reproducible pipeline, evaluation, Streamlit historical replay (NOT live monitoring), paper evidence.
Rules: never fabricate results, citations, sensor mappings or events; imputed values are never observations; door opening is a disturbance, not an excursion; thresholds 2/4/6/8/10 degC are EXPERIMENTAL; no ZIP deliverables; push to `main`; dataset stays in branch `dataset-cache`; simple English/Hinglish, PowerShell commands.

## 2. Progress
Session 6 (this commit): paper figures `reports/figures/paper_{mae_by_horizon,bootstrap_15min,door_phase}.svg` committed (visually checked); `scripts/make_figures.py` saves with `metadata={"Date": None}` so output is byte-identical across runs; `tests/test_scripts.py` now fails if committed SVGs differ from a fresh run (exact check only with the same matplotlib version, CRLF-normalised); `.gitattributes` (`*.svg` LF); `.gitignore` adds `data/external/`; DEPLOYMENT, RELEASE_CHECKLIST, PAPER_EVIDENCE, CHANGELOG updated.
v0.1-v0.9 DONE except the actual Cloud deployment (team).
- App: `app/streamlit_app.py` (`st.navigation`, page paths RELATIVE to `app/`), `app/views/{replay,model_results,evaluation,about}.py`, `src/coldpulse/app/{replay,forecast,results}.py`.
- v0.7: `scripts/export_preds.py` (v0.5 needs it), README rewritten, overclaim fixed.
- v0.8: `.streamlit/config.toml`, `docs/DEMO.md`, `docs/DEPLOYMENT.md`, download button on the replay page (`tests/test_download_button.py`).
- v0.9 (session 5): `scripts/make_figures.py` -> `reports/figures/paper_{mae_by_horizon,bootstrap_15min,door_phase}.svg` (from committed tables only); `scripts/check_reproduction.py`; `docs/PAPER_EVIDENCE.md`; `docs/RELEASE_CHECKLIST.md` (security review); `tests/test_scripts.py`, `tests/test_real_data.py`; corrupt-CSV guard in `app/views/replay.py`; rolling-origin caption corrected in `app/views/evaluation.py`; `NEXT_STEPS.md` and `DEVELOPMENT_STATUS.md` reduced to pointers; README and CHANGELOG updated.

Commits: v0.6 `1b36ca1`, `5dc2f1b`, `a6f3941`, `a29c589`; v0.7/0.8 `1d5bfb3`, `e41ee49`, `c5e1e84`; v0.9 `046b20c`; v1.0 docs = the commit carrying this log (see `list_commits`).

## 3. Latest verification
- Session 6: full suite **88 passed** with real data (135 s; pandas 3.0.5, streamlit 1.68.0, xgboost 3.4.1, matplotlib 3.11.2, Python 3.13). Headless `streamlit run` health `ok`, HTTP 200. Real-data replay AppTest: peak RSS about 410 MB, 120 s.
- Full suite: **88 passed** (session 5, real data present, 110 s; pandas 3.0.6, streamlit 1.68, xgboost 3.4.1).
- v0.4 SENSOR07 re-run (`run_v04.py --targets SENSOR07` into /tmp) vs committed report: 202 numeric cells, 0 differ > 0.0015 (`check_reproduction.py`).
- Downloader checked with local `file://` copies: md5 verified, 9 CSVs extracted. A real Zenodo download from the app is NOT tested (sandbox cannot reach Zenodo).
- v0.5 bootstrap (40 rows) and phase table reproduced exactly (session 4). Session 5: `export_preds.py SENSOR07`, then `run_v05.py --part alarms|sensitivity|rolling --out-dir /tmp/ev` and `--report`: 349 numeric cells vs committed report, 0 differ > 0.0015. So every v0.4 (SENSOR07) and v0.5 table has now been re-run and matched.
- App model: `pgrl_newton`, chosen on validation (mean val MAE 0.1672).

## 4. Research results and decisions
- 15 min all rows SENSOR07: persistence 0.271, xgb_direct 0.268, xgb_delta 0.228, pgrl_newton 0.224, pgrl_door 0.241. Door rows 30 min: 1.204 -> 0.551-0.620. Physics door rows 15 min: persistence 0.851, Newton 0.851, door-forced 0.704.
- Claims: `xgb_delta` and `pgrl_newton` beat persistence at 15 min (SENSOR07, 08); `pgrl_door` not established on SENSOR07 at 15 min; nothing established at 30 min over all rows. No consistent benefit of the physical prior. Door-forced base worse than Newton base (+0.017 [0.004, 0.031]).
- Paper evidence map with allowed / forbidden claims: `docs/PAPER_EVIDENCE.md`. SENSOR08 30 min: `pgrl_newton` WORSE than `xgb_delta` (+0.022 [0.012, 0.033]).
- Paper caution: the claim that door-STATE features cause the gain rests on the `*_noevents` ablation, which has no bootstrap interval.
- Rolling origin: residual models win in most folds; exceptions = first fold (all rows: SENSOR07 15/30 min, SENSOR08 30 min) and SENSOR08 door rows 15 min in the last fold; 5 min door-time delay raises 30-min door MAE 0.551 -> 0.768; `1min_mean` best on validation (< 2 % margin).
- Splits: train 7812, val 2554, test 2584 origins, purge 30+30 min; about 9 door openings in test.
- Assumptions: right-labelled bins, valid if >= 75 % samples, no imputation; causal features; Tr constant over horizon; door Start/End meaning inferred; `lbl_out_of_room_inferred` is data-inferred.
- SENSOR07/02/06/08 complete (156835 preprocessed rows; raw SENSOR07 156885); 03/05/09 short. One 9-day experiment; SENSOR02 test period 82 % out-of-room.

## 5. Resume in a fresh sandbox
- Preferred (session 6): attach the repo to the session with push access (`add_repo`), then `git clone --depth 1` works and `git push` to `main` works. Fallback if not offered: GitHub connector (`push_files`, text only; `get_file_contents` + `curl` of download URLs).
- Data with git: `git fetch --depth 1 origin dataset-cache`, then `git show FETCH_HEAD:data/external/zenodo_15130001/<file>` for Raw.zip, Preprocessed.zip, experiment_actions.csv, overview.csv. Unzip so CSVs end up in `data/raw/extracted/Raw/*.CSV` and `data/raw/extracted/Preprocessed/*_preprocessed.csv` (the zips are flat: create the folders and move files). Put `experiment_actions.csv` in `data/raw/` with CRLF restored (`sed 's/\r$//; s/$/\r/'`, md5 63507fe8...).
- `pip install --break-system-packages xgboost scipy streamlit pytest`; `PYTHONPATH=src pytest`. Bash limit 300 s.
- Team commands: see `README.md`.
