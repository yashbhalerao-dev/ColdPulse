"""XGBoost training with validation-only model selection (small grid, early stopping, fixed seed)."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb

from coldpulse.physics.fit import PhysicsParams

GRID = [{"max_depth": d, "objective": o} for d in (2, 3, 4) for o in ("reg:squarederror", "reg:absoluteerror")]
BASE_PARAMS = dict(n_estimators=800, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, min_child_weight=10,
                   reg_lambda=1.0, tree_method="hist", n_jobs=1, early_stopping_rounds=40)


@dataclass(frozen=True)
class Family:
    """name; feature set; base ('persistence' | 'physics_newton' | 'physics_door' | None); the model learns y - base."""
    name: str
    features: str = "full"
    base: str | None = None


FAMILIES = (
    Family("xgb_direct", "full", None),                       # XGBoost-only baseline
    Family("xgb_delta", "full", "persistence"),               # ablation: ML residual on a persistence base (no physics)
    Family("pgrl_newton", "full", "physics_newton"),
    Family("pgrl_door", "full", "physics_door"),              # proposed PGRL with door-forced physics base
    Family("xgb_direct_noevents", "no_events", None),
    Family("pgrl_newton_noevents", "no_events", "physics_newton"),
    Family("xgb_direct_norefs", "no_refs", None),
)


def fit_select(Xtr: pd.DataFrame, ytr: np.ndarray, Xva: pd.DataFrame, yva: np.ndarray, seed: int = 0):
    """Try every grid point on TRAIN, early-stop and score on VALIDATION (MAE); return (best model, best params, table)."""
    rows, best = [], None
    for g in GRID:
        m = xgb.XGBRegressor(random_state=seed, **BASE_PARAMS, **g)
        m.fit(Xtr, ytr, eval_set=[(Xva, yva)], verbose=False)
        mae = float(np.abs(m.predict(Xva) - yva).mean())
        rows.append({**g, "best_iteration": int(m.best_iteration), "val_MAE": mae})
        if best is None or mae < best[0]:
            best = (mae, m, g)
    return best[1], best[2], pd.DataFrame(rows)


def train_family(df: pd.DataFrame, horizons: list[int], fam: Family, bases: dict[str, pd.DataFrame], seed: int = 0):
    """Train one model per horizon. Returns (predictions DataFrame pred_{h}m, models dict, selection records).
    The model never sees the test split: fitting uses train rows, selection/early stopping uses validation rows."""
    from coldpulse.models.featuresets import select_features
    cols = select_features(df, fam.features)
    preds, models, records = {}, {}, []
    for h in horizons:
        X = df[cols].copy()
        base = bases[fam.base][f"pred_{h}m"] if fam.base else pd.Series(0.0, index=df.index)
        if fam.base:
            X["base_minus_T"] = base - df["T"]
        y = df[f"y_{h}m"] - base
        ok = y.notna() & X.notna().any(axis=1) & df["T"].notna()
        tr, va = ok & (df["split"] == "train"), ok & (df["split"] == "val")
        model, params, table = fit_select(X[tr], y[tr].to_numpy(), X[va], y[va].to_numpy(), seed)
        resid = pd.Series(np.nan, index=df.index)
        usable = df["T"].notna() & base.notna()
        resid[usable] = model.predict(X[usable])
        preds[f"pred_{h}m"] = base + resid
        models[h] = model
        records.append({"family": fam.name, "horizon_min": h, **params, "best_iteration": int(model.best_iteration),
                        "val_MAE_best": float(table["val_MAE"].min()), "n_train": int(tr.sum()), "n_val": int(va.sum())})
    return pd.DataFrame(preds, index=df.index), models, records


def save_models(models: dict[int, xgb.XGBRegressor], directory: Path, stem: str) -> list[Path]:
    """XGBoost's native JSON format: text, portable and version-stable (also used by the app)."""
    directory.mkdir(parents=True, exist_ok=True)
    out = []
    for h, m in models.items():
        p = directory / f"{stem}_{h}m.json"
        m.save_model(p)
        out.append(p)
    return out


def load_model(path: Path) -> xgb.XGBRegressor:
    m = xgb.XGBRegressor()
    m.load_model(path)
    return m
