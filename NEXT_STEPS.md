# Next Steps

See section 9 of `CONTINUATION_LOG.md` (exact next steps in execution order) and section 4 (how to resume in a fresh sandbox).

Team reproduction (PowerShell):
```powershell
git pull
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
python scripts/run_v02.py
python scripts/run_v03.py
python scripts/run_v04.py --targets SENSOR07   # about 3 min per target; then SENSOR08, SENSOR02, and --resolution-experiment
python scripts/run_v05.py --part bootstrap     # then alarms, rolling, sensitivity, phase, and --report
```
