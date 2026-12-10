# Release checklist (v1.0, checked 2026-12-10, re-checked session 6)

| Item | Status | How checked |
|---|---|---|
| Full test suite | pass, 88 tests (session 6: pass again, 135 s) | `PYTHONPATH=src pytest` with the real dataset present (includes real-data replay AppTest and split-size regression) |
| Results not fabricated | yes | App pages and figures parse the committed reports (`src/coldpulse/app/results.py`); nothing recomputed |
| Reproducibility | v0.4 SENSOR07 matched (202 cells, tol 0.0015); v0.5 bootstrap and phase matched; v0.5 alarms, sensitivity, rolling matched (349 cells) | `scripts/check_reproduction.py`; see `CONTINUATION_LOG.md` |
| Claims match evidence | yes | `docs/PAPER_EVIDENCE.md`; app and README state no benefit of the physical prior |
| App runs locally | yes | `streamlit run app/streamlit_app.py`; all 4 pages open; replay without data shows instructions and a download button; headless health check `ok`; replay peak RAM about 410 MB |
| Paper figures committed | yes | `reports/figures/paper_*.svg`, deterministic (no timestamp); `tests/test_scripts.py` fails if they no longer match the tables |
| Streamlit Cloud deployment | **not done** | Needs the team's Streamlit account (`docs/DEPLOYMENT.md`); a real Zenodo download from the app is untested |
| Dataset licence and citation | yes | CC BY 4.0, DOI 10.5281/zenodo.15130001, in README and the Method page |

## Security review
- No credentials, API keys or download tokens in tracked files (searched for `token=`, `ghp_`, `github_pat_`, `sk-ant`, `api_key`, `password`, `secret`; only `.gitignore` rules and a checklist line matched).
- `.gitignore` excludes `.env*`, `*.key`, `secrets.toml`, `.streamlit/secrets.toml`, raw data, model files and logs.
- The app needs no secrets. The dataset is fetched over HTTPS from Zenodo, each file is md5-checked against `configs/dataset.json`, and zip extraction refuses paths outside the target folder (zip-slip).
- On a public deployment anyone can press the download button; it only writes the two md5-verified dataset files under `data/raw/`.
- Dependencies are lower-bounded in `requirements.txt`; pin exact versions if a fixed environment is required for submission.
