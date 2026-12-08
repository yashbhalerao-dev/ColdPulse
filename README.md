# ColdPulse

ColdPulse is a research-oriented cold-storage temperature forecasting system using Physics-Guided Residual Learning and XGBoost, with historical monitoring, disturbance analysis and predictive risk assessment.

**Team NeuroSquad** — Yash Bhalerao, Aarti Jaiswal, Lina Dhande, Vaibhav Khandare
**Guide:** Prof. Gopal Deshmukh | **College:** Vishwakarma Institute of Technology (VIT), Pune

> **Status: v0.3 — physics baseline done on the real data** (v0.1 audit and v0.2 preprocessing accepted).
> XGBoost / PGRL models (v0.4) and the Streamlit application (v0.6) are not built yet. Results so far: `reports/physics/PHYSICS_RESULTS.md`, `docs/PHYSICS_MODEL_REPORT.md`.
> See `DEVELOPMENT_STATUS.md` and `NEXT_STEPS.md`.

## Research direction
Physics-Guided Residual Learning (PGRL) for multi-horizon temperature forecasting under disturbance events
(e.g. door openings) in cold storage: a Newton's-Law-of-Cooling physical model plus an XGBoost model that learns the
residual, compared against persistence, physics-only and XGBoost-only baselines using chronological evaluation.
This is **software-only**: it uses a published historical sensor dataset and historical replay. It is **not** live IoT monitoring.
Residual learning itself is an established idea; see `docs/RESEARCH_GAP.md` for what we may and may not claim.

## Dataset (not stored in git)
Henrichs, E., Stoll, F., Krupitzer, C. (2025). *Temperature and Humidity Time Series of Cold Storage Room Monitoring.*
Zenodo. https://doi.org/10.5281/zenodo.15130001 — licensed **CC BY 4.0**. Please cite it and the paper it is described by
(DOI 10.1109/ACSOS-C66519.2025.00033). Files are downloaded by script and verified by md5 (`configs/dataset.json`).

## Quick start (Windows PowerShell, Python 3.11 or newer)
```powershell
git clone https://github.com/yashbhalerao-dev/ColdPulse.git
cd ColdPulse
py -3.11 -m venv .venv
# If activation is blocked:  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt

pytest                                   # unit tests (synthetic fixtures only)
python scripts/download_dataset.py       # ~11 MB from Zenodo into data/raw, md5-verified
python scripts/run_audit.py              # v0.1: audit -> reports/audit, docs/DATASET_AUDIT_REPORT.md
python scripts/run_v02.py                # v0.2: datasets, leakage checks -> reports/preprocessing, docs/DATA_QUALITY_REPORT.md
python scripts/run_v03.py                # v0.3: physics baseline -> reports/physics (summary committed, large tables regenerated)
```

## Repository layout
```
configs/        dataset.json, audit.json, preprocess.json (targets, resolutions, windows, split; thresholds are EXPERIMENTAL)
data/           raw/ and processed/ are git-ignored (downloaded / generated)
docs/           audit + data-quality reports, AUDIT_REVIEW, RESEARCH_GAP, RESEARCH_NOTES, TECHNICAL_DECISIONS
reports/        audit/, preprocessing/, physics/, figures/
scripts/        download_dataset.py, run_audit.py, run_v02.py, run_v03.py
src/coldpulse/  config.py, data/, audit/, preprocess/, physics/ (newton, fit, run), evaluation/ (metrics), experiments/ (common)
tests/          pytest suite (57 tests)
```

## Integrity rules
No fabricated metrics, no random values standing in for model output, no door-opening event treated as a temperature
excursion, no threshold presented as a universal safe limit, no imputed value treated as an observation. Tests use synthetic
fixtures only to check code paths and leakage properties; they never produce reported results.

## Licence
Original code: MIT (see `LICENSE`). The dataset keeps its own CC BY 4.0 licence and attribution.
