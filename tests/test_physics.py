"""Physics unit tests use analytic solutions and synthetic data generated FROM the model (to test recovery only)."""
import numpy as np
import pandas as pd
import pytest

from coldpulse.evaluation.metrics import evaluate_predictions, point_metrics
from coldpulse.physics.fit import fit_physics, predict_physics, tau_by_horizon
from coldpulse.physics.newton import implied_tau, newton_forecast


def test_newton_analytic_values():
    # Tc=10, Tr=4, tau=10 min: after 10 min the gap shrinks to 1/e
    assert newton_forecast(10.0, 4.0, 10, 10.0) == pytest.approx(4 + 6 * np.exp(-1))
    assert newton_forecast(10.0, 4.0, 0, 10.0) == pytest.approx(10.0)          # h = 0 -> unchanged
    assert newton_forecast(10.0, 4.0, 1e6, 10.0) == pytest.approx(4.0)         # h -> inf -> equilibrium
    assert newton_forecast(4.0, 4.0, 15, 7.0) == pytest.approx(4.0)            # at equilibrium stays there


def test_newton_semigroup_property():
    """Forecasting 10 min and then 20 more min equals forecasting 30 min directly (constant boundary)."""
    a = newton_forecast(12.0, 5.0, 10, 17.0)
    b = newton_forecast(a, 5.0, 20, 17.0)
    assert b == pytest.approx(newton_forecast(12.0, 5.0, 30, 17.0))


def test_newton_monotone_approach_and_affine_boundary():
    h = np.arange(0, 60, 5)
    path = newton_forecast(12.0, 6.0, h, 20.0)
    assert np.all(np.diff(path) < 0) and path[-1] > 6.0
    assert newton_forecast(9.0, 6.0, 1e6, 20.0, offset_c=1.5, gain=1.0) == pytest.approx(7.5)
    assert newton_forecast(9.0, 6.0, 1e6, 20.0, offset_c=0.0, gain=1.2) == pytest.approx(7.2)


def test_newton_rejects_invalid_inputs():
    with pytest.raises(ValueError):
        newton_forecast(1.0, 1.0, 5, 0.0)
    with pytest.raises(ValueError):
        newton_forecast(1.0, 1.0, -5, 10.0)
    with pytest.raises(ValueError):
        newton_forecast(1.0, 1.0, 5, float("nan"))


def test_implied_tau_inverts_the_forecast():
    f = newton_forecast(11.0, 5.0, 15, 23.0)
    assert implied_tau(11.0, 5.0, f, 15) == pytest.approx(23.0)
    assert np.isnan(implied_tau(11.0, 5.0, 12.0, 15))                          # moved away from equilibrium: no decay info


def _synthetic(tau=25.0, off=0.8, n=3000, seed=0, noise=0.0):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2024-09-02", periods=n, freq="1min")
    Tr = 6 + 2 * np.sin(np.arange(n) / 90) + rng.normal(0, 0.05, n)
    T = Tr + off + 3 * np.sin(np.arange(n) / 37 + 1) + rng.normal(0, 0.3, n)   # displaced from equilibrium
    df = pd.DataFrame({"T": T, "R_med": Tr}, index=idx)
    for h in (5, 10, 15, 20, 30):
        df[f"y_{h}m"] = newton_forecast(T, Tr, h, tau, off) + rng.normal(0, noise, n)
    return df


def test_fit_recovers_known_tau_and_offset_without_noise():
    p = fit_physics(_synthetic(), [5, 10, 15, 20, 30], "R_med", "tau_offset")
    assert p.tau_min == pytest.approx(25.0, rel=1e-3) and p.offset_c == pytest.approx(0.8, abs=1e-3) and p.train_rmse < 1e-6


def test_fit_with_noise_is_close_and_affine_runs():
    df = _synthetic(noise=0.15)
    p = fit_physics(df, [5, 10, 15, 20, 30], "R_med", "tau_offset")
    assert 22 < p.tau_min < 28 and abs(p.offset_c - 0.8) < 0.1
    q = fit_physics(df, [5, 10, 15, 20, 30], "R_med", "tau_affine")
    assert q.gain == pytest.approx(1.0, abs=0.05)


def test_fit_rejects_tiny_training_set_and_bad_variant():
    with pytest.raises(ValueError):
        fit_physics(_synthetic(n=30), [5], "R_med")
    with pytest.raises(ValueError):
        fit_physics(_synthetic(), [5], "R_med", "bogus")


def test_fit_uses_only_rows_given_and_predict_shape():
    df = _synthetic()
    p = fit_physics(df.iloc[:2000], [5, 10], "R_med", "tau")
    assert p.n_train_rows <= 2000 and p.train_last <= str(df.index[1999])   # nothing after the given rows was used
    pred = predict_physics(df.iloc[2000:], p, [5, 10])
    assert list(pred.columns) == ["pred_5m", "pred_10m"] and len(pred) == 1000


def test_tau_by_horizon_is_consistent_for_exact_exponential():
    df = _synthetic()
    p = fit_physics(df, [5, 10, 15, 20, 30], "R_med", "tau_offset")
    t = tau_by_horizon(df, p, [5, 10, 15, 20, 30])
    assert np.allclose(t["median_implied_tau_min"], 25.0, rtol=1e-2)


# ---------- metrics ----------
def test_point_metrics_hand_computed():
    m = point_metrics([1.0, 2.0, 3.0], [1.0, 3.0, 5.0])
    assert m["MAE"] == pytest.approx(1.0) and m["RMSE"] == pytest.approx(np.sqrt(5 / 3)) and m["bias"] == pytest.approx(1.0)
    assert m["R2"] == pytest.approx(1 - 5 / 2)
    assert np.isnan(point_metrics([2.0, 2.0], [2.0, 3.0])["R2"]) and point_metrics([], [])["n"] == 0


def test_evaluate_uses_identical_rows_for_all_models_and_skill():
    idx = pd.date_range("2024-09-02", periods=6, freq="1min")
    df = pd.DataFrame({"T": 1.0, "y_5m": [1, 2, 3, 4, 5, 6.0], "split": ["test"] * 6,
                       "lbl_disturbance": [True, True, False, False, False, False]}, index=idx)
    pers = pd.DataFrame({"pred_5m": [1.0] * 6}, index=idx)
    other = pd.DataFrame({"pred_5m": [1, 2, 3, np.nan, 5, 6.0]}, index=idx)      # one missing prediction
    out = evaluate_predictions(df, {"persistence": pers, "m": other}, [5], splits=("test",))
    a = out[(out.slice == "all")].set_index("model")
    assert a.loc["m", "n"] == a.loc["persistence", "n"] == 5                       # same rows for both
    assert a.loc["m", "MAE"] == 0 and a.loc["m", "MAE_skill_vs_persistence"] == pytest.approx(1.0)
    assert out[out.slice == "disturbance"].set_index("model").loc["persistence", "n"] == 2


# ---------- forcing term: closed form vs numerical ODE ----------
def test_forced_closed_form_matches_numerical_ode():
    from scipy.integrate import solve_ivp
    Tc0, Tr, tau, off, F = 8.0, 6.0, 12.0, 0.5, 0.07
    sol = solve_ivp(lambda t, T: (Tr + off - T) / tau + F, [0, 30], [Tc0], t_eval=[5, 15, 30], rtol=1e-10, atol=1e-12)
    closed = newton_forecast(Tc0, Tr, np.array([5, 15, 30]), tau, off, 1.0, F)
    assert closed == pytest.approx(sol.y[0], abs=1e-6)
    assert newton_forecast(Tc0, Tr, 1e6, tau, off, 1.0, F) == pytest.approx(Tr + off + F * tau)   # steady state


def test_door_variant_recovers_forcing_and_needs_door_column():
    rng = np.random.default_rng(1)
    n = 4000
    idx = pd.date_range("2024-09-02", periods=n, freq="1min")
    Tr = 6 + np.sin(np.arange(n) / 80)
    door = (np.sin(np.arange(n) / 50) > 0.6).astype(int)
    T = Tr + 0.5 + 2 * np.sin(np.arange(n) / 29)
    df = pd.DataFrame({"T": T, "R_med": Tr, "door_open": door}, index=idx)
    for h in (5, 10, 15, 20, 30):
        df[f"y_{h}m"] = newton_forecast(T, Tr, h, 14.0, 0.5, 1.0, 0.06 * door)
    p = fit_physics(df, [5, 10, 15, 20, 30], "R_med", "tau_door")
    assert p.tau_min == pytest.approx(14.0, rel=1e-3) and p.forcing_c_per_min == pytest.approx(0.06, rel=1e-3)
    pred = predict_physics(df, p, [5, 10])
    assert np.allclose(pred["pred_10m"], df["y_10m"], atol=1e-6)
    with pytest.raises(KeyError):
        fit_physics(df.drop(columns="door_open"), [5], "R_med", "tau_door")


def test_regime_slices_in_metrics():
    idx = pd.date_range("2024-09-02", periods=4, freq="1min")
    df = pd.DataFrame({"y_5m": [1, 2, 3, 4.0], "split": "test", "lbl_disturbance": False,
                       "lbl_out_of_room_inferred": [True, True, False, False]}, index=idx)
    pers = pd.DataFrame({"pred_5m": [0.0] * 4}, index=idx)
    out = evaluate_predictions(df, {"persistence": pers}, [5], splits=("test",))
    n = out.set_index("slice")["n"]
    assert n["out_of_room"] == 2 and n["in_room"] == 2 and n["all"] == 4
