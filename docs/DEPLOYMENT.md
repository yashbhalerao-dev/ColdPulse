# Deployment (Streamlit Community Cloud)

**Status (2026-12-12, session 9): NOT deployed, on purpose; v1.1.0 code complete.** `requirements.txt` now includes scikit-learn (without it the replay page fails with "sklearn needs to be installed"). Earlier note:  The user asked to finish and validate development locally first; deployment comes later. See `CONTINUATION_LOG.md` (NEXT ACTION) for what must be accepted before deploying: text fixes, full test run, missing paper figures, release archive.

Not yet tried on the Cloud.

1. Sign in with your own GitHub account and create an app from `yashbhalerao-dev/ColdPulse`.
2. Branch `main`, main file `app/streamlit_app.py`, Python 3.12 (the tested version). Dependencies come from `requirements.txt`. No secrets or API keys are needed.
3. Keep viewer access restricted until the team and guide have decided about publication or a patent.
4. Open the replay page and press **Download dataset from Zenodo**. The first model training takes about 2 minutes. If the server restarts, press the button again.

Measured locally (session 6, real data, Linux, Python 3.13): replay page with model training peaks at about 410 MB RAM and takes about 120 s; `streamlit run` in headless mode answers `/_stcore/health` with `ok`.

Session 7 note: the package `__version__` is still `0.1.0` (to be set to `1.0.0` before the release tag); the manuscript lives in `paper/` and is not part of the app. The app reads only committed result files (`src/coldpulse/app/results.py`), so the new `reports/models/RMSE_RESULTS.md` does not change any app page.

Local fallback for the demo (PowerShell):
```powershell
pip install -r requirements.txt
python scripts/download_dataset.py
streamlit run app/streamlit_app.py
```
Replay points to show: `docs/DEMO.md`.
