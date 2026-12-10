"""Serve the v0.4 model families to the replay app (fit on train, chosen on validation only)."""
import numpy as np

from coldpulse.experiments.common import load_context
from coldpulse.models.xgbmodel import FAMILIES, train_family
from coldpulse.physics.run import run_one

CANDIDATES = ("xgb_direct", "xgb_delta", "pgrl_newton", "pgrl_door")


def build(target="SENSOR07", data_dir=None) -> dict:
    ctx = load_context(data_dir)
    phys = run_one(ctx, target, "1min_mean")
    horizons = list(ctx.pp["horizons_min"])
    fits = []
    for fam in (f for f in FAMILIES if f.name in CANDIDATES):
        pred, _, records = train_family(phys["df"], horizons, fam, phys["pred"])
        fits.append((float(np.mean([r["val_MAE_best"] for r in records])), fam.name, pred))
    score, name, pred = min(fits, key=lambda f: f[0])
    return {"name": name, "val_mae": score, "pred": pred, "split": phys["df"]["split"], "horizons": horizons}


def predict(bundle: dict, now, horizon: int):
    """(forecast made at origin `now`, split of that origin); (nan, None) if there is no such origin."""
    if now not in bundle["pred"].index:
        return float("nan"), None
    return float(bundle["pred"].at[now, f"pred_{horizon}m"]), bundle["split"].at[now]
