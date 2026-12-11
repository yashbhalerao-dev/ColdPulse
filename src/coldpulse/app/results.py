"""Read the COMMITTED result reports (markdown tables) for display. Nothing is recomputed here.

The reports are written by scripts/run_v04.py and scripts/run_v05.py on the real dataset; this module only parses
their tables so the app and the figure script show exactly the committed numbers.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from coldpulse.config import repo_root

MODEL_REPORT = Path("reports/models/MODEL_RESULTS.md")
EVAL_REPORT = Path("reports/evaluation/EVALUATION_RESULTS.md")


@dataclass
class Table:
    heading: str  # nearest heading above the table ("## ..." or "### ...", without the hashes)
    section: str  # nearest level-2 heading above the table
    df: pd.DataFrame


def _number(col: pd.Series) -> pd.Series:
    """Convert a column to float only if every non-empty cell is numeric; '[a, b]' and text stay text."""
    s = col.str.strip()
    num = pd.to_numeric(s.where(s != ""), errors="coerce")
    return num if num.notna().sum() == (s != "").sum() else s


def parse_tables(text: str) -> list[Table]:
    tables, heading, section, rows = [], "", "", []

    def flush():
        if len(rows) >= 2:
            header, body = rows[0], [r for r in rows[2:] if len(r) == len(rows[0])]
            df = pd.DataFrame(body, columns=[h.strip() for h in header])
            tables.append(Table(heading, section, df.apply(_number)))
        rows.clear()

    for line in text.splitlines():
        if line.startswith("|"):
            rows.append(line.strip().strip("|").split("|"))
            continue
        flush()
        if line.startswith("#"):
            heading = line.lstrip("#").strip()
            if line.startswith("## "):
                section = heading
    flush()
    return tables


def load_report(rel_path: Path | str, root: Path | None = None) -> list[Table]:
    path = Path(root or repo_root()) / rel_path
    if not path.is_file():
        raise FileNotFoundError(f"Committed report not found: {rel_path}. Pull the repository again.")
    return parse_tables(path.read_text(encoding="utf-8"))


def find(tables: list[Table], heading_prefix: str, index: int = 0) -> pd.DataFrame:
    """The index-th table whose heading starts with `heading_prefix` (case-insensitive)."""
    hits = [t.df for t in tables if t.heading.lower().startswith(heading_prefix.lower())]
    if len(hits) <= index:
        raise KeyError(f"No table #{index} under a heading starting with '{heading_prefix}'")
    return hits[index]


def long_test_mae(tables: list[Table]) -> pd.DataFrame:
    """Long table of the v0.4 test-split MAE: target, slice, horizon_min, n, model, mae."""
    parts = []
    for t in tables:
        if t.heading.startswith("Test split, "):
            wide = t.df.copy()
            wide.insert(0, "target", t.heading.split(", ", 1)[1])
            parts.append(wide.melt(id_vars=["target", "slice", "horizon_min", "n"], var_name="model", value_name="mae"))
    if not parts:
        raise KeyError("No 'Test split, <sensor>' tables in the model report")
    return pd.concat(parts, ignore_index=True)


def parse_ci(ci: str) -> tuple[float, float]:
    lo, hi = ci.strip().strip("[]").split(",")
    return float(lo), float(hi)


RMSE_REPORT = Path("reports/models/RMSE_RESULTS.md")


def horizon_metrics(tables: list[Table]) -> pd.DataFrame:
    """Long table from RMSE_RESULTS.md: target, rows ('all' or 'disturbance'), metric, horizon_min, n, model, value."""
    parts = []
    for t in tables:
        head = [p.strip() for p in t.heading.split(",")]
        if len(head) < 3 or head[-1] not in ("MAE", "RMSE"):
            continue
        wide = t.df.copy()
        wide.insert(0, "target", head[0].split(" ")[0])
        wide.insert(1, "rows", "disturbance" if "disturbance" in head[-2] else "all")
        wide.insert(2, "metric", head[-1])
        parts.append(wide.melt(id_vars=["target", "rows", "metric", "horizon_min", "n"], var_name="model", value_name="value"))
    if not parts:
        raise KeyError("No '<sensor> ..., <rows>, MAE|RMSE' tables in the RMSE report")
    return pd.concat(parts, ignore_index=True)
