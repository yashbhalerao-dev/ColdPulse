"""Causal historical replay: nothing after the replay time is ever used."""
import pandas as pd

COL = "Temperature (C)"


def load_sensor(path) -> pd.Series:
    df = pd.read_csv(path, sep=";")
    t = pd.to_datetime(df["Date"] + " " + df["Time"], format="%d.%m.%Y %H:%M:%S")
    return pd.Series(df[COL].to_numpy(float), index=t).sort_index()


def visible(raw: pd.Series, now) -> pd.Series:
    """1-min right-labelled means up to `now`; bins with < 9 of 12 samples are NaN."""
    bins = raw[raw.index <= now].resample("1min", closed="right", label="right")
    out = bins.mean().where(bins.count() >= 9)
    return out[out.index <= now]


def assess(history: pd.Series, threshold: float, forecast=lambda h: h.iloc[-1]) -> dict:
    """Observed breach and forecast risk are reported separately. Default forecast: persistence."""
    current = history.iloc[-1] if len(history) else float("nan")
    predicted = forecast(history) if pd.notna(current) else float("nan")
    flag = lambda v: None if pd.isna(v) else bool(v > threshold)
    return {"current": current, "forecast": predicted,
            "observed_breach": flag(current), "forecast_risk": flag(predicted)}


def data_status(target: str = "SENSOR07", data_dir=None) -> dict:
    """Which dataset files the replay page needs are missing; `sensor_file` is found case-insensitively."""
    from pathlib import Path

    from coldpulse.config import repo_root

    data_dir = Path(data_dir or repo_root() / "data" / "raw")
    raw_dir = data_dir / "extracted" / "Raw"
    hits = sorted(p for p in raw_dir.glob("*") if p.name.lower() == f"{target.lower()}.csv") if raw_dir.is_dir() else []
    missing = [] if hits else [f"data/raw/extracted/Raw/{target}.CSV"]
    if not (data_dir / "experiment_actions.csv").is_file():
        missing.append("data/raw/experiment_actions.csv")
    return {"sensor_file": hits[0] if hits else None, "missing": missing}
