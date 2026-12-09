"""Thin wrapper: python scripts/run_v05.py --part bootstrap|alarms|rolling|sensitivity|phase  (then --report)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from coldpulse.evaluation.run import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
