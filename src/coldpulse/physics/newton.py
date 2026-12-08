"""Newton's law of cooling for a thermal mass.

    dTc/dt = (Teq - Tc) / tau + F        (Teq = gain * Tr + offset; F = forcing, degC/min)

For a boundary condition and forcing that are constant over the horizon the exact solution is

    T(t+h) = Teq + (Tc(t) - Teq) * exp(-h / tau) + F * tau * (1 - exp(-h / tau))

(substitute u = T - Teq - F*tau, then du/dt = -u/tau). F = 0 gives the textbook Newton cooling law.
Door-forcing variant: F = q * door_open(t), i.e. a constant heat-input rate q while the door is open, with the door
state at the forecast origin assumed to persist over the horizon (documented assumption; q absorbs the average
effect of doors that close earlier). The closed form is verified against a numerical ODE solver in the tests.

With gain = 1 and offset = 0 this is the textbook form with Teq = Tr (blueprint formula). The affine
boundary (gain, offset) is a documented, calibrated extension: a real sensor does not sit at exactly the
reference temperature, so a static difference between the sensor's equilibrium and the reference sensors
would otherwise be forced into the residual model.

Assumption (documented): Tr is held constant at its value at the forecast origin over the horizon. No future
reference reading is ever used.
"""
from __future__ import annotations

import numpy as np


def newton_forecast(Tc, Tr, horizon_min, tau_min: float, offset_c: float = 0.0, gain: float = 1.0, forcing_c_per_min=0.0):
    """Vectorised exact solution. Tc, Tr: arrays (or scalars) at the origin; horizon_min: scalar or array (>= 0);
    forcing_c_per_min: scalar or array (heat-input rate, degC/min, held constant over the horizon)."""
    if not np.isfinite(tau_min) or tau_min <= 0:
        raise ValueError("tau_min must be a positive finite number")
    h = np.asarray(horizon_min, dtype=float)
    if np.any(h < 0):
        raise ValueError("horizon_min must be >= 0")
    Tc, Tr = np.asarray(Tc, dtype=float), np.asarray(Tr, dtype=float)
    Teq = gain * Tr + offset_c
    decay = np.exp(-h / tau_min)
    return Teq + (Tc - Teq) * decay + np.asarray(forcing_c_per_min, dtype=float) * tau_min * (1.0 - decay)


def implied_tau(Tc, Teq, T_future, horizon_min: float) -> np.ndarray:
    """Time constant implied by one (origin, future) pair: tau = -h / ln((T_future - Teq)/(Tc - Teq)).
    NaN where the ratio is not in (0, 1) (no decay information)."""
    num, den = np.asarray(T_future, float) - Teq, np.asarray(Tc, float) - Teq
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = num / den
        tau = -horizon_min / np.log(ratio)
    return np.where((ratio > 0) & (ratio < 1), tau, np.nan)
