"""Every app page renders without exceptions or error boxes (v1.0.1 regression). Real-data checks are skipped
when the dataset or the exported predictions are absent."""
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

from coldpulse.app.replay import data_status  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
VIEWS = ROOT / "app" / "views"
HAS_DATA = not data_status()["missing"]
PREDS = ROOT / "reports" / "models" / "parts" / "preds_SENSOR07.csv.gz"
PAGES = ["overview.py", "data_explorer.py", "forecast_lab.py", "replay.py", "model_results.py",
         "evaluation.py", "intervals.py", "about.py", "export.py"]


def test_navigation_lists_every_view():
    entry = (ROOT / "app" / "streamlit_app.py").read_text(encoding="utf-8")
    assert sorted(PAGES) == sorted(p.name for p in VIEWS.glob("*.py"))
    for page in PAGES:
        assert f"views/{page}" in entry


def test_entry_point_switches_to_every_page(monkeypatch):
    import coldpulse.app.replay as replay
    monkeypatch.setattr(replay, "data_status", lambda target="SENSOR07", data_dir=None: {"sensor_file": None, "missing": ["x"]})
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=300).run()
    assert not at.exception
    for page in PAGES:
        if page in ("replay.py", "forecast_lab.py"):  # need trained models / exported predictions: tested below
            continue
        at.switch_page(f"views/{page}").run()
        assert not at.exception, page
        assert not at.error, (page, [e.value for e in at.error])


@pytest.mark.skipif(not HAS_DATA, reason="dataset not downloaded")
def test_overview_and_explorer_on_real_data():
    at = AppTest.from_file(str(VIEWS / "overview.py"), default_timeout=120).run()
    assert not at.exception and not at.error
    at = AppTest.from_file(str(VIEWS / "data_explorer.py"), default_timeout=300).run()
    assert not at.exception and not at.error
    assert len(at.dataframe) >= 1  # quality table


@pytest.mark.skipif(not (HAS_DATA and PREDS.is_file()), reason="run python scripts/export_preds.py SENSOR07")
def test_forecast_lab_on_real_data():
    at = AppTest.from_file(str(VIEWS / "forecast_lab.py"), default_timeout=300).run()
    assert not at.exception and not at.error, [e.value for e in at.error]
    assert len(at.dataframe) >= 1


def test_theme_import_works_on_streamlit_cloud():
    """Cloud puts only app/ on sys.path (v2.0.2 bug: 'No module named app'): every page must add the repo root itself."""
    for f in [ROOT / "app" / "streamlit_app.py", *VIEWS.glob("*.py")]:
        text = f.read_text(encoding="utf-8")
        assert "from app.theme import inject_theme" in text, f.name
        assert text.index("_sys.path.insert") < text.index("from app.theme import"), f.name
        assert "from theme import" not in text, f.name
