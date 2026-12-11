"""Descriptive quality checks for logger CSVs. Nothing is imputed, removed or written back."""
import io
import tempfile
import zipfile
from pathlib import Path

import pandas as pd

from coldpulse.data.loader import discover_logger_files, read_logger_csv

MAX_BYTES = 200_000_000


def load_upload(name: str, payload: bytes) -> dict:
    """CSV or ZIP bytes -> {sensor_id: (frame, stats)}. ZIP folder paths are discarded."""
    with tempfile.TemporaryDirectory() as tmp:
        if name.lower().endswith(".zip"):
            with zipfile.ZipFile(io.BytesIO(payload)) as zf:
                members = [m for m in zf.infolist() if m.filename.lower().endswith(".csv")
                           and "__MACOSX" not in m.filename]
                if sum(m.file_size for m in members) > MAX_BYTES:
                    raise ValueError("ZIP is too large when unpacked (limit 200 MB).")
                for m in members:
                    target = Path(tmp) / Path(m.filename).name
                    if target.exists():
                        raise ValueError(f"Duplicate file name in ZIP: {target.name}")
                    target.write_bytes(zf.read(m))
        else:
            (Path(tmp) / Path(name).name).write_bytes(payload)
        return load_folder(tmp)


def load_folder(root) -> dict:
    out = {p.stem: read_logger_csv(p) for p in discover_logger_files(root)}
    out = {k: v for k, v in out.items() if len(v[0])}
    if not out:
        raise ValueError("No logger rows found (expected date;time;temperature;humidity).")
    return out


def summarise(sensors: dict) -> pd.DataFrame:
    rows = []
    for sid, (df, stats) in sensors.items():
        ts = df["timestamp"].dropna().sort_values()
        step = ts.diff().dt.total_seconds().dropna()
        gaps = step[step > 3 * step.median()]
        t = df["temperature"]
        mad = (t - t.median()).abs().median()
        flagged = int(((t - t.median()).abs() > 6 * 1.4826 * mad).sum()) if mad > 0 else 0
        rows.append({"sensor": sid, "rows": len(df), "start": ts.min(), "end": ts.max(),
                     "missing_temp_pct": round(100 * t.isna().mean(), 3),
                     "gaps": len(gaps), "longest_gap_s": float(gaps.max()) if len(gaps) else 0.0,
                     "outlier_flags": flagged, "malformed_lines": stats.malformed_lines,
                     "min_c": t.min(), "max_c": t.max()})
    return pd.DataFrame(rows)


def minute_series(df: pd.DataFrame) -> pd.Series:
    """1-minute means for plotting; empty minutes stay NaN."""
    return df.dropna(subset=["timestamp"]).set_index("timestamp")["temperature"].sort_index().resample("1min").mean()


def event_summary(events: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(count per action, door-open intervals with duration in minutes). Descriptive only."""
    counts = events["action"].value_counts().rename_axis("action").reset_index(name="count")
    doors = events[events["action"].str.lower() == "door opened"][["start", "end"]].reset_index(drop=True)
    doors["open_min"] = (doors["end"] - doors["start"]).dt.total_seconds() / 60
    return counts, doors
