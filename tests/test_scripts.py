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
