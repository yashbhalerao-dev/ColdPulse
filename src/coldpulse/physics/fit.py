"""Estimate the thermal time constant (and optional boundary calibration) on TRAINING data only."""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from coldpulse.physics.newton import implied_tau, newton_forecast

VARIANTS = ("tau", "tau_offset", "tau_affine")
DOOR_VARIANT = "tau_door"            # tau + offset + door-open forcing; needs the door_open column


@dataclass
class PhysicsParams:
    variant: str
    tr_col: str
    tau_min: float
    offset_c: float = 0.0
    gain: float = 1.0
    forcing_c_per_min: float = 0.0
    n_train_rows: int = 0
    train_rmse: float = float("nan")
    train_first: str = ""
    train_last: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


def _unpack(theta: np.ndarray, variant: str) -> tuple[float, float, float, float]:
    """-> (tau, offset, gain, forcing)"""
    tau = float(np.exp(theta[0]))
    if variant == "tau":
        return tau, 0.0, 1.0, 0.0
    if variant == "tau_offset":
        return tau, float(theta[1]), 1.0, 0.0
    if variant == DOOR_VARIANT:
        return tau, float(theta[1]), 1.0, float(theta[2])  # theta = [log tau, offset, q]
    return tau, float(theta[2]), float(theta[1]), 0.0      # tau_affine: theta = [log tau, gain, offset]


def fit_physics(train: pd.DataFrame, horizons_min: list[int], tr_col: str, variant: str = "tau_offset",
                tau_bounds_min: tuple[float, float] = (0.5, 5000.0)) -> PhysicsParams:
    """Least-squares fit of (tau[, offset][, gain]) over all horizons jointly. `train` must contain only training rows."""
    if variant not in VARIANTS + (DOOR_VARIANT,):
        raise ValueError(f"variant must be one of {VARIANTS + (DOOR_VARIANT,)}")
    cols = ["T", tr_col] + [f"y_{h}m" for h in horizons_min] + (["door_open"] if variant == DOOR_VARIANT else [])
    d = train[cols].dropna()
    if len(d) < 50:
        raise ValueError(f"Too few complete training rows ({len(d)}) to fit physics parameters")
    T, Tr = d["T"].to_numpy(), d[tr_col].to_numpy()
    Y = [d[f"y_{h}m"].to_numpy() for h in horizons_min]
    D = d["door_open"].to_numpy() if variant == DOOR_VARIANT else 0.0

    def resid(theta):
        tau, off, gain, q = _unpack(theta, variant)
        return np.concatenate([newton_forecast(T, Tr, h, tau, off, gain, q * D) - y for h, y in zip(horizons_min, Y)])

    x0 = {"tau": [np.log(30.0)], "tau_offset": [np.log(30.0), float(np.median(Y[0] - Tr))],
          "tau_affine": [np.log(30.0), 1.0, 0.0], DOOR_VARIANT: [np.log(30.0), float(np.median(Y[0] - Tr)), 0.05]}[variant]
    extra_lo = {"tau": [], "tau_offset": [-20.0], "tau_affine": [0.0, -50.0], DOOR_VARIANT: [-20.0, -1.0]}[variant]
    extra_hi = {"tau": [], "tau_offset": [20.0], "tau_affine": [3.0, 50.0], DOOR_VARIANT: [20.0, 2.0]}[variant]
    lo, hi = [np.log(tau_bounds_min[0])] + extra_lo, [np.log(tau_bounds_min[1])] + extra_hi
    sol = least_squares(resid, x0, bounds=(lo, hi), method="trf")
    tau, off, gain, q = _unpack(sol.x, variant)
    r = resid(sol.x)
    return PhysicsParams(variant, tr_col, tau, off, gain, q, len(d), float(np.sqrt(np.mean(r ** 2))),
                         str(d.index.min()), str(d.index.max()))


def predict_physics(df: pd.DataFrame, params: PhysicsParams, horizons_min: list[int]) -> pd.DataFrame:
    forcing = params.forcing_c_per_min * df["door_open"].to_numpy() if params.variant == DOOR_VARIANT else 0.0
    out = {f"pred_{h}m": newton_forecast(df["T"].to_numpy(), df[params.tr_col].to_numpy(), h, params.tau_min,
                                         params.offset_c, params.gain, forcing) for h in horizons_min}
    return pd.DataFrame(out, index=df.index)


def tau_by_horizon(train: pd.DataFrame, params: PhysicsParams, horizons_min: list[int]) -> pd.DataFrame:
    """Diagnostic: how consistent is a single exponential across horizons? (median implied tau per horizon,
    holding the fitted boundary). Large spread means the first-order assumption is weak."""
    rows = []
    for h in horizons_min:
        d = train[["T", params.tr_col, f"y_{h}m"]].dropna()
        teq = params.gain * d[params.tr_col].to_numpy() + params.offset_c
        tau = implied_tau(d["T"].to_numpy(), teq, d[f"y_{h}m"].to_numpy(), h)
        good = tau[np.isfinite(tau)]
        rows.append({"horizon_min": h, "n_pairs": len(d), "n_decaying": len(good),
                     "median_implied_tau_min": float(np.median(good)) if len(good) else np.nan})
    return pd.DataFrame(rows)
