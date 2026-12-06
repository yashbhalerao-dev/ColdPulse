"""Audit figures (matplotlib, headless). Timeline plots use 1-minute medians for readability
only; all audit statistics are computed on full-resolution data."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from coldpulse.audit.metrics import valid_temperature_mask  # noqa: E402

MAX_EVENT_LINES = 300


def _minute_series(df: pd.DataFrame, col: str, cfg: dict) -> pd.Series:
    d = df.loc[valid_temperature_mask(df, cfg), ["timestamp", col]].dropna().drop_duplicates("timestamp")
    return d.set_index("timestamp").sort_index()[col].resample("1min").median()


def _draw_events(ax, events: pd.DataFrame) -> None:
    """Shade 'Door opened' intervals as logged (Start Time -> End Time); mark other actions with lines."""
    for row in events.itertuples(index=False):
        a = str(row.action).lower()
        if "door opened" in a:
            ax.axvspan(row.start, row.end, color="red", alpha=0.18, lw=0)
        elif "door closed" in a:
            continue
        elif "product" in a:
            ax.axvline(row.start, color="green", alpha=0.5, lw=0.8, ls="--")
        else:
            ax.axvline(row.start, color="black", alpha=0.6, lw=0.8)


def plot_timelines(data: dict[str, pd.DataFrame], cfg: dict, out_path: Path, source: str,
                   events: pd.DataFrame | None = None) -> Path:
    n = len(data)
    fig, axes = plt.subplots(n, 1, figsize=(14, max(2.2 * n, 3)), sharex=True, squeeze=False)
    for ax, (sensor, df) in zip(axes[:, 0], data.items()):
        s = _minute_series(df, "temperature", cfg)
        ax.plot(s.index, s.values, lw=0.7)
        ax.set_ylabel(f"{sensor}\n°C", fontsize=8)
        ax.grid(alpha=0.3)
        if events is not None and 0 < len(events) <= MAX_EVENT_LINES:
            _draw_events(ax, events)
    title = f"Temperature per logger ({source}; 1-min medians)"
    if events is not None and len(events):
        title += " — red: 'Door opened' rows (as logged), green dashed: Products in/out, black: Begin/End"
    axes[0, 0].set_title(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(out_path, dpi=130)
    plt.close(fig)
    return out_path


def plot_availability(data: dict[str, pd.DataFrame], cfg: dict, out_path: Path, source: str) -> Path:
    nominal = cfg["nominal_sampling_s"]
    all_ts = pd.concat([df["timestamp"].dropna() for df in data.values()])
    span_s = max((all_ts.max() - all_ts.min()).total_seconds(), 1.0)
    bin_s = int(max(600, round(span_s / 300 / 600) * 600))
    rows = {}
    for sensor, df in data.items():
        d = df.loc[valid_temperature_mask(df, cfg), "timestamp"].drop_duplicates()
        counts = pd.Series(1, index=d).sort_index().resample(f"{bin_s}s").sum()
        rows[sensor] = (counts / (bin_s / nominal)).clip(upper=1.0)
    mat = pd.DataFrame(rows).T
    fig, ax = plt.subplots(figsize=(14, max(0.5 * len(mat) + 1.5, 3)))
    im = ax.imshow(mat.fillna(0).values, aspect="auto", cmap="viridis", vmin=0, vmax=1,
                   extent=[0, mat.shape[1], len(mat), 0])
    ax.set_yticks(np.arange(len(mat)) + 0.5)
    ax.set_yticklabels(mat.index, fontsize=8)
    ticks = np.linspace(0, mat.shape[1] - 1, 6).astype(int)
    ax.set_xticks(ticks + 0.5)
    ax.set_xticklabels([mat.columns[i].strftime("%d.%m %H:%M") for i in ticks], fontsize=8)
    ax.set_title(f"Valid-temperature availability per logger ({source}; bin = {bin_s} s; 1 = every nominal sample present)",
                 fontsize=10)
    fig.colorbar(im, ax=ax, fraction=0.02)
    fig.tight_layout()
    fig.savefig(out_path, dpi=130)
    plt.close(fig)
    return out_path


def plot_interval_hist(data: dict[str, pd.DataFrame], cfg: dict, out_path: Path, source: str) -> Path:
    diffs = []
    for df in data.values():
        t = df["timestamp"].dropna().drop_duplicates().sort_values()
        diffs.append(t.diff().dt.total_seconds().dropna())
    d = pd.concat(diffs) if diffs else pd.Series(dtype=float)
    fig, ax = plt.subplots(figsize=(8, 4))
    if len(d):
        ax.hist(d.clip(upper=60), bins=np.arange(0, 61, 1), log=True)
    ax.axvline(cfg["nominal_sampling_s"], color="red", ls="--", label="nominal (per dataset record)")
    ax.set_xlabel("Interval between consecutive samples (s; clipped at 60)")
    ax.set_ylabel("Count (log)")
    ax.set_title(f"Sampling interval distribution ({source}, all loggers)", fontsize=10)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=130)
    plt.close(fig)
    return out_path
