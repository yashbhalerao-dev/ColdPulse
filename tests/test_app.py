"""Streamlit AppTest smoke tests. The result pages need only the committed reports; the replay page needs the dataset
(skipped if it is absent) and trains the v0.4 models on first run (about 2 minutes)."""
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

from coldpulse.app.replay import data_status  # noqa: E402

VIEWS = Path(__file__).resolve().parents[1] / "app" / "views"


@pytest.mark.parametrize("page", ["model_results.py", "evaluation.py", "about.py"])
def test_result_pages_render_without_errors(page):
    at = AppTest.from_file(str(VIEWS / page), default_timeout=60).run()
    assert not at.exception and not at.error
    assert at.title[0].value


def test_result_page_controls_work():
    at = AppTest.from_file(str(VIEWS / "evaluation.py"), default_timeout=60).run()
    at.selectbox[0].select("SENSOR08").run()
    at.selectbox[1].select("disturbance").run()
    assert not at.exception and not at.error
    at = AppTest.from_file(str(VIEWS / "model_results.py"), default_timeout=60).run()
    at.selectbox[0].select("SENSOR02").run()
    assert not at.exception and at.info  # SENSOR02 out-of-room note is shown


def test_replay_without_data_explains_how_to_get_it(monkeypatch):
    import coldpulse.app.replay as replay
    monkeypatch.setattr(replay, "data_status", lambda target="SENSOR07", data_dir=None: {"sensor_file": None, "missing": ["x"]})
    at = AppTest.from_file(str(VIEWS / "replay.py"), default_timeout=60).run()
    assert not at.exception and at.error and "download_dataset.py" in at.error[0].value


@pytest.mark.skipif(bool(data_status()["missing"]), reason="dataset not downloaded (python scripts/download_dataset.py)")
def test_replay_page_forecasts_on_real_data():
    at = AppTest.from_file(str(VIEWS / "replay.py"), default_timeout=600).run()
    assert not at.exception and not at.error
    total = at.slider[0].max
    at.slider[0].set_value(total - 120).run()  # late in the recording = test split
    assert not at.exception and not at.error
    assert "test" in " ".join(c.value for c in at.caption)
    assert at.metric[1].value.endswith("°C")  # a forecast value is shown


def test_entry_point_navigates_to_every_page(monkeypatch):
    import coldpulse.app.replay as replay
    monkeypatch.setattr(replay, "data_status", lambda target="SENSOR07", data_dir=None: {"sensor_file": None, "missing": ["x"]})
    at = AppTest.from_file(str(VIEWS.parent / "streamlit_app.py"), default_timeout=60).run()
    assert not at.exception
    for page in ("views/model_results.py", "views/evaluation.py", "views/about.py"):
        at.switch_page(page).run()
        assert not at.exception and not at.error
