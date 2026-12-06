"""Run the v0.1 dataset audit end to end.

Usage (from repo root, after scripts/download_dataset.py):
    python scripts/run_audit.py
"""
from __future__ import annotations

import argparse
import json
import logging
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from coldpulse.audit import plots
from coldpulse.audit.actions import detect_event_timestamps, load_action_events, summarize_table
from coldpulse.audit.metrics import sensor_summary, target_candidates, threshold_crossings
from coldpulse.audit.report import build_report
from coldpulse.config import load_audit_config, load_dataset_config, repo_root, setup_logging
from coldpulse.data.download import md5_of
from coldpulse.data.loader import discover_logger_files, read_logger_csv, read_table_generic

log = logging.getLogger(__name__)
SOURCE_DIRS = {"raw": "Raw", "preprocessed": "Preprocessed"}


def _git_commit() -> str:
    try:
        out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=repo_root(), capture_output=True,
                             text=True, timeout=10)
        return out.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def _find_source_dir(data_dir: Path, source: str) -> Path:
    base = data_dir / "extracted"
    want = SOURCE_DIRS[source].lower()
    if base.is_dir():
        for p in base.iterdir():
            if p.is_dir() and p.name.lower() == want:
                return p
    raise FileNotFoundError(f"No extracted '{SOURCE_DIRS[source]}' folder under {base}. "
                            "Run: python scripts/download_dataset.py")


def _file_checks(data_dir: Path, ds_cfg: dict) -> list[dict]:
    rows = []
    for spec in ds_cfg["files"]:
        p = data_dir / spec["name"]
        if p.is_file():
            got = md5_of(p)
            rows.append({"file": spec["name"], "present": True, "md5_matches_config": got == spec["md5"]})
        else:
            rows.append({"file": spec["name"], "present": False, "md5_matches_config": ""})
    return rows


def audit_source(source: str, data_dir: Path, out_dir: Path, figures_dir: Path, cfg: dict,
                 events: pd.DataFrame | None) -> None:
    src_dir = _find_source_dir(data_dir, source)
    files = discover_logger_files(src_dir)
    if not files:
        raise FileNotFoundError(f"No CSV files found under {src_dir}")
    log.info("Auditing %s: %d logger files", source, len(files))

    data, summaries, gaps_all, stats_all, cross_all = {}, [], [], [], []
    for f in files:
        sensor = f.stem
        df, stats = read_logger_csv(f)
        data[sensor] = df
        summary, gaps = sensor_summary(sensor, df, cfg)
        summaries.append(summary)
        gaps.insert(0, "sensor", sensor)
        gaps_all.append(gaps)
        stats_all.append({"sensor": sensor, **{k: v for k, v in stats.as_dict().items()
                                               if k not in ("path", "malformed_samples")},
                          "malformed_samples": " || ".join(stats.malformed_samples)})
        for thr in cfg["experimental_thresholds_c"]:
            cross_all.append(threshold_crossings(sensor, df, thr, cfg))

    sdir = out_dir / source
    sdir.mkdir(parents=True, exist_ok=True)
    summ = pd.DataFrame(summaries)
    summ.to_csv(sdir / "sensor_summary.csv", index=False)
    pd.concat(gaps_all, ignore_index=True).to_csv(sdir / "gaps.csv", index=False)
    pd.DataFrame(stats_all).to_csv(sdir / "load_stats.csv", index=False)
    pd.concat(cross_all, ignore_index=True).to_csv(sdir / "threshold_crossings.csv", index=False)
    target_candidates(summ).to_csv(sdir / "target_candidates.csv", index=False)

    figures_dir.mkdir(parents=True, exist_ok=True)
    plots.plot_timelines(data, cfg, figures_dir / f"audit_{source}_timelines.png", source, events)
    plots.plot_availability(data, cfg, figures_dir / f"audit_{source}_availability.png", source)
    plots.plot_interval_hist(data, cfg, figures_dir / f"audit_{source}_intervals.png", source)


def run(data_dir: Path, out_dir: Path, figures_dir: Path, report_path: Path, cfg: dict, ds_cfg: dict,
        sources: list[str]) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    events = None
    for fname, key in (("experiment_actions.csv", "actions_summary.json"), ("overview.csv", "overview_summary.json")):
        p = data_dir / fname
        if p.is_file():
            table = read_table_generic(p)
            (out_dir / key).write_text(json.dumps(summarize_table(table), indent=2), encoding="utf-8")
            if fname == "experiment_actions.csv":
                events = load_action_events(table)
                if events is None:
                    ts, how = detect_event_timestamps(table)
                    log.warning("Action log layout not recognised; timestamps: %s", how)
                    if ts is not None:
                        events = pd.DataFrame({"action": "event", "start": ts, "end": ts})
                else:
                    log.info("Action log: %d rows, %s -> %s", len(events), events["start"].min(), events["end"].max())
        else:
            log.warning("%s not found in %s (skipping)", fname, data_dir)

    for source in sources:
        audit_source(source, data_dir, out_dir, figures_dir, cfg, events)

    meta = {"dataset": ds_cfg["record"], "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "git_commit": _git_commit(), "python": platform.python_version(), "pandas": pd.__version__,
            "numpy": np.__version__, "file_checks": _file_checks(data_dir, ds_cfg)}
    (out_dir / "audit_run_metadata.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    return build_report(out_dir, figures_dir, report_path, meta, cfg, sources)


def main(argv: list[str] | None = None) -> int:
    root = repo_root()
    ap = argparse.ArgumentParser(description="ColdPulse v0.1 dataset audit.")
    ap.add_argument("--data-dir", type=Path, default=root / "data" / "raw")
    ap.add_argument("--out-dir", type=Path, default=root / "reports" / "audit")
    ap.add_argument("--figures-dir", type=Path, default=root / "reports" / "figures")
    ap.add_argument("--report", type=Path, default=root / "docs" / "DATASET_AUDIT_REPORT.md")
    ap.add_argument("--config", type=Path, default=root / "configs" / "audit.json")
    ap.add_argument("--sources", nargs="+", choices=list(SOURCE_DIRS), help="Default: from config.")
    args = ap.parse_args(argv)
    setup_logging()
    cfg = load_audit_config(args.config)
    try:
        report = run(args.data_dir, args.out_dir, args.figures_dir, args.report, cfg, load_dataset_config(),
                     args.sources or cfg["sources"])
    except FileNotFoundError as exc:
        log.error("%s", exc)
        return 1
    log.info("Audit complete. Report: %s", report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
