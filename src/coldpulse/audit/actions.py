"""Generic, schema-agnostic summary of experiment_actions.csv / overview.csv.

The column layout of these files is NOT assumed. We report what is actually there
and try to detect timestamp columns from their names only.
"""
from __future__ import annotations

import pandas as pd

TIME_NAME_HINTS = ("timestamp", "datetime", "date_time", "time", "date")


def _parse_times(s: pd.Series) -> tuple[pd.Series | None, str]:
    """Try ISO-8601 first (unambiguous), then day-first, then month-first. Needs >90% parsed."""
    attempts = (("ISO-8601", dict(format="ISO8601")), ("dayfirst=True", dict(dayfirst=True)),
                ("dayfirst=False", dict(dayfirst=False)))
    for label, kwargs in attempts:
        try:
            parsed = pd.to_datetime(s, errors="coerce", **kwargs)
        except (ValueError, TypeError):
            continue
        if parsed.notna().mean() > 0.9:
            return parsed, label
    return None, ""


def detect_event_timestamps(df: pd.DataFrame) -> tuple[pd.Series | None, str]:
    """Best-effort parse of event times. Returns (series or None, description of how)."""
    lower = {c.lower().strip(): c for c in df.columns}
    if "date" in lower and "time" in lower:
        s = df[lower["date"]].astype(str).str.strip() + " " + df[lower["time"]].astype(str).str.strip()
        parsed, label = _parse_times(s)
        if parsed is not None:
            return parsed, f"combined columns '{lower['date']}' + '{lower['time']}' ({label})"
    for hint in TIME_NAME_HINTS:
        for low, orig in lower.items():
            if hint in low:
                parsed, label = _parse_times(df[orig].astype(str))
                if parsed is not None:
                    return parsed, f"column '{orig}' ({label})"
    return None, "no timestamp column could be parsed from column names"


def summarize_table(df: pd.DataFrame, max_categories: int = 20) -> dict:
    out: dict = {"n_rows": int(len(df)), "columns": [str(c) for c in df.columns],
                 "dtypes": {str(c): str(t) for c, t in df.dtypes.items()},
                 "head": df.head(5).astype(str).to_dict(orient="records"),
                 "categorical_value_counts": {}}
    for col in df.columns:
        n_unique = df[col].nunique(dropna=True)
        if 0 < n_unique <= max_categories:
            out["categorical_value_counts"][str(col)] = {str(k): int(v) for k, v in
                                                          df[col].value_counts(dropna=False).items()}
    ts, how = detect_event_timestamps(df)
    out["timestamp_detection"] = how
    if ts is not None:
        out["timestamp_min"] = str(ts.min())
        out["timestamp_max"] = str(ts.max())
        out["timestamp_unparseable_rows"] = int(ts.isna().sum())
    return out
