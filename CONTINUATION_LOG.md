# ColdPulse — Continuation Log (master handover)

Last updated: 2026-12-12, session 10: v2.0.0 (prediction intervals experiment + SQLite alert history; interval coverage is BELOW nominal, reported as negative finding; no new datasets/IoT possible without data/hardware). Session 9: **v1.0.1 done, v1.1.0 code complete**; 98 tests pass on real data; all pages checked on real data. Streamlit Cloud deployment is deliberately still NOT done (user instruction). Do not start v2.0.

## 0. Shared-session protocol (two Claude accounts work on this repo)
1. Before any change: `list_commits` on `main`, then read this file and `PROJECT_STATUS.md`. Never overwrite or redo the other session's work; re-read a file right before replacing it.
2. After EVERY meaningful step: push code together with this log (progress, files, tests, errors, decisions, next action). Nothing important stays only in chat or the sandbox.
3. Before stopping or near a usage limit: push all working changes and update both documents.

## NEXT ACTION (session 9; the older lists below are mostly done)
1. Release archive + tag. Manuscript/figures done in session 11 except team items (see Session 11).
2. Team: Streamlit Cloud deployment per `docs/DEPLOYMENT.md` only after acceptance; real Zenodo download from the Cloud is untested.
3. Bug fixes only. Do not start v2.0 (`docs/ROADMAP.md`).
4. Open question for the user: Replay play/pause was only tested through step logic, not by clicking in a browser.

## Session 12b: Cloud usability
Cloud app is live (coldpulse.streamlit.app). Pages needing data now show a download button (shared helper); SENSOR07 predictions committed for the Forecast Lab. If `export_preds.py` is re-run after model changes, re-commit the file with `git add -f`. Open: user must press the download button on Cloud once and report any error (Zenodo download from Cloud untested).

## Session 12 (2026-12-12) — Streamlit Cloud deployment fix
User deployed to Streamlit Cloud (coldpulse.streamlit.app, main file `app/streamlit_app.py`, Cloud Python 3.14). Error `No module named 'app'` came from the sand-theme commit `54be105` (other session): fixed as in CHANGELOG 2.0.2. Cloud has no dataset: Replay shows the download button, other pages use committed reports. Python 3.14 on Cloud: if installing xgboost fails, redeploy with Python 3.12 (Advanced settings). Real in-app Zenodo download on Cloud still untested: user must press the button once and report errors.

## Session 11 (2026-12-12) — manuscript and figures (no deployment, by instruction)
- Figures 2-4 via `scripts/make_data_figures.py` (visually checked). Fig. 2 = sensor coverage instead of the layout map (not drawn: positions unverified; authors' sketch not reused).
- Manuscript draft v1.1: author block from README (order to confirm), Figs 2-4, Table 6 intervals, limitation text, figure status. [9] wording restored: the PMLR abstract says exchangeability "cease[s] to hold" for time series (session 8 had softened it to "need care", which was weaker than the source).
- References: [3], [9] verified; [2] (DOI redirects to IEEE Xplore 11217487) and [4] (ScienceDirect S0167923620302062) existence only: re-verify in a browser.
- Tests: `test_scripts.py` checks manuscript figure links, Table 6 vs `INTERVAL_RESULTS.md`, and committed data figures.
- NEXT: team manuscript items (README Status), release archive (session 7 item 5), deployment only when the user says so.

## Session 10 (2026-12-12) — done
User asked for v2.0. Built only what is testable on existing data: conformal intervals (`scripts/run_intervals.py` after `export_preds.py SENSOR07`), intervals page, SQLite alert history, version 2.0.0, ROADMAP status. Not possible here: extra datasets, product thermal models, live IoT (documented). Open: adaptive conformal, figures 2-4, manuscript finishing (add intervals as a limitation/negative result only), release archive, team deployment.

## Session 9 (2026-12-11/12) — done
- User error "sklearn needs to be installed": `scikit-learn` was undeclared (`54ce175`). Tell users `python -m pip install -r requirements.txt`; `pip install sklearn` is the wrong package.
- `d493ffb`: manuscript SENSOR04/[9] fixes, method-page purge wording, `tests/test_app_pages.py`.
- `eccfcb2`: Overview, Model evaluation (MAE/RMSE by horizon, quiet vs disturbance), Events tab, Forecast Lab all horizons, wider Export, nav names, tests.
- This commit: version 1.1.0, README (architecture, pages, limits, roadmap), ROADMAP, CHANGELOG, DEPLOYMENT, PROJECT_STATUS.
- Verification: full suite 98 passed (real data, `export_preds.py SENSOR07` run first; about 3 min). Forecast Lab RMSE/MAE equal `reports/models/RMSE_RESULTS.md` (e.g. 30 min RMSE persistence 0.609, PGRL 0.585).
- Decisions: PGRL stays "Physics-Guided" (manuscript, literature, repo) although the v1.1 brief wrote "Physics-Grounded". SHAP, prediction intervals and SQLite alert history NOT added (no justification/validation yet; no new experiments). Event "open interval" durations (median 15 min, 1-30) are logged Start/End, meaning inferred.

## NEXT ACTION (session 8)
1. Full clone with data (section 5): `PYTHONPATH=src pytest`, run the app, open every page (existing app tests have not run against the new navigation). Check Forecast Lab after `python scripts/export_preds.py SENSOR07` and compare its numbers with `reports/`.
2. `paper/MANUSCRIPT.md`: Table 1 SENSOR04 -> "fixed; not used as target or reference"; section 2 "exchangeability assumptions fail" -> "need care".
3. Replay & Alerts: audit `app/views/replay.py`; add what is missing (play/pause/step, forecast-based risk states, alert history).
4. Door markers in the Explorer page (Forecast Lab already has them).
5. PGRL expansion: repo uses "Physics-Guided"; the user's v1.1 spec wrote "Physics-Grounded". Check the manuscript and use one.
6. Update README features, `docs/ROADMAP.md` (still lists Forecast Lab as pending), `docs/DEPLOYMENT.md`, `PROJECT_STATUS.md`. Set 1.0.1 / 1.1 only after tests pass.

## NEXT ACTION from session 7 (still open: items 2-6; item 1 partly done)
1. **Fix three known text errors** (small edits, push with this log):
   - `paper/MANUSCRIPT.md` Table 1: SENSOR04 is called a "reference candidate"; the config never uses it. Change to "fixed; not used as target or reference".
   - `paper/MANUSCRIPT.md` section 2: "ordinary exchangeability assumptions fail" -> "need care" (what the master guide says about reference [9]).
   - `docs/PAPER_EVIDENCE.md` method facts say "30-min purges". Real rule (`src/coldpulse/preprocess/splits.py`): an origin stays in a split only if its 30-min look-back AND 30-min horizon lie inside it, so there is a 60-min gap at each boundary (120 purged origins; this log's "30+30 min" means the same). **DONE in session 8.**
   - `src/coldpulse/__init__.py` has `__version__ = "0.1.0"`; set it to `1.0.0` (no test asserts the version; check `pyproject.toml` version too). **DONE in session 8.**
2. **Run the full test suite** in a sandbox with the repo and data (`PYTHONPATH=src pytest`) and record the result here. Session 7 downloaded tests and sources but did NOT run pytest; the last verified result is session 6 (88 passed).
3. **Missing paper figures** (master guide section 14): sensor layout map (needs reuse permission for the dataset authors' sketch, or a redraw with attribution), example target timeline with door annotations and gaps, predicted-versus-actual on the test interval, replay/warning illustration (only if validated). Add as committed SVG generated by a script from saved outputs (`scripts/export_preds.py` writes predictions); add a test that checks them like `tests/test_scripts.py`.
4. **Manuscript finishing**: complete author/affiliation block (team decides); re-verify references [2], [3], [4], [9] on publisher pages; systematic literature search (master guide section 22); convert to the target venue's template; citation/similarity checks.
5. **Release archive** (master guide section 17): `ColdPulse_Release_v1.0/` layout (source, model artifacts + metadata, configs, results, figures/tables, paper, documentation, environment, `checksums.txt`, `release_notes.md`), tag `v1.0`. Decide whether to commit `model_results.csv` (about 190 kB) and trained model files (not committed so far; models are ignored by `.gitignore`). Consider pinning exact dependency versions for submission (`requirements.txt` is lower-bounded only).
6. **Team: Streamlit Cloud deployment** per `docs/DEPLOYMENT.md` (needs the team's login). Do NOT deploy before items 1-5 are accepted. Then set v0.8 to done in `PROJECT_STATUS.md` and the Cloud row in `docs/RELEASE_CHECKLIST.md`.
7. Do NOT start new research analyses; every claim is mapped in `docs/PAPER_EVIDENCE.md`. Any new number in the paper must come from a committed table or a script output.

## 1. Objective and team rules
Software-only research project, Team NeuroSquad (Yash Bhalerao, Aarti Jaiswal, Lina Dhande, Vaibhav Khandare; guide Prof. Gopal Deshmukh; VIT Pune).
5-30 min temperature forecasting under door disturbances: persistence, Newton physics, XGBoost, PGRL. Dataset: Zenodo 10.5281/zenodo.15130001 (Henrichs, Stoll, Krupitzer 2025, CC BY 4.0). Deliverables: reproducible pipeline, evaluation, Streamlit historical replay (NOT live monitoring), paper evidence.
Rules: never fabricate results, citations, sensor mappings or events; imputed values are never observations; door opening is a disturbance, not an excursion; thresholds 2/4/6/8/10 degC are EXPERIMENTAL; no ZIP deliverables; push to `main`; dataset stays in branch `dataset-cache`; simple English/Hinglish, PowerShell commands.

## 2. Progress
### Session 8 (2026-12-11)
- `c7ce7a4`: version 0.1.0 -> 1.0.0 (`__init__.py`, `pyproject.toml`); README roadmap; new `docs/ROADMAP.md` (includes v2.0).
- `95a4827`: `app/views/data_explorer.py`, `src/coldpulse/app/quality.py` (CSV/ZIP import, quality table, plots, CSV download).
- `128b663`: `app/views/{overview,export}.py`, `src/coldpulse/app/export.py` (report ZIP with checksums); purge wording in `docs/PAPER_EVIDENCE.md`.
- `75a2a83`: ROADMAP status.
- `270482a`: `app/views/forecast_lab.py`, `src/coldpulse/app/lab.py` (needs `export_preds.py` output; door markers; forecast, evaluation and chart downloads).
- Tests: `tests/test_{quality,export,lab}.py`, 3 passed in an isolated sandbox (not the full repo). Page smoke tests without errors: explorer (tiny synthetic file, real loader), overview and export (without the full repo), Forecast Lab (STUBBED context and events). NOT verified: existing suite, real data, model loading, replay, downloads by click, full navigation.

### Session 7 (2026-12-11) — what was done
- Audit: repo = v0.1-v0.9 complete, labelled v1.0 code complete. Gaps against the master guide: no manuscript, no RMSE in the committed model report, no verified reference list, missing figures, no release archive.
- Re-ran `scripts/run_v04.py` for SENSOR07, SENSOR08, SENSOR02 (`--out-dir` and `--model-dir` in a scratch folder, then `--report-only`), about 3 min per target, XGBoost 3.4.1, Python 3.12.3. Compared the regenerated `MODEL_RESULTS.md` with the committed one cell by cell: **577 numeric cells, max absolute difference 0.0000**. The input-resolution section was not re-run (`--resolution-experiment`).
- Commit `29732a0`: `scripts/make_paper_tables.py` and `reports/models/RMSE_RESULTS.md` (MAE and RMSE by horizon, test split, all rows and disturbance rows, 3 sensors; MAE equals `MODEL_RESULTS.md`).
- Commit `5c7da1b`: `paper/MANUSCRIPT.md` (abstract, introduction, related work, gap/RQs, dataset, method, setup, results with Tables 1-7, discussion, limitations, conclusion, reproducibility, figure status), `paper/REFERENCES.md` (status per reference), `paper/figures/fig1_architecture.svg`.
- References verified on 2026-12-11 by web search: Chen & Guestrin 2016 (XGBoost, KDD, pp. 785-794), Kunsch 1989 (Ann. Statist. 17(3), 1217-1241), Jia et al. 2021 (ACM/IMS Trans. Data Sci. 2(3), 20, doi 10.1145/3447814), Liu, Guo, Hu 2025 (Symmetry 17(4), 539, doi 10.3390/sym17040539). References [2], [3], [4], [9] come from the master guide and were not re-verified.
- Facts found this session: `physics_newton` on SENSOR07 has `tau` at its bound (4999.99 min), i.e. it equals persistence; `physics_door` SENSOR07: tau 46.9 min, offset -3.43 degC, forcing 0.0437 degC/min (`run_metadata_v04.json`). Lookback 30 min (lags and rolling windows) + horizon 30 min give the 60-min gap at each split boundary.
- Not done: log/deployment update was written last (this commit); pytest not run; no new figures; version string not bumped; no release archive.
- Sandbox method that worked (repo is PRIVATE, anonymous `git clone` fails): GitHub connector `get_file_contents` with `fields ["path","download_url"]` per directory, then `curl` every URL IMMEDIATELY in the next bash call (the `?token=` URLs expire within a few minutes; old ones returned 404). Data: `data/external/zenodo_15130001/*` on branch `dataset-cache` (Raw.zip, Preprocessed.zip, experiment_actions.csv). The stored `experiment_actions.csv` is LF; restore CRLF with `sed 's/$/\r/'` (md5 63507fe8 verified).

### Session 6
Paper figures `reports/figures/paper_{mae_by_horizon,bootstrap_15min,door_phase}.svg` committed (visually checked); `scripts/make_figures.py` saves with `metadata={"Date": None}` so output is byte-identical across runs; `tests/test_scripts.py` now fails if committed SVGs differ from a fresh run (exact check only with the same matplotlib version, CRLF-normalised); `.gitattributes` (`*.svg` LF); `.gitignore` adds `data/external/`; DEPLOYMENT, RELEASE_CHECKLIST, PAPER_EVIDENCE, CHANGELOG updated.
v0.1-v0.9 DONE except the actual Cloud deployment (team).
- App: `app/streamlit_app.py` (`st.navigation`, page paths RELATIVE to `app/`), `app/views/{replay,model_results,evaluation,about}.py`, `src/coldpulse/app/{replay,forecast,results}.py`.
- v0.7: `scripts/export_preds.py` (v0.5 needs it), README rewritten, overclaim fixed.
- v0.8: `.streamlit/config.toml`, `docs/DEMO.md`, `docs/DEPLOYMENT.md`, download button on the replay page (`tests/test_download_button.py`).
- v0.9 (session 5): `scripts/make_figures.py` -> `reports/figures/paper_{mae_by_horizon,bootstrap_15min,door_phase}.svg` (from committed tables only); `scripts/check_reproduction.py`; `docs/PAPER_EVIDENCE.md`; `docs/RELEASE_CHECKLIST.md` (security review); `tests/test_scripts.py`, `tests/test_real_data.py`; corrupt-CSV guard in `app/views/replay.py`; rolling-origin caption corrected in `app/views/evaluation.py`; `NEXT_STEPS.md` and `DEVELOPMENT_STATUS.md` reduced to pointers; README and CHANGELOG updated.

Commits: v0.6 `1b36ca1`, `5dc2f1b`, `a6f3941`, `a29c589`; v0.7/0.8 `1d5bfb3`, `e41ee49`, `c5e1e84`; v0.9 `046b20c`; v1.0 docs `b8d1bbb`, `6a28454`, `c38f599`; session 7 `29732a0` (RMSE table), `5c7da1b` (manuscript), plus the commit carrying this log.

## 3. Latest verification
- Session 8: only the 3 new tests and stub/synthetic page smoke tests (see section 2).
- Session 7: v0.4 re-run for SENSOR07, SENSOR08, SENSOR02 vs committed `MODEL_RESULTS.md`: 577 numeric cells, 0 differ (max abs diff 0.0000). Tests NOT run in session 7.
- Session 6: full suite **88 passed** with real data (135 s; pandas 3.0.5, streamlit 1.68.0, xgboost 3.4.1, matplotlib 3.11.2, Python 3.13). Headless `streamlit run` health `ok`, HTTP 200. Real-data replay AppTest: peak RSS about 410 MB, 120 s.
- Full suite: **88 passed** (session 5, real data present, 110 s; pandas 3.0.6, streamlit 1.68, xgboost 3.4.1).
- v0.4 SENSOR07 re-run (`run_v04.py --targets SENSOR07` into /tmp) vs committed report: 202 numeric cells, 0 differ > 0.0015 (`check_reproduction.py`).
- Downloader checked with local `file://` copies: md5 verified, 9 CSVs extracted. A real Zenodo download from the app is NOT tested (sandbox cannot reach Zenodo).
- v0.5 bootstrap (40 rows) and phase table reproduced exactly (session 4). Session 5: `export_preds.py SENSOR07`, then `run_v05.py --part alarms|sensitivity|rolling --out-dir /tmp/ev` and `--report`: 349 numeric cells vs committed report, 0 differ > 0.0015. So every v0.4 (SENSOR07) and v0.5 table has now been re-run and matched.
- App model: `pgrl_newton`, chosen on validation (mean val MAE 0.1672).

## 4. Research results and decisions
- 15 min all rows SENSOR07: persistence 0.271, xgb_direct 0.268, xgb_delta 0.228, pgrl_newton 0.224, pgrl_door 0.241. Door rows 30 min: 1.204 -> 0.551-0.620. Physics door rows 15 min: persistence 0.851, Newton 0.851, door-forced 0.704.
- RMSE (session 7, `reports/models/RMSE_RESULTS.md`): SENSOR07 15 min all rows persistence 0.412, pgrl_newton 0.346; 30 min disturbance 1.406 -> 0.735 (pgrl_newton) / 0.749 (xgb_delta).
- Claims: `xgb_delta` and `pgrl_newton` beat persistence at 15 min (SENSOR07, 08); `pgrl_door` not established on SENSOR07 at 15 min; nothing established at 30 min over all rows. No consistent benefit of the physical prior. Door-forced base worse than Newton base (+0.017 [0.004, 0.031]).
- Paper evidence map with allowed / forbidden claims: `docs/PAPER_EVIDENCE.md`. SENSOR08 30 min: `pgrl_newton` WORSE than `xgb_delta` (+0.022 [0.012, 0.033]).
- Paper caution: the claim that door-STATE features cause the gain rests on the `*_noevents` ablation, which has no bootstrap interval.
- Rolling origin: residual models win in most folds; exceptions = first fold (all rows: SENSOR07 15/30 min, SENSOR08 30 min) and SENSOR08 door rows 15 min in the last fold; 5 min door-time delay raises 30-min door MAE 0.551 -> 0.768; `1min_mean` best on validation (< 2 % margin).
- Splits: train 7812, val 2554, test 2584 origins, purge guard = 30-min look-back + 30-min horizon (60-min gap per boundary, 120 purged origins); about 9 door openings in test.
- Assumptions: right-labelled bins, valid if >= 75 % samples, no imputation; causal features; Tr constant over horizon; door Start/End meaning inferred; `lbl_out_of_room_inferred` is data-inferred.
- SENSOR07/02/06/08 complete (156835 preprocessed rows; raw SENSOR07 156885); 03/05/09 short. One 9-day experiment; SENSOR02 test period 82 % out-of-room.

## 5. Resume in a fresh sandbox
- Preferred (session 6): attach the repo to the session with push access (`add_repo`), then `git clone --depth 1` works and `git push` to `main` works. Fallback if not offered (session 7): GitHub connector (`push_files`, text only; `get_file_contents` + `curl` of download URLs, see session 7 notes above: curl right after listing).
- Data with git: `git fetch --depth 1 origin dataset-cache`, then `git show FETCH_HEAD:data/external/zenodo_15130001/<file>` for Raw.zip, Preprocessed.zip, experiment_actions.csv, overview.csv. Unzip so CSVs end up in `data/raw/extracted/Raw/*.CSV` and `data/raw/extracted/Preprocessed/*_preprocessed.csv` (the zips are flat: create the folders and move files). Put `experiment_actions.csv` in `data/raw/` with CRLF restored (`sed 's/\r$//; s/$/\r/'`, md5 63507fe8...).
- `pip install --break-system-packages xgboost scipy streamlit pytest`; `PYTHONPATH=src pytest`. Bash limit 300 s; one `run_v04.py --targets SENSORxx` takes about 3 min.
- Team commands: see `README.md`.
