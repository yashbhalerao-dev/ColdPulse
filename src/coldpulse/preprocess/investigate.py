"""Exploratory look at unusual high-temperature periods (kept in the data, never deleted automatically).

Segments are INFERRED from the sensor signal (target minus a fixed-sensor reference exceeds delta_c for a
minimum duration). They are candidates for out-of-room periods of the movable sensors or strong disturbances;
they are not logged relocation events and must not be presented as such.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from coldpulse.preprocess.events import door_open_intervals  # noqa: E402


def deviation_segments(T: pd.Series, ref: pd.Series, delta_c: float, min_duration_min: float, merge_gap_min: float,
                       step_s: int = 60, events: pd.DataFrame | None = None) -> pd.DataFrame:
    flag = ((T - ref) > delta_c).fillna(False).to_numpy()
    idx = T.index
    runs, start = [], None
    for i, f in enumerate(flag):
        if f and start is None:
            start = i
        if not f and start is not None:
            runs.append([start, i - 1])
            start = None
    if start is not None:
        runs.append([start, len(flag) - 1])
    merged: list[list[int]] = []
    gap_steps = merge_gap_min * 60 / step_s
    for a, b in runs:
        if merged and a - merged[-1][1] - 1 <= gap_steps:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    doors = door_open_intervals(events) if events is not None else None
    rows = []
    for a, b in merged:
        s, e = idx[a], idx[b]
        dur = (e - s).total_seconds() / 60 + step_s / 60
        if dur < min_duration_min:
            continue
        seg = slice(a, b + 1)
        row = {"start": s, "end": e, "duration_min": dur, "peak_T": float(T.iloc[seg].max()), "mean_T": float(T.iloc[seg].mean()),
               "mean_ref": float(ref.iloc[seg].mean()), "max_dev": float((T - ref).iloc[seg].max())}
        if doors is not None:
            ov = sum(max((min(e, de) - max(s, ds)).total_seconds(), 0) for ds, de in doors.itertuples(index=False)) / 60
            row["logged_door_open_overlap_min"] = ov
        rows.append(row)
    return pd.DataFrame(rows, columns=["start", "end", "duration_min", "peak_T", "mean_T", "mean_ref", "max_dev",
                                       "logged_door_open_overlap_min"][: 8 if events is not None else 7])


def plot_segments(series: dict[str, pd.Series], segs: dict[str, pd.DataFrame], events: pd.DataFrame | None, out) -> None:
    fig, axes = plt.subplots(len(series), 1, figsize=(14, 3 * len(series)), sharex=True, squeeze=False)
    doors = door_open_intervals(events) if events is not None else None
    for ax, (name, s) in zip(axes[:, 0], series.items()):
        ax.plot(s.index, s.values, lw=0.7)
        for r in segs[name].itertuples():
            ax.axvspan(r.start, r.end, color="orange", alpha=0.3)
        if doors is not None:
            for ds, de in doors.itertuples(index=False):
                ax.axvspan(ds, de, color="red", alpha=0.12, lw=0)
        ax.set_ylabel(f"{name} °C")
        ax.grid(alpha=0.3)
    axes[0, 0].set_title("Orange: data-inferred high-deviation segments (not logged events). Red: logged 'Door opened' rows.", fontsize=10)
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)
