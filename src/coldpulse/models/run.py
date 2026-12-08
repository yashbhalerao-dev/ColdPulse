"""v0.4: persistence, physics, XGBoost-only, PGRL and ablations on the real data.

    python scripts/run_v04.py [--targets SENSOR07 ...] [--resolution 1min_mean]

Protocol: parameters/trees are fitted on the TRAIN split; hyper-parameters and early stopping use the VALIDATION split;
the TEST split is only used for the final report. Fixed seed, single thread.
"""
from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from coldpulse.audit.report import md_table
from coldpulse.config import repo_root, setup_logging
from coldpulse.evaluation.metrics import evaluate_predictions
from coldpulse.experiments.common import Context, load_context
from coldpulse.models.featuresets import select_features
from coldpulse.models.xgbmodel import FAMILIES, fit_select, save_models, train_family
from coldpulse.physics.run import persistence, run_one as run_physics

log = logging.getLogger(__name__)
SEED = 0
MODELS_ORDER = ["persistence", "physics_newton", "physics_door", "xgb_direct", "xgb_delta", "pgrl_newton", "pgrl_door"]
ABLATION_ORDER = ["xgb_direct", "xgb_direct_noevents", "xgb_direct_norefs", "pgrl_newton", "pgrl_newton_noevents", "pgrl_door"]


def run_target(ctx: Context, target: str, res: str, model_dir: Path | None = None) -> dict:
    hz = list(ctx.pp["horizons_min"])
    phys = run_physics(ctx, target, res)
    df = phys["df"]
    bases = dict(phys["pred"])
    preds, records, models_all = dict(phys["pred"]), [], {}
    for fam in FAMILIES:
        p, models, rec = train_family(df, hz, fam, bases, SEED)
        preds[fam.name] = p
        records += rec
        models_all[fam.name] = models
        log.info("%s %s %s trained", target, res, fam.name)
    results = evaluate_predictions(df, preds, hz)
    results.insert(0, "resolution", res); results.insert(0, "target", target)
    if model_dir is not None:
        for name, models in models_all.items():
            save_models(models, model_dir / f"{target}_{res}", name)
    imp = {}
    if "pgrl_door" in models_all:
        m = models_all["pgrl_door"][min(models_all["pgrl_door"], key=lambda x: abs(x - 15))]   # horizon closest to 15 min
        score = m.get_booster().get_score(importance_type="gain")
        imp = dict(sorted(score.items(), key=lambda kv: -kv[1])[:10])
    return {"results": results, "hyper": pd.DataFrame(records).assign(target=target, resolution=res), "df": df,
            "physics_params": {k: v.as_dict() for k, v in phys["params"].items()}, "importance": imp}


def resolution_experiment(ctx: Context, target: str, names: list[str]) -> pd.DataFrame:
    """Does finer/other input resolution help? Inputs differ, the TARGET is common: the 1-min-mean value at t+h,
    at the origins of the 1-min-mean dataset; model: XGBoost-only with the full feature set."""
    hz = list(ctx.pp["horizons_min"])
    ref = ctx.dataset(target, "1min_mean")
    rows = []
    for name in names:
        d = ctx.dataset(target, name)
        idx = ref.index.intersection(d.index)
        X = d.loc[idx, select_features(d, "full")]
        split = ref.loc[idx, "split"]
        for h in hz:
            y = ref.loc[idx, f"y_{h}m"]
            ok = y.notna() & d.loc[idx, "T"].notna()
            tr, va, te = ok & (split == "train"), ok & (split == "val"), ok & (split == "test")
            model, params, _ = fit_select(X[tr], y[tr].to_numpy(), X[va], y[va].to_numpy(), SEED)
            for sp, m in (("val", va), ("test", te)):
                err = np.abs(model.predict(X[m]) - y[m].to_numpy())
                dist = ref.loc[idx, "lbl_disturbance"][m].to_numpy()
                rows.append({"features_resolution": name, "split": sp, "horizon_min": h, "n": int(m.sum()), "MAE": float(err.mean()),
                             "MAE_disturbance": float(err[dist].mean()) if dist.any() else np.nan})
    return pd.DataFrame(rows).assign(target=target)


def write_summary(out_dir: Path, results: pd.DataFrame, hyper: pd.DataFrame, res_exp: pd.DataFrame | None, importance: dict,
                  physics_params: dict, res: str, importance_target: str | None = None) -> Path:
    L = ["# Model results (auto-generated)\n",
         "Measured by `python scripts/run_v04.py` on the real dataset. Fitted on the training split; hyper-parameters (6-point grid: depth 2/3/4 x squared/absolute error) "
         "and early stopping chosen on validation; the test split was used only for this report. MAE in degC; every model in a row is scored on the same rows (`n`). "
         f"Resolution `{res}`, seed {SEED}.\n",
         "Models: `persistence` = T(t); `physics_newton` / `physics_door` = v0.3 physics; `xgb_direct` = XGBoost-only; `xgb_delta` = XGBoost on y - T(t) (ML residual "
         "without physics, an ablation); `pgrl_newton` / `pgrl_door` = physics base + XGBoost on the residual y - physics (PGRL).\n"]
    for tgt in sorted(results["target"].unique()):
        L.append(f"## Test split, {tgt}\n")
        t = results[(results.target == tgt) & (results.split == "test") & (results.horizon_min.isin([5, 15, 30]))]
        pv = t.pivot_table(index=["slice", "horizon_min"], columns="model", values="MAE").reset_index()
        n = t[t.model == "persistence"].set_index(["slice", "horizon_min"])["n"].reset_index()
        pv = pv.merge(n, on=["slice", "horizon_min"])
        L.append(md_table(pv[["slice", "horizon_min", "n"] + [m for m in MODELS_ORDER if m in pv]]))
    L.append("## Validation split, mean MAE over the five horizons (all rows)\n")
    v = results[(results.split == "val") & (results.slice == "all")].groupby(["target", "model"])["MAE"].mean().unstack("model")
    L.append(md_table(v.reset_index()[["target"] + [m for m in MODELS_ORDER + ["xgb_direct_noevents", "pgrl_newton_noevents", "xgb_direct_norefs"] if m in v]]))
    L.append("## Ablations (test MAE, all rows and disturbance slice)\n")
    a = results[(results.split == "test") & (results.horizon_min.isin([5, 15, 30])) & (results.slice.isin(["all", "disturbance"])) & (results.model.isin(ABLATION_ORDER))]
    pv = a.pivot_table(index=["target", "slice", "horizon_min"], columns="model", values="MAE").reset_index()
    L.append(md_table(pv[["target", "slice", "horizon_min"] + [m for m in ABLATION_ORDER if m in pv]]))
    L.append("`*_noevents` drop the door-state features (physics base without door forcing); `xgb_direct_norefs` drops the reference-sensor features.\n")
    if res_exp is not None and not res_exp.empty:
        L.append("## Input-resolution experiment (common target: 1-min mean at t+h; XGBoost-only, full features)\n")
        e = res_exp[res_exp.horizon_min.isin([5, 15, 30])].pivot_table(index=["target", "split", "horizon_min"], columns="features_resolution",
                                                                      values=["MAE", "MAE_disturbance"]).round(3)
        e.columns = [f"{a}_{b}" for a, b in e.columns]
        L.append(md_table(e.reset_index()))
        mean_val = res_exp[res_exp.split == "val"].groupby("features_resolution")["MAE"].mean()
        L.append("Mean validation MAE over horizons: " + ", ".join(f"`{k}` {v:.4f}" for k, v in mean_val.items()) + ".\n")
    L.append("## Selected hyper-parameters (validation; primary target; all targets in `model_hyperparameters.csv`)\n")
    prim = importance_target if importance_target else hyper["target"].iloc[0]
    h = hyper[hyper.family.isin(["xgb_direct", "pgrl_door"]) & (hyper.target == prim)][["target", "family", "horizon_min", "max_depth", "objective", "best_iteration", "val_MAE_best", "n_train", "n_val"]]
    L.append(md_table(h))
    if importance:
        L.append("## Top-10 features of `pgrl_door` (gain), primary target, 15-min horizon\n")
        L.append(md_table(pd.DataFrame({"feature": list(importance), "gain": list(importance.values())})))
    L.append("Full tables (`model_results.csv`), trained models (`models/`, XGBoost JSON) and figures are regenerated by the script and are not committed.\n")
    path = out_dir / "MODEL_RESULTS.md"
    path.write_text("\n".join(L), encoding="utf-8")
    return path


def _merge_and_report(out_dir: Path, resolution: str, primary: str) -> Path:
    """Rebuild the combined tables and MODEL_RESULTS.md from the per-target parts that exist."""
    parts = out_dir / "parts"
    res_files = sorted(parts.glob("results_*.csv"))
    results = pd.concat([pd.read_csv(f) for f in res_files], ignore_index=True)
    hyper = pd.concat([pd.read_csv(f) for f in sorted(parts.glob("hyper_*.csv"))], ignore_index=True)
    results.to_csv(out_dir / "model_results.csv", index=False)
    hyper.to_csv(out_dir / "model_hyperparameters.csv", index=False)
    meta = {f.stem.replace("meta_", ""): json.loads(f.read_text()) for f in sorted(parts.glob("meta_*.json"))}
    imp = meta.get(primary, {}).get("importance", {})
    pparams = {t: m["physics_params"] for t, m in meta.items()}
    rexp_path = out_dir / "resolution_experiment.csv"
    rexp = pd.read_csv(rexp_path) if rexp_path.is_file() else None
    (out_dir / "run_metadata_v04.json").write_text(json.dumps({"seed": SEED, "resolution": resolution, "physics_params": pparams}, indent=2), encoding="utf-8")
    return write_summary(out_dir, results, hyper, rexp, imp, pparams, resolution, primary)


def main(argv: list[str] | None = None) -> int:
    root = repo_root()
    ap = argparse.ArgumentParser(description="ColdPulse v0.4 models.")
    ap.add_argument("--data-dir", type=Path, default=root / "data" / "raw")
    ap.add_argument("--out-dir", type=Path, default=root / "reports" / "models")
    ap.add_argument("--model-dir", type=Path, default=root / "models")
    ap.add_argument("--resolution", default="1min_mean")
    ap.add_argument("--targets", nargs="+", default=None, help="targets to (re)train; default: all configured targets")
    ap.add_argument("--resolution-experiment", action="store_true", help="run only the input-resolution experiment")
    ap.add_argument("--report-only", action="store_true", help="rebuild MODEL_RESULTS.md from existing parts")
    args = ap.parse_args(argv)
    setup_logging()
    parts = args.out_dir / "parts"
    parts.mkdir(parents=True, exist_ok=True)
    if args.report_only:
        _merge_and_report(args.out_dir, args.resolution, json.loads((root / "configs" / "preprocess.json").read_text())["targets"]["primary"])
        return 0
    ctx = load_context(args.data_dir)
    primary = ctx.pp["targets"]["primary"]
    if args.resolution_experiment:
        res_exp = resolution_experiment(ctx, primary, [r["name"] for r in ctx.pp["resolutions"]])
        res_exp.to_csv(args.out_dir / "resolution_experiment.csv", index=False)
    else:
        for t in args.targets or [t for t, _ in ctx.targets()]:
            out = run_target(ctx, t, args.resolution, args.model_dir)
            out["results"].to_csv(parts / f"results_{t}.csv", index=False)
            out["hyper"].to_csv(parts / f"hyper_{t}.csv", index=False)
            (parts / f"meta_{t}.json").write_text(json.dumps({"physics_params": out["physics_params"], "importance": out["importance"]}, indent=2), encoding="utf-8")
    _merge_and_report(args.out_dir, args.resolution, primary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
