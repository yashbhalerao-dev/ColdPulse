"""v0.5 research evaluation. Parts are independent and resumable:

    python scripts/run_v05.py --part bootstrap|alarms|rolling|sensitivity|phase
    python scripts/run_v05.py --report          # assemble reports/evaluation/EVALUATION_RESULTS.md

Needs the per-row predictions written by `scripts/run_v04.py` (reports/models/parts/preds_*.csv.gz).
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from coldpulse.audit.report import md_table
from coldpulse.config import repo_root, setup_logging
from coldpulse.evaluation.alarms import alarm_evaluation, crossing_events
from coldpulse.evaluation.bootstrap import compare_models
from coldpulse.evaluation.metrics import evaluate_predictions
from coldpulse.evaluation.rolling import run_fold
from coldpulse.experiments.common import Context, load_context
from coldpulse.models import xgbmodel
from coldpulse.models.xgbmodel import FAMILIES, train_family
from coldpulse.physics.run import run_one as run_physics

log = logging.getLogger(__name__)
HZ = [5, 15, 30]
PAIRS = [("xgb_delta", "persistence"), ("pgrl_newton", "persistence"), ("pgrl_door", "persistence"), ("xgb_direct", "persistence"),
         ("physics_door", "persistence"), ("pgrl_newton", "xgb_delta"), ("pgrl_door", "xgb_delta"), ("pgrl_door", "pgrl_newton")]
ALARM_MODELS = ["linear_trend", "persistence", "physics_door", "xgb_direct", "xgb_delta", "pgrl_newton", "pgrl_door"]
ROLL_DAYS = ["2024-09-05", "2024-09-06", "2024-09-09", "2024-09-10", "2024-09-11"]


def load_preds(parts: Path, target: str, hz: list[int]) -> dict[str, pd.DataFrame]:
    flat = pd.read_csv(parts / f"preds_{target}.csv.gz", index_col=0, parse_dates=True)
    models = sorted({c.split("__")[0] for c in flat.columns})
    return {m: flat[[f"{m}__pred_{h}m" for h in hz]].rename(columns=lambda c, m=m: c.split("__")[1]) for m in models}


def part_bootstrap(ctx: Context, mparts: Path, out: Path, res: str) -> None:
    hz = list(ctx.pp["horizons_min"])
    rows = []
    for target, _ in ctx.targets():
        df = ctx.dataset(target, res)
        preds = load_preds(mparts, target, hz)
        rows.append(compare_models(df, preds, PAIRS, HZ, ("all", "disturbance"), n_boot=2000, seed=0).assign(target=target))
    pd.concat(rows).to_csv(out / "bootstrap.csv", index=False)


def part_alarms(ctx: Context, mparts: Path, out: Path, res: str) -> None:
    target = ctx.pp["targets"]["primary"]
    hz = list(ctx.pp["horizons_min"])
    df = ctx.dataset(target, res)
    preds = load_preds(mparts, target, hz)
    preds["linear_trend"] = pd.DataFrame({f"pred_{h}m": df["T"] + df["dT_5m"] / 5.0 * h for h in hz}, index=df.index)
    rows = []
    for thr in (8.0, 10.0):
        for h in HZ:
            for m in ALARM_MODELS:
                rows.append({"model": m, **alarm_evaluation(df, preds[m][f"pred_{h}m"], h, thr)})
    pd.DataFrame(rows).to_csv(out / "alarms.csv", index=False)
    ev = []
    for sp in ("train", "val", "test"):
        for thr in (6.0, 8.0, 10.0):
            e = crossing_events(df[df.split == sp]["T"], thr)
            ev.append({"split": sp, "threshold_c": thr, "true_events": len(e)})
    pd.DataFrame(ev).to_csv(out / "event_counts.csv", index=False)


def part_rolling(ctx: Context, out: Path, res: str) -> None:
    rows = []
    for target in (ctx.pp["targets"]["primary"], ctx.pp["targets"]["comparison"][0]):
        df = ctx.dataset(target, res)
        for day in ROLL_DAYS:
            log.info("rolling %s %s", target, day)
            rows.append(run_fold(df, pd.Timestamp(day), [15, 30]).assign(target=target))
    pd.concat(rows).to_csv(out / "rolling.csv", index=False)


def _eval_against(df0: pd.DataFrame, pred: pd.DataFrame, name: str, extra: dict) -> pd.DataFrame:
    ev = evaluate_predictions(df0, {name: pred}, HZ, splits=("test",), slices=("all", "disturbance"))
    return ev.assign(**extra)


def part_sensitivity(ctx: Context, mparts: Path, out: Path, res: str) -> None:
    target = ctx.pp["targets"]["primary"]
    hz = list(ctx.pp["horizons_min"])
    df0 = ctx.dataset(target, res)
    phys = run_physics(ctx, target, res)
    rows = [_eval_against(df0, load_preds(mparts, target, hz)[m], m, {"variant": "baseline (v0.4)"}) for m in ("xgb_delta", "pgrl_newton")]
    old = xgbmodel.BASE_PARAMS["n_estimators"]
    xgbmodel.BASE_PARAMS["n_estimators"] = 1500
    try:
        for fam in [f for f in FAMILIES if f.name in ("xgb_delta", "pgrl_newton")]:
            p, _, _ = train_family(df0, hz, fam, dict(phys["pred"]), 0)
            rows.append(_eval_against(df0, p, fam.name, {"variant": "tree cap 1500"}))
    finally:
        xgbmodel.BASE_PARAMS["n_estimators"] = old
    fam = next(f for f in FAMILIES if f.name == "pgrl_newton")
    for shift in (-5, 5):
        ev = ctx.events.copy()
        ev["start"] += pd.Timedelta(minutes=shift)
        ev["end"] += pd.Timedelta(minutes=shift)
        ctx2 = dataclasses.replace(ctx, events=ev, _cache={})
        phys2 = run_physics(ctx2, target, res)
        p, _, _ = train_family(ctx2.dataset(target, res), hz, fam, dict(phys2["pred"]), 0)
        rows.append(_eval_against(df0, p, fam.name, {"variant": f"door times shifted {shift:+d} min"}))   # same labels/targets as baseline
    pd.concat(rows).assign(target=target).to_csv(out / "sensitivity.csv", index=False)


def part_phase(ctx: Context, mparts: Path, out: Path, res: str) -> None:
    target = ctx.pp["targets"]["primary"]
    hz = list(ctx.pp["horizons_min"])
    df = ctx.dataset(target, res)
    preds = load_preds(mparts, target, hz)
    phase = pd.Series("quiet (>60 min since last door close)", index=df.index)
    phase[df["min_since_door_closed"] <= 60] = "15-60 min after door closed"
    phase[df["min_since_door_closed"] <= 15] = "0-15 min after door closed"
    phase[df["door_open"] == 1] = "door open"
    h, rows = 15, []
    te = df["split"] == "test"
    for ph in ["door open", "0-15 min after door closed", "15-60 min after door closed", "quiet (>60 min since last door close)"]:
        ok = te & (phase == ph) & df[f"y_{h}m"].notna()
        for m in ("persistence", "xgb_delta", "pgrl_newton", "pgrl_door"):
            ok &= preds[m][f"pred_{h}m"].notna()
        for m in ("persistence", "xgb_delta", "pgrl_newton", "pgrl_door"):
            e = (preds[m].loc[ok, f"pred_{h}m"] - df.loc[ok, f"y_{h}m"])
            rows.append({"phase": ph, "model": m, "n": int(ok.sum()), "MAE": float(e.abs().mean()), "bias": float(e.mean())})
    pd.DataFrame(rows).to_csv(out / "phase.csv", index=False)
    e = (preds["pgrl_newton"][f"pred_{h}m"] - df[f"y_{h}m"]).abs()
    top = e[te].sort_values(ascending=False).head(8).index
    pd.DataFrame({"t": top, "T_now": df.loc[top, "T"].to_numpy(), "actual_t_plus_15": df.loc[top, f"y_{h}m"].to_numpy(),
                  "pgrl_newton_pred": preds["pgrl_newton"].loc[top, f"pred_{h}m"].to_numpy(), "abs_error": e.loc[top].to_numpy(),
                  "door_open": df.loc[top, "door_open"].to_numpy(), "min_since_door_closed": df.loc[top, "min_since_door_closed"].to_numpy()}
                 ).to_csv(out / "top_errors.csv", index=False)


def write_report(out: Path) -> Path:
    L = ["# Research evaluation results (auto-generated)\n",
         "Produced by `python scripts/run_v05.py` from the v0.4 predictions (resolution `1min_mean`, test split unless stated). All models in a comparison are scored on identical rows. "
         "Intervals are 95 % percentile intervals of a paired block bootstrap (120-min blocks, 2000 resamples, seed 0) of MAE(candidate) - MAE(reference); negative = candidate better. "
         "**With about 9 door-open intervals in the test period these are small-sample results; an interval containing 0 means the difference is not established.**\n"]
    if (out / "bootstrap.csv").is_file():
        b = pd.read_csv(out / "bootstrap.csv")
        L.append("## 1. Paired block-bootstrap comparisons\n")
        KEY = [("xgb_delta", "persistence"), ("pgrl_newton", "persistence"), ("pgrl_door", "persistence"), ("pgrl_newton", "xgb_delta"), ("pgrl_door", "pgrl_newton")]
        L.append("Key comparisons for SENSOR07 and SENSOR08 (all pairs and SENSOR02 are in `bootstrap.csv`).\n")
        for tgt in ["SENSOR07", "SENSOR08"]:
            t = b[(b.target == tgt) & (b.horizon_min.isin([15, 30]))].copy()
            t = t[[(c, r) in KEY for c, r in zip(t.candidate, t.reference)]]
            if t.empty:
                continue
            t["comparison"] = t["candidate"] + " vs " + t["reference"]
            t["CI95"] = t.apply(lambda r: f"[{r.ci_low:+.3f}, {r.ci_high:+.3f}]", axis=1)
            L.append(f"### {tgt}\n")
            L.append(md_table(t[["comparison", "slice", "horizon_min", "n", "n_blocks", "MAE_candidate", "MAE_reference", "mean_diff", "CI95", "p_candidate_better"]].sort_values(["slice", "horizon_min", "comparison"])))
    if (out / "alarms.csv").is_file():
        a = pd.read_csv(out / "alarms.csv")
        c = pd.read_csv(out / "event_counts.csv")
        L.append("## 2. Threshold alarms on SENSOR07 (EXPERIMENTAL thresholds, test split)\n")
        L.append("True up-crossing events (stay above the threshold >= 5 min), by split:\n")
        L.append(md_table(c))
        L.append("Alarm = currently <= threshold and forecast for t+h > threshold. Event recall counts true events with an alarm in the h minutes before the start; false-alarm episodes merge consecutive alarms (gap <= 5 min).\n")
        cols = ["model", "threshold_c", "horizon_min", "n_events", "events_detected", "median_lead_min", "origin_positives", "TP", "FP", "FN", "precision", "recall", "F1", "false_alarm_episodes", "false_alarm_episodes_per_day"]
        a = a[a.model.isin(["linear_trend", "persistence", "xgb_delta", "pgrl_newton", "pgrl_door"]) & (a.horizon_min == 15)]
        L.append("Horizon 15 min shown (other horizons and models in `alarms.csv`).\n")
        L.append(md_table(a[cols].sort_values(["threshold_c", "model"])))
    if (out / "rolling.csv").is_file():
        r = pd.read_csv(out / "rolling.csv")
        L.append("## 3. Rolling-origin folds (train on all earlier days, test on one day; fixed hyper-parameters)\n")
        keep = ["persistence", "xgb_delta", "pgrl_newton", "pgrl_door"]
        for tgt in sorted(r.target.unique()):
            L.append(f"### {tgt} (MAE; `all` = all rows, `dist` = door-disturbance rows)\n")
            rows = []
            for (fold, h), g in r[r.target == tgt].groupby(["fold", "horizon_min"]):
                row = {"fold": fold, "h": h, "door_openings": int(g["door_openings_in_test"].iloc[0]), "n_train": int(g["n_train"].iloc[0])}
                for sl, tag in (("all", "all"), ("disturbance", "dist")):
                    for m in keep:
                        v = g[(g.slice == sl) & (g.model == m)]["MAE"]
                        row[f"{m}_{tag}"] = float(v.iloc[0]) if len(v) else np.nan
                rows.append(row)
            L.append(md_table(pd.DataFrame(rows)))
    if (out / "sensitivity.csv").is_file():
        s = pd.read_csv(out / "sensitivity.csv")
        L.append("## 4. Sensitivity (SENSOR07, test; labels and targets of the baseline)\n")
        t = s[s.horizon_min.isin([15, 30])].pivot_table(index=["model", "variant"], columns=["slice", "horizon_min"], values="MAE").round(3)
        t.columns = [f"{a}_{b}min" for a, b in t.columns]
        L.append(md_table(t.reset_index()))
    if (out / "phase.csv").is_file():
        p = pd.read_csv(out / "phase.csv")
        L.append("## 5. Error analysis by door phase (SENSOR07, 15 min horizon, test)\n")
        L.append(md_table(p.pivot_table(index=["phase", "n"], columns="model", values="MAE").reset_index()))
        L.append("Largest 15-min errors of `pgrl_newton` on the test split:\n")
        L.append(md_table(pd.read_csv(out / "top_errors.csv")))
    L.append("Full tables are written to this folder as CSV by the script and are not committed.\n")
    path = out / "EVALUATION_RESULTS.md"
    path.write_text("\n".join(L), encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    root = repo_root()
    ap = argparse.ArgumentParser(description="ColdPulse v0.5 evaluation.")
    ap.add_argument("--data-dir", type=Path, default=root / "data" / "raw")
    ap.add_argument("--models-parts", type=Path, default=root / "reports" / "models" / "parts")
    ap.add_argument("--out-dir", type=Path, default=root / "reports" / "evaluation")
    ap.add_argument("--resolution", default="1min_mean")
    ap.add_argument("--part", choices=["bootstrap", "alarms", "rolling", "sensitivity", "phase"])
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args(argv)
    setup_logging()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.part:
        ctx = load_context(args.data_dir)
        {"bootstrap": lambda: part_bootstrap(ctx, args.models_parts, args.out_dir, args.resolution),
         "alarms": lambda: part_alarms(ctx, args.models_parts, args.out_dir, args.resolution),
         "rolling": lambda: part_rolling(ctx, args.out_dir, args.resolution),
         "sensitivity": lambda: part_sensitivity(ctx, args.models_parts, args.out_dir, args.resolution),
         "phase": lambda: part_phase(ctx, args.models_parts, args.out_dir, args.resolution)}[args.part]()
    if args.report or args.part:
        write_report(args.out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
