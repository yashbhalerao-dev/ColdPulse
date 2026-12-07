"""Raw observations -> regular, right-labelled grids.

Rules (see docs/TECHNICAL_DECISIONS.md):
* Only genuinely observed readings are used. Nothing is interpolated or imputed.
* The value labelled t aggregates readings in the half-open window (t - step, t]. It therefore
  uses no reading later than t and can be used at forecast origin t without look-ahead.
* A bin with too few readings (min_bin_coverage) becomes NaN ("not observed").
"""
from __future__ import annotations

import logging
import math
from pathlib import Path

import numpy as np
import pandas as pd

from coldpulse.audit.metrics import valid_temperature_mask
from coldpulse.data.loader import discover_logger_files, read_logger_csv

log = logging.getLogger(__name__)
SOURCE_DIRS = {"raw": "Raw", "preprocessed": "Preprocessed"}


def sensor_id(stem: str) -> str:
    return stem[: -len("_preprocessed")] if stem.endswith("_preprocessed") else stem


def find_source_dir(data_dir: Path, source: str) -> Path:
    base = Path(data_dir) / "extracted"
    want = SOURCE_DIRS[source].lower()
    if base.is_dir():
        for p in base.iterdir():
            if p.is_dir() and p.name.lower() == want:
                return p
    raise FileNotFoundError(f"No extracted '{SOURCE_DIRS[source]}' folder under {base}. Run scripts/download_dataset.py")


def load_sensor_frames(data_dir: Path, source: str = "raw", sensors: list[str] | None = None) -> dict[str, pd.DataFrame]:
    out: dict[str, pd.DataFrame] = {}
    for f in discover_logger_files(find_source_dir(data_dir, source)):
        sid = sensor_id(f.stem)
        if sensors and sid not in sensors:
            continue
        out[sid], _ = read_logger_csv(f)
    return out


def clean_observations(df: pd.DataFrame, audit_cfg: dict) -> pd.DataFrame:
    """Valid temperature readings only (finite, inside the DHT22 range), duplicates dropped, time-sorted.
    Humidity outside its physical range is set to NaN (temperature kept)."""
    valid = valid_temperature_mask(df, audit_cfg)
    obs = df.loc[valid, ["timestamp", "temperature", "humidity"]].copy()
    lo, hi = audit_cfg["physical_range"]["humidity_pct"]
    obs.loc[~obs["humidity"].between(lo, hi), "humidity"] = np.nan
    obs = obs.drop_duplicates("timestamp", keep="first").sort_values("timestamp").reset_index(drop=True)
    return obs


def resample_observations(obs: pd.DataFrame, step_s: int, agg: str = "mean", min_coverage: float = 0.75,
                          nominal_s: int = 5) -> pd.DataFrame:
    """Aggregate observations into right-labelled bins (t-step, t]. Columns: temperature, humidity, n_obs."""
    if agg not in ("mean", "median", "last"):
        raise ValueError(f"Unknown aggregation '{agg}'")
    s = obs.set_index("timestamp").sort_index()
    r = s.resample(f"{step_s}s", closed="right", label="right")
    count = r["temperature"].count()
    fn = {"mean": "mean", "median": "median", "last": "last"}[agg]
    T = getattr(r["temperature"], fn)()
    H = getattr(r["humidity"], fn)()
    need = max(1, math.ceil(min_coverage * step_s / nominal_s))
    ok = count >= need
    return pd.DataFrame({"temperature": T.where(ok), "humidity": H.where(ok), "n_obs": count.astype(int)})


def common_window(frames: dict[str, pd.DataFrame], step_s: int) -> dict[str, pd.DataFrame]:
    """Restrict all sensors to the interval in which every one of them has data, on one shared grid."""
    starts = [f["temperature"].first_valid_index() for f in frames.values()]
    ends = [f["temperature"].last_valid_index() for f in frames.values()]
    if any(x is None for x in starts):
        raise ValueError("A sensor has no valid observations")
    start, end = max(starts), min(ends)
    grid = pd.date_range(start, end, freq=f"{step_s}s")
    return {k: v.reindex(grid) for k, v in frames.items()}
