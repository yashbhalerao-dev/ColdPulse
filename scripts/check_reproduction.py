"""Compare a freshly regenerated report with the committed one, table by table and cell by cell.

Usage (after regenerating into a separate folder so the committed report is not overwritten):
    python scripts/run_v04.py --targets SENSOR07 --out-dir regen/models --model-dir regen/m
    python scripts/check_reproduction.py regen/models/MODEL_RESULTS.md reports/models/MODEL_RESULTS.md
Only tables whose heading appears in both files are compared; numbers must agree within --tol (rounding of 3 decimals).
Exit code 0 = all compared cells agree.
"""
import argparse
import sys
from pathlib import Path

import pandas as pd
from pandas.api.types import is_numeric_dtype

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from coldpulse.app.results import parse_tables  # noqa: E402

ID_COLS = {"horizon_min", "h", "threshold_c", "fold"}


def compare(new_md: str, ref_md: str, tol: float) -> tuple[int, list[str]]:
    new = {(t.heading, i): t.df for i, t in enumerate(parse_tables(new_md))}
    ref_by_heading: dict[str, list[pd.DataFrame]] = {}
    for t in parse_tables(ref_md):
        ref_by_heading.setdefault(t.heading, []).append(t.df)
    new_by_heading: dict[str, list[pd.DataFrame]] = {}
    for (h, _), df in new.items():
        new_by_heading.setdefault(h, []).append(df)
    checked, problems = 0, []
    for heading in new_by_heading.keys() & ref_by_heading.keys():
        for a, b in zip(new_by_heading[heading], ref_by_heading[heading]):
            keys = [c for c in a.columns if c in b.columns and (not is_numeric_dtype(a[c]) or c in ID_COLS)]
            if not keys:
                continue
            m = a.merge(b, on=keys, how="inner", suffixes=("_new", "_ref"))
            for c in a.columns:
                if c in keys or c not in b.columns or not is_numeric_dtype(a[c]) or not is_numeric_dtype(b[c]):
                    continue
                x, y = m[f"{c}_new"], m[f"{c}_ref"]
                both = x.notna() & y.notna()
                checked += int(both.sum())
                bad = both & ((x - y).abs() > tol)
                problems += [f"{heading} | {dict(m.loc[i, keys])} | {c}: new {x[i]} vs committed {y[i]}" for i in m.index[bad]]
    return checked, problems


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("new")
    ap.add_argument("reference")
    ap.add_argument("--tol", type=float, default=0.0015)
    a = ap.parse_args(argv)
    checked, problems = compare(Path(a.new).read_text(encoding="utf-8"), Path(a.reference).read_text(encoding="utf-8"), a.tol)
    print(f"compared {checked} numeric cells; {len(problems)} differ by more than {a.tol}")
    for p in problems[:50]:
        print("  " + p)
    return 0 if checked and not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
