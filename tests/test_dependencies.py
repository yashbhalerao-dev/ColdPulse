"""Every runtime import the app needs must be declared, so `pip install -r requirements.txt` is enough."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_scikit_learn_declared_for_xgboost_sklearn_api():
    # xgboost.XGBRegressor raises "sklearn needs to be installed" without scikit-learn (v1.0.1 bug).
    for name in ("requirements.txt", "pyproject.toml"):
        assert "scikit-learn" in (ROOT / name).read_text(encoding="utf-8"), name
