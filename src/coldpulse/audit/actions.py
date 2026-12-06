"""Generic, schema-agnostic summary of experiment_actions.csv / overview.csv.

The column layout of these files is NOT assumed. We report what is actually there
and try to detect timestamp columns from their names only.
"""
from __future__ import annotations

import pandas as pd

TIME_NAME_HINTS = ("timestamp", "datetime", "date_time", "time", "date")


TIME_ONLY_RE = r"^\s*\d{1,2}:\d{2}(:\d{2})?\s*$"


def _parse_times(s: pd.Series) -> tuple[pd.Series | None, str]:
    """Try ISO-8601 first (unambiguous), then day-first, then month-first. Needs >90% parsed.

    Time-only strings (no date) are refused: pandas would silently attach today's date.
    """
    if s.astype(str).str.match(TIME_ONLY_RE).mean() > 0.9:
        return None, ""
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


def _col(df: pd.DataFrame, *, exact: str | None = None, contains: str | None = None) -> str | None:
    for c in df.columns:
        low = str(c).lower().strip()
        if (exact is not None and low == exact) or (contains is not None and contains in low):
            return c
    return None


def load_action_events(df: pd.DataFrame) -> pd.DataFrame | None:
    """Structured events from a table with Date / Action / Start Time / End Time columns
    (the layout observed in experiment_actions.csv). Returns DataFrame[action, start, end]
    or None if the layout is not present. Row order is preserved."""
    date_c, act_c = _col(df, exact="date"), _col(df, exact="action")
    start_c, end_c = _col(df, contains="start"), _col(df, contains="end")
    if None in (date_c, act_c, start_c, end_c):
        return None
    d = df[date_c].astype(str).str.strip()
    start, _ = _parse_times(d + " " + df[start_c].astype(str).str.strip())
    end, _ = _parse_times(d + " " + df[end_c].astype(str).str.strip())
    if start is None or end is None:
        return None
    return pd.DataFrame({"action": df[act_c].astype(str).str.strip(), "start": start, "end": end})


def detect_event_timestamps(df: pd.DataFrame) -> tuple[pd.Series | None, str]:
    """Best-effort parse of event times. Returns (series or None, description of how)."""
    ev = load_action_events(df)
    if ev is not None:
        return ev["start"], "Date + Start Time columns (action-log layout)"
    date_c = _col(df, exact="date")
    time_cols = [c for c in df.columns if "time" in str(c).lower()]
    if date_c is not None and time_cols:
        time_cols.sort(key=lambda c: 0 if "start" in str(c).lower() else 1)
        tc = time_cols[0]
        s = df[date_c].astype(str).str.strip() + " " + df[tc].astype(str).str.strip()
        parsed, label = _parse_times(s)
        if parsed is not None:
            return parsed, f"combined columns '{date_c}' + '{tc}' ({label})"
    for hint in TIME_NAME_HINTS:
        for c in df.columns:
            if hint in str(c).lower():
                parsed, label = _parse_times(df[c].astype(str))
                if parsed is not None:
                    return parsed, f"column '{c}' ({label})"
    return None, "no timestamp column could be parsed from column names"


def event_summary(ev: pd.DataFrame) -> dict:
    """Descriptive statistics of a structured action log (no interpretation)."""
    dur_min = (ev["end"] - ev["start"]).dt.total_seconds() / 60.0
    out: dict = {"first_start": str(ev["start"].min()), "last_end": str(ev["end"].max()),
                 "distinct_days": int(ev["start"].dt.normalize().nunique()),
                 "rows_with_end_before_start": int((ev["end"] < ev["start"]).sum()), "by_action": {}}
    for action, grp in ev.assign(duration_min=dur_min).groupby("action", sort=False):
        d = grp["duration_min"]
        out["by_action"][str(action)] = {"n": int(len(grp)), "duration_min_min": float(d.min()),
                                         "duration_min_median": float(d.median()),
                                         "duration_min_max": float(d.max())}
    return out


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
    ev = load_action_events(df)
    if ev is not None:
        out["events"] = event_summary(ev)
    ts, how = detect_event_timestamps(df)
    out["timestamp_detection"] = how
    if ts is not None:
        out["timestamp_min"] = str(ts.min())
        out["timestamp_max"] = str(ts.max())
        out["timestamp_unparseable_rows"] = int(ts.isna().sum())
    return out
