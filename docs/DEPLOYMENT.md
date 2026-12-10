# Deployment (Streamlit Community Cloud)

Not yet tried on the Cloud.

1. Sign in with your own GitHub account and create an app from `yashbhalerao-dev/ColdPulse`.
2. Branch `main`, main file `app/streamlit_app.py`, Python 3.12 (the tested version). Dependencies come from `requirements.txt`. No secrets or API keys are needed.
3. Keep viewer access restricted until the team and guide have decided about publication or a patent.
4. Open the replay page and press **Download dataset from Zenodo**. The first model training takes about 2 minutes. If the server restarts, press the button again.

Measured locally (session 6, real data, Linux, Python 3.13): replay page with model training peaks at about 410 MB RAM and takes about 120 s; `streamlit run` in headless mode answers `/_stcore/health` with `ok`.

Local fallback for the demo (PowerShell):
```powershell
pip install -r requirements.txt
python scripts/download_dataset.py
streamlit run app/streamlit_app.py
```
Replay points to show: `docs/DEMO.md`.
