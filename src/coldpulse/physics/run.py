"""v0.3: fit the Newton's-cooling baseline on the training split, select its variant on validation,
report persistence vs. physics on validation and test.

    python scripts/run_v03.py [--resolutions 1min_mean ...]
"""
from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from coldpulse.audit.report import md_table  # noqa: E402
from coldpulse.config import repo_root, setup_logging  # noqa: E402
from coldpulse.evaluation.metrics import evaluate_predictions  # noqa: E402
from coldpulse.experiments.common import Context, load_context  # noqa: E402
from coldpulse.physics.fit import DOOR_VARIANT, VARIANTS, fit_physics, predict_physics, tau_by_horizon  # noqa: E402
from coldpulse.preprocess.events import door_open_intervals  # noqa: E402

log = logging.getLogger(__name__)


def persistence(df: pd.DataFrame, horizons: list[int]) -> pd.DataFrame:
    return pd.DataFrame({f"pred_{h}m": df["T"] for h in horizons})


def run_one(ctx: Context, target: str, res_name: str) -> dict:
    """Fit every candidate on TRAIN, choose per model family on VALIDATION (test is never used for selection)."""
    df = ctx.dataset(target, res_name)
    hz = list(ctx.pp["horizons_min"])
    train = df[df["split"] == "train"]
    tr_cols = [c for c in df.columns if c.startswith("R_")]
    pers = persistence(df, hz)
    cand_rows, fitted = [], {}
    for tr in tr_cols:
        for v in VARIANTS + (DOOR_VARIANT,):
            p = fit_physics(train, hz, tr, v)
            fitted[(tr, v)] = p
            pred = predict_physics(df, p, hz)
            ev = evaluate_predictions(df, {"persistence": pers, "physics": pred}, hz, splits=("val",), slices=("all",))
            cand_rows.append({"target": target, "resolution": res_name, "tr_col": tr, "variant": v, "tau_min": p.tau_min,
                              "offset_c": p.offset_c, "gain": p.gain, "forcing_c_per_min": p.forcing_c_per_min,
                              "train_rmse": p.train_rmse, "val_mean_MAE": ev[ev.model == "physics"]["MAE"].mean(),
                              "val_mean_MAE_persistence": ev[ev.model == "persistence"]["MAE"].mean()})
    cands = pd.DataFrame(cand_rows)
    is_door = cands["variant"] == DOOR_VARIANT
    best_plain = cands[~is_door].sort_values("val_mean_MAE").iloc[0]
    best_door = cands[is_door].sort_values("val_mean_MAE").iloc[0]
    p_plain = fitted[(best_plain["tr_col"], best_plain["variant"])]
    p_door = fitted[(best_door["tr_col"], best_door["variant"])]
    preds = {"persistence": pers, "physics_newton": predict_physics(df, p_plain, hz), "physics_door": predict_physics(df, p_door, hz)}
    results = evaluate_predictions(df, preds, hz)
    results.insert(0, "resolution", res_name); results.insert(0, "target", target)
    tau_h = pd.concat([tau_by_horizon(train, p_plain, hz).assign(model="physics_newton"),
                       tau_by_horizon(train, p_door, hz).assign(model="physics_door")])
    tau_h.insert(0, "resolution", res_name); tau_h.insert(0, "target", target)
    return {"cands": cands, "params": {"physics_newton": p_plain, "physics_door": p_door}, "results": results,
            "tau_h": tau_h, "df": df, "pred": preds}


def figures(out: dict, ctx: Context, fig_dir: Path, target: str, res_name: str) -> None:
    fig_dir.mkdir(parents=True, exist_ok=True)
    res = out["results"]
    t = res[(res.split == "test") & (res.slice == "all")]
    fig, ax = plt.subplots(figsize=(7, 3.6))
    for i, m in enumerate(["persistence", "physics_newton", "physics_door"]):
        d = t[t.model == m]
        ax.bar(d["horizon_min"] + (i - 1) * 1.6, d["MAE"], width=1.6, label=m)
    ax.set_xlabel("Horizon (min)"); ax.set_ylabel("Test MAE (°C)"); ax.set_title(f"{target} {res_name}: test MAE by horizon")
    ax.legend(); fig.tight_layout(); fig.savefig(fig_dir / f"physics_mae_{target}_{res_name}.svg"); plt.close(fig)
    df, pred = out["df"], out["pred"]
    te = df[df["split"] == "test"]
    first = te.index[0]
    win = te[(te.index >= first) & (te.index < first + pd.Timedelta(hours=30))]
    h = 15
    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.plot(win.index, win[f"y_{h}m"], lw=0.8, label=f"actual T(t+{h} min)")
    ax.plot(win.index, win["T"], lw=0.6, alpha=0.7, label="persistence = T(t)")
    ax.plot(win.index, pred["physics_door"].loc[win.index, f"pred_{h}m"], lw=0.8, label="physics_door forecast")
    for s, e in door_open_intervals(ctx.events).itertuples(index=False):
        if e >= win.index[0] and s <= win.index[-1]:
            ax.axvspan(s, e, color="red", alpha=0.15, lw=0)
    ax.set_title(f"{target} {res_name}: first 30 h of the test split, forecasts for t+{h} min (red = logged door-open rows)", fontsize=9)
    ax.set_ylabel("°C"); ax.legend(fontsize=8); fig.tight_layout()
    fig.savefig(fig_dir / f"physics_timeseries_{target}_{res_name}.svg"); plt.close(fig)


def write_summary(out_dir: Path, resolutions: list[str], main_res: str = "1min_mean") -> Path:
    """Generated markdown with the measured numbers (docs/PHYSICS_MODEL_REPORT.md interprets them)."""
    r = pd.read_csv(out_dir / "physics_results.csv")
    params = json.loads((out_dir / "physics_params.json").read_text())
    L = ["# Physics baseline results (auto-generated)\n",
         "Measured by `python scripts/run_v03.py`. Parameters fitted on the training split; model variants chosen on validation; "
         "the test split was never used for any choice. MAE in degC; `n` = scored rows (identical for all models). "
         "Results at different resolutions use different targets and are **not comparable with each other**; "
         f"the detailed tables below use `{main_res}`.\n", f"## Test split, `{main_res}`\n"]
    for tgt in sorted(r["target"].unique()):
        t = r[(r.target == tgt) & (r.resolution == main_res) & (r.split == "test") & (r.horizon_min.isin([5, 15, 30]))]
        if t.empty:
            continue
        pv = t.pivot_table(index=["slice", "horizon_min"], columns="model", values="MAE").reset_index()
        n = t[t.model == "persistence"].set_index(["slice", "horizon_min"])["n"].reset_index()
        pv = pv.merge(n, on=["slice", "horizon_min"])
        L.append(f"### {tgt}\n")
        L.append(md_table(pv[["slice", "horizon_min", "n", "persistence", "physics_newton", "physics_door"]]))
    L.append("## Robustness across resolutions (test MAE, horizon 15 min; each resolution has its own target)\n")
    t = r[(r.split == "test") & (r.horizon_min == 15) & (r.slice.isin(["all", "disturbance"]))]
    pv = t.pivot_table(index=["target", "resolution", "slice"], columns="model", values="MAE").reset_index()
    L.append(md_table(pv[["target", "resolution", "slice", "persistence", "physics_newton", "physics_door"]]))
    L.append(f"## Fitted parameters (training split only, `{main_res}`)\n")
    rows = []
    for k, v in params.items():
        tgt, res = k.split("|")
        if res != main_res:
            continue
        for name, d in v.items():
            rows.append({"target": tgt, "model": name, "variant": d["variant"], "reference": d["tr_col"],
                         "tau_min": d["tau_min"], "offset_c": d["offset_c"], "gain": d["gain"],
                         "forcing_c_per_min": d["forcing_c_per_min"], "train_rmse": d["train_rmse"], "n_train_rows": d["n_train_rows"]})
    L.append(md_table(pd.DataFrame(rows)))
    L.append("A fitted tau at the upper bound (5000 min) means the data prefer no relaxation at all (the model collapses to persistence).\n")
    tau = pd.read_csv(out_dir / "physics_tau_by_horizon.csv")
    tau = tau[tau.resolution == main_res].pivot_table(index=["target", "model"], columns="horizon_min", values="median_implied_tau_min").reset_index()
    L.append("## Consistency check: median implied time constant per horizon (min, training split)\n")
    L.append(md_table(tau))
    L.append("If a single first-order exponential were exact, the values in a row would be equal. Strong spread = weak first-order assumption.\n")
    L.append("Figures (`physics_*.svg`) and the full tables (`physics_results.csv`, `physics_candidates_validation.csv`) "
             "are written to this folder by the script and are not committed. All parameters for all resolutions are in `physics_params.json`.\n")
    path = out_dir / "PHYSICS_RESULTS.md"
    path.write_text("\n".join(L), encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    root = repo_root()
    ap = argparse.ArgumentParser(description="ColdPulse v0.3 physics baseline.")
    ap.add_argument("--data-dir", type=Path, default=root / "data" / "raw")
    ap.add_argument("--out-dir", type=Path, default=root / "reports" / "physics")
    ap.add_argument("--resolutions", nargs="+", default=None)
    args = ap.parse_args(argv)
    setup_logging()
    ctx = load_context(args.data_dir)
    resolutions = args.resolutions or [r["name"] for r in ctx.pp["resolutions"]]
    args.out_dir.mkdir(parents=True, exist_ok=True)
    allc, allr, allt, params = [], [], [], {}
    for target, role in ctx.targets():
        for res in resolutions:
            out = run_one(ctx, target, res)
            allc.append(out["cands"]); allr.append(out["results"]); allt.append(out["tau_h"])
            params[f"{target}|{res}"] = {k: v.as_dict() for k, v in out["params"].items()}
            log.info("%s %s -> newton %s | door %s", target, res, out["params"]["physics_newton"], out["params"]["physics_door"])
            if res == "1min_mean":
                figures(out, ctx, args.out_dir, target, res)
    pd.concat(allc).to_csv(args.out_dir / "physics_candidates_validation.csv", index=False)
    pd.concat(allr).to_csv(args.out_dir / "physics_results.csv", index=False)
    pd.concat(allt).to_csv(args.out_dir / "physics_tau_by_horizon.csv", index=False)
    (args.out_dir / "physics_params.json").write_text(json.dumps(params, indent=2), encoding="utf-8")
    write_summary(args.out_dir, resolutions)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
