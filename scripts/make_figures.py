"""Paper figures drawn ONLY from the committed result tables: python scripts/make_figures.py

Reads reports/models/MODEL_RESULTS.md and reports/evaluation/EVALUATION_RESULTS.md through the same parser as the app
(coldpulse.app.results); nothing is retrained or recomputed. Writes SVG (text, diff-able) to reports/figures/.
"""
import sys
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from coldpulse.app.results import EVAL_REPORT, MODEL_REPORT, find, load_report, long_test_mae, parse_ci  # noqa: E402
from coldpulse.config import repo_root  # noqa: E402

plt.rcParams.update({"font.size": 9, "svg.hashsalt": "coldpulse", "svg.fonttype": "none"})
STYLE = {  # persistence and physics_newton coincide on SENSOR07, so they get distinct line styles and markers
    "persistence": dict(color="black", ls="-", marker="o"),
    "physics_newton": dict(color="0.55", ls=(0, (4, 3)), marker="x", ms=7),
    "physics_door": dict(color="tab:red", ls="-", marker="s"),
    "xgb_direct": dict(color="tab:purple", ls="-", marker="^"),
    "xgb_delta": dict(color="tab:blue", ls="-", marker="D"),
    "pgrl_newton": dict(color="tab:green", ls=(0, (2, 1.5)), marker="v"),
    "pgrl_door": dict(color="tab:orange", ls="-", marker="P"),
}


def mae_by_horizon(long, out: Path, target="SENSOR07"):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
    for ax, slice_, title in zip(axes, ["all", "disturbance"], ["all test rows", "door-disturbance rows"]):
        sub = long[(long["target"] == target) & (long["slice"] == slice_)]
        n = sub.drop_duplicates("horizon_min").set_index("horizon_min")["n"]
        for model, g in sub.groupby("model", sort=False):
            ax.plot(g["horizon_min"], g["mae"], label=model, lw=1.4, **STYLE.get(model, {}))
        ax.set(title=f"{target}, {title} (n = {int(n.min())}-{int(n.max())})", xlabel="Forecast horizon (min)",
               ylabel="MAE (°C)", xticks=sorted(sub["horizon_min"].unique()))
        ax.grid(alpha=0.3)
    axes[0].legend(fontsize=7, frameon=False)
    fig.text(0.5, -0.02, "persistence and physics_newton differ by at most 0.003 °C, so their lines overlap. "
             "Source: reports/models/MODEL_RESULTS.md (test split).", ha="center", fontsize=7)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)


def bootstrap_forest(tables, out: Path, horizon=15, slice_="all"):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.0), sharex=True)
    for ax, sensor in zip(axes, ["SENSOR07", "SENSOR08"]):
        b = find(tables, sensor)
        b = b[(b["horizon_min"] == horizon) & (b["slice"] == slice_)].reset_index(drop=True)
        for i, row in b.iterrows():
            lo, hi = parse_ci(row["CI95"])
            col = "tab:blue" if hi < 0 or lo > 0 else "0.5"
            ax.plot([lo, hi], [i, i], color=col, lw=2)
            ax.plot(row["mean_diff"], i, "o", color=col)
        ax.axvline(0, color="black", ls="--", lw=0.8)
        ax.set(yticks=range(len(b)), yticklabels=b["comparison"], title=f"{sensor}, {horizon} min, {slice_} rows",
               xlabel="MAE difference, candidate − reference (°C)")
        ax.invert_yaxis()
        ax.grid(axis="x", alpha=0.3)
    fig.text(0.5, -0.04, "95 % paired block-bootstrap intervals (120-min blocks). Blue = interval excludes 0. "
             "Source: reports/evaluation/EVALUATION_RESULTS.md.", ha="center", fontsize=7)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)


def door_phase(tables, out: Path):
    phase = find(tables, "5. Error analysis", 0).set_index("phase")
    models = [c for c in phase.columns if c != "n"]
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    w = 0.8 / len(models)
    for k, m in enumerate(models):
        ax.bar([i + (k - (len(models) - 1) / 2) * w for i in range(len(phase))], phase[m], w, label=m,
               color=STYLE.get(m, {}).get("color"))
    ax.set_xticks(range(len(phase)), [textwrap.fill(str(p), 16) + f"\n(n = {int(n)})" for p, n in phase["n"].items()])
    ax.set(ylabel="MAE (°C)", title="SENSOR07, 15-min forecast error by door phase (test split)")
    ax.legend(fontsize=7, frameon=False)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)


def main(out: Path | None = None) -> int:
    out = Path(out or repo_root() / "reports" / "figures")
    out.mkdir(parents=True, exist_ok=True)
    m, e = load_report(MODEL_REPORT), load_report(EVAL_REPORT)
    mae_by_horizon(long_test_mae(m), out / "paper_mae_by_horizon.svg")
    bootstrap_forest(e, out / "paper_bootstrap_15min.svg")
    door_phase(e, out / "paper_door_phase.svg")
    print("wrote", ", ".join(p.name for p in sorted(out.glob("paper_*.svg"))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
