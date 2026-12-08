"""Tolerant loaders for the logger CSVs and event tables.

Format as described on the Zenodo record: semicolon-separated columns
date (dd.mm.yyyy), time (HH:MM:SS), temperature, humidity; raw files may contain
repeated header lines. Nothing here assumes sensor placement or file naming:
the sensor id is simply the file name stem.
"""
from __future__ import annotations

import csv
import logging
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

log = logging.getLogger(__name__)

DATE_RE = re.compile(r"^\d{1,2}\.\d{1,2}\.\d{4}$")
NAN_LITERALS = {"", "nan", "NaN", "NAN", "null", "None"}


@dataclass
class LoadStats:
    path: str
    total_lines: int = 0
    header_lines: int = 0
    blank_lines: int = 0
    rows_without_timestamp: int = 0
    malformed_lines: int = 0
    malformed_samples: list[str] = field(default_factory=list)
    rows_loaded: int = 0
    timestamp_unparseable: int = 0
    temperature_unparseable: int = 0
    humidity_unparseable: int = 0

    def as_dict(self) -> dict:
        return asdict(self)


def _to_number(values: list[str]) -> tuple[np.ndarray, int]:
    """Convert strings to float (accepting decimal comma). Returns (array, n_unparseable)."""
    cleaned = [v.strip().replace(",", ".") for v in values]
    arr = pd.to_numeric(pd.Series(cleaned, dtype="object"), errors="coerce").to_numpy(dtype=float)
    unparseable = sum(1 for raw, num in zip(cleaned, arr) if np.isnan(num) and raw not in NAN_LITERALS)
    return arr, unparseable


def read_logger_csv(path: str | Path) -> tuple[pd.DataFrame, LoadStats]:
    """Read one logger file into a DataFrame[timestamp, temperature, humidity] plus load statistics.

    Row order is preserved (not sorted) so that out-of-order timestamps remain detectable.
    """
    path = Path(path)
    stats = LoadStats(path=str(path))
    dates: list[str] = []
    times: list[str] = []
    temps: list[str] = []
    hums: list[str] = []

    with path.open("r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            stats.total_lines += 1
            line = line.strip().lstrip("\ufeff")
            if not line:
                stats.blank_lines += 1
                continue
            parts = [p.strip() for p in line.split(";")]
            if parts[0].lower().startswith("date"):
                stats.header_lines += 1
                continue
            if len(parts) < 4:
                stats.malformed_lines += 1
                if len(stats.malformed_samples) < 5:
                    stats.malformed_samples.append(line[:120])
                continue
            if parts[0] == "" and parts[1] == "":
                stats.rows_without_timestamp += 1
                continue
            if not DATE_RE.match(parts[0]):
                stats.malformed_lines += 1
                if len(stats.malformed_samples) < 5:
                    stats.malformed_samples.append(line[:120])
                continue
            dates.append(parts[0])
            times.append(parts[1])
            temps.append(parts[2])
            hums.append(parts[3])

    ts = pd.to_datetime(pd.Series(dates, dtype="object") + " " + pd.Series(times, dtype="object"),
                        format="%d.%m.%Y %H:%M:%S", errors="coerce")
    stats.timestamp_unparseable = int(ts.isna().sum())
    t_arr, stats.temperature_unparseable = _to_number(temps)
    h_arr, stats.humidity_unparseable = _to_number(hums)
    df = pd.DataFrame({"timestamp": ts, "temperature": t_arr, "humidity": h_arr})
    stats.rows_loaded = len(df)
    log.info("Loaded %s: %d rows (%d header lines, %d malformed)", path.name, len(df),
             stats.header_lines, stats.malformed_lines)
    return df, stats


def discover_logger_files(root: str | Path) -> list[Path]:
    """All CSV files below root, excluding archive junk. Sensor id = file stem."""
    root = Path(root)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root}")
    files = [p for p in root.rglob("*")
             if p.is_file() and p.suffix.lower() == ".csv"          # real files are SENSOR01.CSV (upper case)
             and "__MACOSX" not in p.parts and not p.name.startswith("._")]
    return sorted(files)


def read_table_generic(path: str | Path) -> pd.DataFrame:
    """Read an unknown-schema CSV (separator sniffed). Used for experiment_actions.csv / overview.csv."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")
    with path.open("r", encoding="utf-8-sig", errors="replace") as fh:
        sample = fh.read(8192)
    try:
        sep = csv.Sniffer().sniff(sample, delimiters=";,\t|").delimiter
    except csv.Error:
        sep = ";" if sample.count(";") > sample.count(",") else ","
    return pd.read_csv(path, sep=sep, encoding="utf-8-sig", encoding_errors="replace")
