"""Named input-feature sets (for ablations). Targets, labels and the split column are never inputs."""
from __future__ import annotations

import pandas as pd

from coldpulse.preprocess.events import EVENT_FEATURES
from coldpulse.preprocess.features import feature_columns

KINDS = ("full", "no_events", "no_refs")


def select_features(df: pd.DataFrame, kind: str = "full") -> list[str]:
    cols = feature_columns(df)
    if kind == "full":
        return cols
    if kind == "no_events":
        return [c for c in cols if c not in EVENT_FEATURES]
    if kind == "no_refs":
        return [c for c in cols if not (c.startswith("R_") or c == "T_minus_Rmed" or c.startswith("dRmed_"))]
    raise ValueError(f"unknown feature set '{kind}', expected one of {KINDS}")
