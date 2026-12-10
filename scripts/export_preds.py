"""Write the per-row v0.4 predictions that run_v05.py reads: python scripts/export_preds.py [SENSOR07 ...]"""
import sys

import pandas as pd

from coldpulse.config import repo_root
from coldpulse.experiments.common import load_context
from coldpulse.models.xgbmodel import FAMILIES, train_family
from coldpulse.physics.run import run_one

ctx = load_context()
out = repo_root() / "reports" / "models" / "parts"
out.mkdir(parents=True, exist_ok=True)
for target in sys.argv[1:] or [t for t, _ in ctx.targets()]:
    phys = run_one(ctx, target, "1min_mean")
    preds = dict(phys["pred"])
    for fam in FAMILIES:
        preds[fam.name] = train_family(phys["df"], list(ctx.pp["horizons_min"]), fam, dict(phys["pred"]), 0)[0]
    flat = pd.concat(preds, axis=1)
    flat.columns = [f"{model}__{col}" for model, col in flat.columns]
    flat.to_csv(out / f"preds_{target}.csv.gz")
    print("wrote", target, flat.shape)
