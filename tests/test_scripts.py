"""Figure script and reproduction checker: both read committed markdown tables only."""
import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_figures_are_written_from_committed_tables(tmp_path):
    assert _load("make_figures").main(tmp_path) == 0
    names = sorted(p.name for p in tmp_path.glob("*.svg"))
    assert names == ["paper_bootstrap_15min.svg", "paper_door_phase.svg", "paper_mae_by_horizon.svg"]
    assert all(p.read_text(encoding="utf-8").lstrip().startswith("<?xml") for p in tmp_path.glob("*.svg"))
    # The committed figures must be exactly what the committed tables produce (no stale or edited SVGs).
    # Exact comparison only when the same matplotlib version drew them (other versions lay out SVGs differently).
    for p in tmp_path.glob("*.svg"):
        committed = ROOT / "reports" / "figures" / p.name
        assert committed.exists(), f"{p.name} not committed; run python scripts/make_figures.py"
        old = committed.read_text(encoding="utf-8").replace("\r\n", "\n")
        new = p.read_text(encoding="utf-8").replace("\r\n", "\n")
        version = re.search(r"Matplotlib v([\d.]+)", new).group(1)
        if f"Matplotlib v{version}," in old:
            assert old == new, f"{p.name} differs from the committed tables; run python scripts/make_figures.py"


REF = """## Test split, S1
| slice | horizon_min | n | a |
|---|---|---|---|
| all | 5 | 10 | 0.100 |
| all | 15 | 10 | 0.300 |
"""


def test_reproduction_check_flags_only_real_differences():
    compare = _load("check_reproduction").compare
    assert compare(REF, REF, 0.0015) == (4, [])
    checked, problems = compare(REF.replace("0.300", "0.305"), REF, 0.0015)
    assert checked == 4 and len(problems) == 1 and "0.305" in problems[0]
    assert compare(REF.replace("0.300", "0.301"), REF, 0.0015)[1] == []  # rounding noise is tolerated


def test_manuscript_figures_exist_and_interval_table_matches_report():
    ms = (ROOT / "paper" / "MANUSCRIPT.md").read_text(encoding="utf-8")
    for rel in re.findall(r"\]\((\.\./reports/figures/[^)]+|figures/[^)]+)\)", ms):
        assert (ROOT / "paper" / rel).resolve().exists(), rel
    rep = (ROOT / "reports" / "uncertainty" / "INTERVAL_RESULTS.md").read_text(encoding="utf-8").split("## xgb_delta")[0]
    for h, hw, cov_all, cov_dist in [(5, "0.175", "0.720", "0.542"), (15, "0.418", "0.870", "0.633"), (30, "0.638", "0.834", "0.713")]:
        assert f"| {h} | {hw} | {cov_all} | {cov_dist} |" in ms  # Table 6 text
        assert f"| {h} | all |" in rep and cov_all in rep and cov_dist in rep  # same numbers in the committed report


def test_data_figures_are_reproducible_when_data_is_present(tmp_path):
    import pytest

    from coldpulse.app.replay import data_status

    if data_status()["missing"] or not (ROOT / "reports" / "models" / "parts" / "preds_SENSOR07.csv.gz").is_file():
        pytest.skip("needs the dataset and export_preds.py SENSOR07")
    assert _load("make_data_figures").main(tmp_path) == 0
    for p in tmp_path.glob("*.svg"):
        committed = ROOT / "reports" / "figures" / p.name
        assert committed.exists(), p.name
        old, new = (x.read_text(encoding="utf-8").replace("\r\n", "\n") for x in (committed, p))
        if re.search(r"Matplotlib v([\d.]+)", new).group(0) in old:
            assert old == new, p.name
