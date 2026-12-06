"""Generate docs/DATASET_AUDIT_REPORT.md from actual audit outputs.

Only measured facts are written. Interpretation and target selection are left as
explicit TODO sections for the team to complete after reviewing the numbers.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def md_table(df: pd.DataFrame, float_digits: int = 3) -> str:
    if df.empty:
        return "_(none)_\n"

    def fmt(v):
        if isinstance(v, float):
            return "" if pd.isna(v) else f"{v:.{float_digits}f}"
        return "" if pd.isna(v) else str(v)

    header = "| " + " | ".join(str(c) for c in df.columns) + " |"
    sep = "|" + "|".join(["---"] * len(df.columns)) + "|"
    body = ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join([header, sep, *body]) + "\n"


def _table_section(title: str, summary: dict) -> str:
    out = [f"### {title}\n", f"- Rows: {summary['n_rows']}",
           f"- Columns: {', '.join(summary['columns'])}",
           f"- Timestamp detection: {summary['timestamp_detection']}"]
    if "timestamp_min" in summary:
        out.append(f"- Timestamp range: {summary['timestamp_min']} → {summary['timestamp_max']} "
                   f"({summary.get('timestamp_unparseable_rows', 0)} unparseable rows)")
    for col, counts in summary["categorical_value_counts"].items():
        out.append(f"- Values in `{col}`: " + ", ".join(f"{k} (×{v})" for k, v in counts.items()))
    if "events" in summary:
        ev = summary["events"]
        out.append(f"- Action-log span: {ev['first_start']} \u2192 {ev['last_end']} over {ev['distinct_days']} distinct days; "
                   f"rows with End < Start: {ev['rows_with_end_before_start']}")
        rows = [{"action": a, "rows": v["n"], "Start\u2192End min (min)": v["duration_min_min"],
                 "median": v["duration_min_median"], "max": v["duration_min_max"]}
                for a, v in ev["by_action"].items()]
        out.append("\nPer-action row counts and the interval between the logged Start Time and End Time "
                   "(how these intervals map to physical door state must be confirmed from the paper):\n")
        out.append(md_table(pd.DataFrame(rows)))
    out.append("\nFirst rows exactly as stored:\n")
    out.append(md_table(pd.DataFrame(summary["head"])))
    return "\n".join(out)


def build_report(out_dir: Path, figures_dir: Path, report_path: Path, meta: dict, cfg: dict,
                 sources: list[str]) -> Path:
    L: list[str] = []
    L.append("# Dataset Audit Report (v0.1)\n")
    L.append("> **Auto-generated** by `python scripts/run_audit.py` from the real downloaded data. "
             "Numbers below are measured, not estimated. Sections marked **TEAM TO COMPLETE** need human judgement.\n")
    L.append("## 1. Provenance\n")
    rec = meta["dataset"]
    L.append(f"- Dataset: *{rec['title']}* — {rec['url']} (DOI {rec['doi']}, {rec['version']})")
    L.append(f"- Creators: {'; '.join(rec['creators'])}")
    L.append(f"- Licence: {rec['licence']} — attribution required")
    L.append(f"- Audit run (UTC): {meta['run_utc']} | ColdPulse commit: `{meta['git_commit']}` | "
             f"Python {meta['python']} | pandas {meta['pandas']} | numpy {meta['numpy']}")
    L.append("- File integrity (md5 of files present vs. `configs/dataset.json`):\n")
    L.append(md_table(pd.DataFrame(meta["file_checks"])))
    L.append("## 2. Audit settings\n")
    L.append("```json\n" + json.dumps({k: v for k, v in cfg.items() if not k.startswith("_")}, indent=2) + "\n```\n")
    L.append("Nominal sampling (5 s) is taken from the dataset record; thresholds are **experimental** "
             "exploration values, not safety limits.\n")

    for src in sources:
        sdir = out_dir / src
        if not (sdir / "sensor_summary.csv").is_file():
            L.append(f"## Source: {src}\n\n_Not audited in this run._\n")
            continue
        summ = pd.read_csv(sdir / "sensor_summary.csv")
        stats = pd.read_csv(sdir / "load_stats.csv")
        gaps = pd.read_csv(sdir / "gaps.csv")
        cross = pd.read_csv(sdir / "threshold_crossings.csv")
        cand = pd.read_csv(sdir / "target_candidates.csv")
        L.append(f"## Source: `{src}` ({len(summ)} logger files)\n")
        L.append("### Parsing statistics\n")
        L.append(md_table(stats[["sensor", "total_lines", "header_lines", "blank_lines", "rows_without_timestamp",
                                 "malformed_lines", "rows_loaded", "timestamp_unparseable",
                                 "temperature_unparseable", "humidity_unparseable"]]))
        L.append("### Coverage and sampling\n")
        L.append(md_table(summ[["sensor", "first_timestamp", "last_timestamp", "span_h", "rows", "coverage_fraction",
                                "timestamp_duplicates", "timestamp_out_of_order", "interval_median_s",
                                "interval_p95_s", "interval_max_s", "n_gaps", "total_gap_h", "longest_gap_s",
                                "longest_segment_h"]]))
        L.append("### Temperature (°C, readings inside physical range)\n")
        L.append(md_table(summ[["sensor", "temp_valid", "temp_nan", "temp_out_of_range", "temp_min", "temp_p01",
                                "temp_median", "temp_mean", "temp_p99", "temp_max", "temp_std"]]))
        L.append("### Humidity (%RH, readings inside physical range)\n")
        L.append(md_table(summ[["sensor", "hum_valid", "hum_nan", "hum_out_of_range", "hum_min", "hum_median",
                                "hum_mean", "hum_max", "hum_std"]]))
        L.append("### Ten longest gaps across all loggers\n")
        if len(gaps):
            L.append(md_table(gaps.sort_values("duration_s", ascending=False).head(10)))
        else:
            L.append("_(no gaps above the threshold)_\n")
        L.append("### Exploratory threshold crossings (EXPERIMENTAL thresholds)\n")
        if len(cross):
            agg = (cross.groupby(["sensor", "threshold_c"]).agg(events=("start", "count"),
                   total_h=("duration_s", lambda s: s.sum() / 3600.0), max_peak_c=("peak_temp_c", "max"))
                   .reset_index())
            L.append(md_table(agg))
        else:
            L.append("**No upward crossing events** were found for any sensor at the configured thresholds.\n")
        L.append("### Target-sensor candidates (descriptive only — no target selected)\n")
        L.append(md_table(cand))
        for name, label in (("timelines", "Temperature timelines"), ("availability", "Data availability"),
                            ("intervals", "Sampling intervals")):
            fig = figures_dir / f"audit_{src}_{name}.png"
            if fig.is_file():
                L.append(f"![{label} ({src})](../reports/figures/{fig.name})\n")

    L.append("## Experiment actions and overview files\n")
    for fname, title in (("actions_summary.json", "experiment_actions.csv"),
                         ("overview_summary.json", "overview.csv")):
        p = out_dir / fname
        if p.is_file():
            L.append(_table_section(title, json.loads(p.read_text(encoding="utf-8"))))
        else:
            L.append(f"### {title}\n\n_Not found in this run._\n")

    L.append("## TEAM TO COMPLETE after reviewing the above\n")
    L.append("- [ ] Which logger file corresponds to which physical placement (fixed vs. movable / water-crate)? "
             "This mapping is NOT in the logger CSVs; confirm from `overview.csv`, `experiment_actions.csv` or the "
             "ACSOS-C paper before using it. Do not guess.")
    L.append("- [ ] Do the logged actions distinguish door openings from sensor moves? Record the exact labels.")
    L.append("- [ ] Candidate prediction target and justification (completeness, continuity, signal variation).")
    L.append("- [ ] Whether any experimental threshold produces genuine events; decide and justify the threshold or "
             "state that excursion labelling is not supported.")
    L.append("- [ ] Read DOI 10.3390/jsan14050102 (journal article derived from this dataset) and note overlap with ColdPulse.\n")
    L.append("## Limitations of this audit\n")
    L.append("- Timestamps are naive local logger times; no timezone or clock-drift check was possible.")
    L.append("- Physical-range checks only catch impossible readings, not sensor bias or drift.")
    L.append("- Crossing counts depend on the experimental thresholds and duration filter in `configs/audit.json`.")
    L.append("- Door-opening events are disturbances, not temperature excursions; they are not conflated here.\n")

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(L), encoding="utf-8")
    return report_path
