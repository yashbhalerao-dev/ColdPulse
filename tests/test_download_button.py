from streamlit.testing.v1 import AppTest

import coldpulse.app.replay as replay
import coldpulse.data.download as download


def test_missing_data_offers_verified_download(monkeypatch):
    calls = []
    monkeypatch.setattr(replay, "data_status", lambda target: {"missing": ["Raw.zip"], "sensor_file": None})
    monkeypatch.setattr(download, "download_dataset", lambda dest, names: calls.append(names))
    at = AppTest.from_file("../app/views/replay.py", default_timeout=60).run()
    assert not calls  # nothing is fetched without a click
    at.button[0].click().run()
    assert calls == [["Raw.zip", "experiment_actions.csv"]]
