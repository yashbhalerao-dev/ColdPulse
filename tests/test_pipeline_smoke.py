"""End-to-end smoke test on SYNTHETIC files laid out like the real download.
Verifies the pipeline runs and writes outputs; the numbers are meaningless."""
import numpy as np
import pandas as pd

from conftest import write_logger
from coldpulse.audit.run import run
from coldpulse.config import load_audit_config, load_dataset_config


def _fake_logger(path, n=2000, seed=0, hole=False):
    rng = np.random.default_rng(seed)
    t = pd.date_range("2025-02-01 00:00:00", periods=n, freq="5s")
    temp = 5 + np.sin(np.arange(n) / 200) * 3 + rng.normal(0, 0.1, n)
    rows = [(x.strftime("%d.%m.%Y"), x.strftime("%H:%M:%S"), f"{v:.1f}", "70.0") for x, v in zip(t, temp)]
    if hole:
        rows = rows[:800] + rows[1000:]
    write_logger(path, rows, headers_at=(0, 500))


def test_full_pipeline_on_synthetic_layout(tmp_path):
    data = tmp_path / "data"
    for stem in ("Raw", "Preprocessed"):
        d = data / "extracted" / stem
        d.mkdir(parents=True)
        _fake_logger(d / "logger1.csv", seed=1)
        _fake_logger(d / "logger2.csv", seed=2, hole=True)
    (data / "experiment_actions.csv").write_text(
        "Date;Action;Start Time;End Time\n2025-02-01;Door opened;00:10:00;00:15:00\n"
        "2025-02-01;Door closed;00:15:00;00:20:00\n2025-02-01;Products in;00:12:00;00:12:00\n", encoding="utf-8")
    cfg = load_audit_config()
    out, figs, report = tmp_path / "audit", tmp_path / "figs", tmp_path / "REPORT.md"
    run(data, out, figs, report, cfg, load_dataset_config(), ["raw", "preprocessed"])
    assert report.is_file() and "Dataset Audit Report" in report.read_text(encoding="utf-8")
    for src in ("raw", "preprocessed"):
        assert (out / src / "sensor_summary.csv").is_file()
        assert (figs / f"audit_{src}_timelines.png").is_file()
    gaps = pd.read_csv(out / "raw" / "gaps.csv")
    assert set(gaps["sensor"]) == {"logger2"}
    assert (out / "actions_summary.json").is_file()
    assert "Door opened" in report.read_text(encoding="utf-8")
