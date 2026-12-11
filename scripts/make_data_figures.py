"""Paper figures 2-4 from the dataset and exported predictions (SVG, deterministic):
fig2_sensor_coverage  valid 1-min availability per sensor over the experiment, with door-open periods (no layout map: positions are not verified)
fig3_target_timeline  SENSOR07 1-min target with logged door-open periods and missing minutes
fig4_pred_vs_actual   SENSOR07 test interval, 15-min horizon: actual vs persistence and PGRL
Needs the dataset and `python scripts/export_preds.py SENSOR07`. Usage: python scripts/make_data_figures.py [out_dir]"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from coldpulse.app.quality import load_folder, minute_series  # noqa: E402
from coldpulse.config import repo_root  # noqa: E402
from coldpulse.experiments.common import load_context  # noqa: E402
from coldpulse.preprocess.events import door_open_intervals  # noqa: E402

plt.rcParams.update({"font.size": 9, "svg.hashsalt": "coldpulse", "svg.fonttype": "none"})
SAVE = dict(bbox_inches="tight", metadata={"Date": None})
TARGET, H = "SENSOR07", 15


def shade(ax, doors, lo, hi):
    for s, e in doors.itertuples(index=False):
        if e >= lo and s <= hi:
            ax.axvspan(s, e, color="tab:red", alpha=0.25, lw=0)


def main(out: Path | None = None) -> int:
    root = repo_root()
    out = Path(out or root / "reports" / "figures")
    out.mkdir(parents=True, exist_ok=True)
    ctx = load_context()
    doors = door_open_intervals(ctx.events)

    # Figure 2: sensor coverage (valid 1-min means per hour)
    sensors = load_folder(root / "data" / "raw" / "extracted" / "Raw")
    cov = pd.concat({s: minute_series(v[0]).notna().resample("1h").mean() for s, v in sensors.items()}, axis=1).sort_index()
    fig, ax = plt.subplots(figsize=(8, 3.4))
    im = ax.imshow(cov.T.to_numpy(), aspect="auto", cmap="Greys", vmin=0, vmax=1, interpolation="nearest",
                   extent=[0, len(cov), len(cov.columns), 0])
    ax.set_yticks([i + 0.5 for i in range(len(cov.columns))], [c.replace("SENSOR", "S") for c in cov.columns])
    ticks = list(range(0, len(cov), 24))
    ax.set_xticks(ticks, [cov.index[i].strftime("%d %b") for i in ticks])
    fig.colorbar(im, ax=ax, label="share of minutes with a reading (per hour)")
    ax.set_title("Sensor data coverage per hour (white = no data)")
    fig.savefig(out / "paper_fig2_sensor_coverage.svg", **SAVE)
    plt.close(fig)

    # Figure 3: target timeline with doors and missing minutes
    s = minute_series(sensors[TARGET][0])
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.plot(s.index, s.values, lw=0.5, color="tab:blue")
    shade(ax, doors, s.index.min(), s.index.max())
    miss = s[s.isna()]
    ax.plot(miss.index, [s.min()] * len(miss), "|", color="black", ms=4, label=f"missing minutes ({len(miss)})")
    ax.plot([], [], color="tab:red", alpha=0.25, lw=6, label="logged door-open periods")
    ax.set_ylabel("°C, 1-min mean")
    ax.set_title(f"{TARGET} (primary target) with logged door openings")
    ax.legend(loc="upper right", fontsize=8)
    fig.autofmt_xdate()
    fig.savefig(out / "paper_fig3_target_timeline.svg", **SAVE)
    plt.close(fig)

    # Figure 4: predicted vs actual on the test interval, one day with a door opening
    data = ctx.dataset(TARGET, "1min_mean")
    preds = pd.read_csv(root / "reports" / "models" / "parts" / f"preds_{TARGET}.csv.gz", index_col=0, parse_dates=True)
    test = data[data["split"] == "test"]
    frame = pd.DataFrame({"Actual": test[f"y_{H}m"], "Persistence": preds[f"persistence__pred_{H}m"].reindex(test.index),
                          "PGRL (Newton base)": preds[f"pgrl_newton__pred_{H}m"].reindex(test.index)}).dropna()
    fig, ax = plt.subplots(figsize=(8, 3.2))
    for col, st in (("Actual", dict(color="black", lw=1.2)), ("Persistence", dict(color="tab:gray", lw=0.8)),
                    ("PGRL (Newton base)", dict(color="tab:green", lw=0.8))):
        ax.plot(frame.index, frame[col], label=col, **st)
    shade(ax, doors, frame.index.min(), frame.index.max())
    ax.set_ylabel(f"°C, value {H} min after origin")
    ax.set_title(f"{TARGET}, test split, {H}-min horizon (x = forecast origin; red = door open)")
    ax.legend(loc="upper right", fontsize=8, ncol=3)
    fig.autofmt_xdate()
    fig.savefig(out / "paper_fig4_pred_vs_actual.svg", **SAVE)
    plt.close(fig)
    print("wrote 3 figures to", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
