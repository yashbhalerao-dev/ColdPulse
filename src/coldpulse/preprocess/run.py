"""v0.2 driver: cross-check, build datasets, leakage checks, high-temperature investigation, quality report.

    python scripts/run_v02.py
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

from coldpulse.audit.report import md_table
from coldpulse.config import load_audit_config, load_dataset_config, load_json, repo_root, setup_logging
from coldpulse.data.download import md5_of
from coldpulse.preprocess.dataset import build_dataset, leakage_check, summarize_dataset
from coldpulse.preprocess.events import load_events
from coldpulse.preprocess.investigate import deviation_segments, plot_segments
from coldpulse.preprocess.quality import crosscheck_raw_vs_preprocessed, threshold_applicability
from coldpulse.preprocess.series import clean_observations, common_window, find_source_dir, load_sensor_frames, resample_observations

log = logging.getLogger(__name__)


def _git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=repo_root(), capture_output=True, text=True, timeout=10).stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def all_targets(pp: dict) -> list[tuple[str, str]]:
    t = pp["targets"]
    return [(t["primary"], "primary")] + [(s, "secondary") for s in t["secondary"]] + [(s, "comparison") for s in t["comparison"]]


def run(data_dir: Path, out_dir: Path, processed_dir: Path, report_path: Path, pp: dict, audit_cfg: dict, ds_cfg: dict) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)
    nominal = audit_cfg["nominal_sampling_s"]
    events = load_events(Path(data_dir) / "experiment_actions.csv")
    needed = {s for tgt, _ in all_targets(pp) for s in [tgt] + pp["reference_sensors"][tgt]} | set(pp["investigation"]["movable_sensors"])
    raw = load_sensor_frames(data_dir, "raw")
    obs = {sid: clean_observations(raw[sid], audit_cfg) for sid in sorted(needed)}

    # 1. raw vs preprocessed cross-check (are there values in the authors' file that are not raw observations?)
    cross = None
    try:
        pre = load_sensor_frames(data_dir, "preprocessed")
        cross = crosscheck_raw_vs_preprocessed(raw, pre, audit_cfg)
        cross.to_csv(out_dir / "crosscheck_raw_vs_preprocessed.csv", index=False)
    except FileNotFoundError as exc:
        log.warning("Preprocessed data not available: %s", exc)

    # 2. datasets
    summaries, leak = [], []
    for target, role in all_targets(pp):
        refs = pp["reference_sensors"][target]
        for res in pp["resolutions"]:
            fn = lambda o, t=target, r=refs, rs=res: build_dataset(o, t, r, events, pp, rs["step_s"], rs["agg"], nominal)
            df = fn(obs)
            name = f"{target}_{res['name']}"
            df.to_csv(processed_dir / f"{name}.csv.gz", compression="gzip")
            s = summarize_dataset(df, pp["horizons_min"])
            s.insert(0, "resolution", res["name"]); s.insert(0, "role", role); s.insert(0, "target", target)
            summaries.append(s)
            if role == "primary":
                span = df.index[-1] - df.index[0]
                cut = df.index[0] + span * 0.4
                chk = leakage_check(fn, obs, cut)
                chk.update({"target": target, "resolution": res["name"]})
                leak.append(chk)
                log.info("Leakage check %s: passed=%s", name, chk["passed"])
    summary = pd.concat(summaries, ignore_index=True)
    summary.to_csv(out_dir / "dataset_summary.csv", index=False)
    (out_dir / "leakage_checks.json").write_text(json.dumps(leak, indent=2), encoding="utf-8")

    # 3. thresholds: which experimental thresholds give meaningful events on the primary target?
    prim = pp["targets"]["primary"]
    grid = common_window({s: resample_observations(obs[s], 60, "mean", pp["min_bin_coverage"], nominal)
                          for s in [prim] + pp["reference_sensors"][prim]}, 60)
    thr = threshold_applicability(grid[prim]["temperature"], audit_cfg["experimental_thresholds_c"])
    thr.to_csv(out_dir / "threshold_applicability_primary_1min.csv", index=False)

    # 4. high-temperature investigation (kept in the data; only described)
    inv = pp["investigation"]
    fixed_refs = pp["reference_sensors"]["SENSOR02"]
    g = common_window({s: resample_observations(obs[s], 60, "mean", pp["min_bin_coverage"], nominal)
                       for s in list(dict.fromkeys(inv["movable_sensors"] + fixed_refs + [prim]))}, 60)
    ref = pd.concat([g[s]["temperature"] for s in fixed_refs], axis=1).median(axis=1)
    segs, series = {}, {}
    for s in inv["movable_sensors"] + [prim]:
        T = g[s]["temperature"]
        rf = ref if s in inv["movable_sensors"] else pd.concat([g[x]["temperature"] for x in pp["reference_sensors"][prim]], axis=1).median(axis=1)
        segs[s] = deviation_segments(T, rf, inv["delta_c"], inv["min_duration_min"], inv["merge_gap_min"], 60, events)
        segs[s].insert(0, "sensor", s)
        series[s] = T
    seg_all = pd.concat(segs.values(), ignore_index=True)
    seg_all.to_csv(out_dir / "high_temperature_segments.csv", index=False)
    plot_segments(series, segs, events, out_dir / "high_temperature_segments.png")

    meta = {"run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "git_commit": _git_commit(),
            "python": platform.python_version(), "pandas": pd.__version__, "numpy": np.__version__,
            "inputs_md5": {n: md5_of(Path(data_dir) / n) for n in ("Raw.zip", "Preprocessed.zip", "experiment_actions.csv")
                           if (Path(data_dir) / n).is_file()},
            "preprocess_config": pp}
    (out_dir / "run_metadata_v02.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    return write_report(report_path, out_dir, pp, meta, cross, summary, leak, thr, seg_all)


def write_report(path: Path, out_dir: Path, pp: dict, meta: dict, cross, summary, leak, thr, seg_all) -> Path:
    L = ["# Data Quality Report (v0.2)\n",
         "> Auto-generated by `python scripts/run_v02.py` from the real dataset. All numbers are measured.\n",
         f"- Run (UTC): {meta['run_utc']} | commit `{meta['git_commit']}` | Python {meta['python']} | pandas {meta['pandas']}",
         f"- Input md5: {json.dumps(meta['inputs_md5'])}\n",
         "## 1. Processing policy\n",
         "- Raw 5-second observations are preserved; every dataset is derived from the **raw** logger files.",
         "- Aggregation bins are right-labelled `(t-step, t]` so the value at t uses no later reading. Bins with less than "
         f"{pp['min_bin_coverage']:.0%} of the nominal readings are **NaN (not observed)**; nothing is interpolated or imputed.",
         "- Resolutions compared: " + ", ".join(f"`{r['name']}`" for r in pp["resolutions"]) + ". The final resolution is chosen from experiment results (v0.4/v0.5), not here.",
         f"- Targets: primary `{pp['targets']['primary']}`, secondary {pp['targets']['secondary']}, comparison {pp['targets']['comparison']}; "
         f"excluded for insufficient coverage: {pp['targets']['excluded_insufficient_coverage']}.",
         "- Door features use only door state at or before the origin time (see `docs/TECHNICAL_DECISIONS.md`).\n",
         "## 2. Raw vs. authors' preprocessed files\n"]
    if cross is not None:
        L.append(md_table(cross))
        L.append("`pre_values_without_raw` > 0 or `temp_different` > 0 would mean the preprocessed file contains values that are not raw observations.\n")
    else:
        L.append("_Preprocessed data not available in this run._\n")
    L.append("## 3. Datasets built\n")
    L.append(md_table(summary))
    L.append("## 4. Leakage checks on real data\n")
    L.append("Check: features at every origin <= cut are identical when all observations after the cut are removed.\n")
    L.append(md_table(pd.DataFrame([{k: (", ".join(v) if isinstance(v, list) else v) for k, v in c.items()} for c in leak])))
    L.append("## 5. Experimental thresholds on the primary target (1-min)\n")
    L.append(md_table(thr))
    L.append("A threshold that the signal is always above (share ~1, one crossing) or never reaches has no meaningful excursion events.\n")
    L.append("## 6. High-temperature segments (data-inferred, NOT logged events)\n")
    L.append(f"Rule: sensor minus fixed-sensor median > {pp['investigation']['delta_c']} °C for >= {pp['investigation']['min_duration_min']} min "
             f"(merge gap {pp['investigation']['merge_gap_min']} min). Figure: `reports/preprocessing/high_temperature_segments.png`.\n")
    L.append(md_table(seg_all))
    L.append("\n![High-temperature segments](../reports/preprocessing/high_temperature_segments.png)\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L), encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    root = repo_root()
    ap = argparse.ArgumentParser(description="ColdPulse v0.2 preprocessing run.")
    ap.add_argument("--data-dir", type=Path, default=root / "data" / "raw")
    ap.add_argument("--out-dir", type=Path, default=root / "reports" / "preprocessing")
    ap.add_argument("--processed-dir", type=Path, default=root / "data" / "processed")
    ap.add_argument("--report", type=Path, default=root / "docs" / "DATA_QUALITY_REPORT.md")
    ap.add_argument("--config", type=Path, default=root / "configs" / "preprocess.json")
    args = ap.parse_args(argv)
    setup_logging()
    try:
        rep = run(args.data_dir, args.out_dir, args.processed_dir, args.report, load_json(args.config),
                  load_audit_config(), load_dataset_config())
    except (FileNotFoundError, ValueError, KeyError) as exc:
        log.error("%s", exc)
        return 1
    log.info("v0.2 complete. Report: %s", rep)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
