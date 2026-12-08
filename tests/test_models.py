"""Model tests use synthetic data only to check mechanics: no test-split access, residual arithmetic, save/load."""
import numpy as np
import pandas as pd
import pytest

from coldpulse.models.featuresets import select_features
from coldpulse.models.xgbmodel import FAMILIES, Family, fit_select, load_model, save_models, train_family
from coldpulse.preprocess.events import EVENT_FEATURES


def _ds(n=1500, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2024-09-02", periods=n, freq="1min")
    T = 7 + np.sin(np.arange(n) / 40) + rng.normal(0, 0.05, n)
    df = pd.DataFrame({"T": T, "H": 80.0, "R_med": T - 0.5, "R_SENSOR06": T - 0.4, "T_minus_Rmed": 0.5, "dRmed_5m": 0.0,
                       "door_open": (np.arange(n) % 200 < 20).astype(int)}, index=idx)
    for c in EVENT_FEATURES:
        if c not in df:
            df[c] = 0.0
    df["y_5m"] = df["T"].shift(-5)
    df["lbl_disturbance"] = False
    df["split"] = np.where(np.arange(n) < 900, "train", np.where(np.arange(n) < 1200, "val", "test"))
    return df


def test_feature_sets_exclude_targets_labels_and_ablate_groups():
    df = _ds()
    full = select_features(df, "full")
    assert "y_5m" not in full and "split" not in full and "lbl_disturbance" not in full
    assert not set(EVENT_FEATURES) & set(select_features(df, "no_events"))
    nr = select_features(df, "no_refs")
    assert "R_med" not in nr and "T_minus_Rmed" not in nr and "T" in nr
    with pytest.raises(ValueError):
        select_features(df, "bogus")


def test_fit_select_uses_validation_and_returns_best_grid_point():
    rng = np.random.default_rng(1)
    X = pd.DataFrame({"a": rng.normal(size=800), "b": rng.normal(size=800)})
    y = 2 * X["a"].to_numpy() + rng.normal(0, 0.1, 800)
    model, params, table = fit_select(X[:500], y[:500], X[500:], y[500:])
    assert len(table) == 6 and params["max_depth"] in (2, 3, 4)
    assert abs(table["val_MAE"].min() - np.abs(model.predict(X[500:]) - y[500:]).mean()) < 1e-9


def test_train_family_residual_arithmetic_and_no_test_leak():
    df = _ds()
    base = pd.DataFrame({"pred_5m": df["T"]}, index=df.index)            # persistence base
    fam = Family("xgb_delta", "full", "persistence")
    preds, models, rec = train_family(df, [5], fam, {"persistence": base})
    assert preds["pred_5m"].notna().sum() > 1000 and rec[0]["n_train"] > 0 and rec[0]["n_val"] > 0
    # prediction = base + model residual
    X = df[select_features(df, "full")].copy()
    X["base_minus_T"] = base["pred_5m"] - df["T"]
    row = df.index[1300]
    expect = base.loc[row, "pred_5m"] + models[5].predict(X.loc[[row]])[0]
    assert preds.loc[row, "pred_5m"] == pytest.approx(expect)
    # changing the TEST targets must not change the fitted model's predictions (test never used for fitting/selection)
    df2 = df.copy()
    df2.loc[df2["split"] == "test", "y_5m"] += 100.0
    preds2, _, _ = train_family(df2, [5], fam, {"persistence": base})
    pd.testing.assert_series_equal(preds["pred_5m"], preds2["pred_5m"])


def test_nan_origin_gives_nan_prediction():
    df = _ds()
    df.loc[df.index[1250], "T"] = np.nan
    preds, _, _ = train_family(df, [5], Family("xgb_direct"), {})
    assert np.isnan(preds.loc[df.index[1250], "pred_5m"])


def test_save_and_load_json_roundtrip(tmp_path):
    df = _ds()
    preds, models, _ = train_family(df, [5], Family("xgb_direct"), {})
    paths = save_models(models, tmp_path, "xgb_direct")
    assert paths[0].suffix == ".json"
    m2 = load_model(paths[0])
    X = df[select_features(df, "full")]
    np.testing.assert_allclose(models[5].predict(X), m2.predict(X), rtol=1e-6)


def test_family_catalogue_names_unique():
    names = [f.name for f in FAMILIES]
    assert len(names) == len(set(names)) and "pgrl_door" in names and "xgb_direct" in names


def test_run_target_and_report_smoke(tmp_path, monkeypatch):
    """Whole v0.4 path on SYNTHETIC data with a tiny grid: checks wiring (physics -> families -> evaluation -> report)."""
    from coldpulse.config import load_audit_config
    from coldpulse.experiments.common import Context
    from coldpulse.models import run as mrun, xgbmodel
    from coldpulse.preprocess.series import clean_observations
    monkeypatch.setattr(xgbmodel, "GRID", [{"max_depth": 2, "objective": "reg:squarederror"}])
    monkeypatch.setitem(xgbmodel.BASE_PARAMS, "n_estimators", 25)
    audit = load_audit_config()
    rng = np.random.default_rng(0)

    def obs(base, seed):
        r = np.random.default_rng(seed)
        t = pd.date_range("2024-09-02 08:00:00", periods=40000, freq="5s")
        T = base + 1.5 * np.sin(np.arange(40000) / 900) + r.normal(0, 0.1, 40000)
        return clean_observations(pd.DataFrame({"timestamp": t, "temperature": np.round(T, 1), "humidity": 70.0}), audit)

    pp = {"targets": {"primary": "S7", "secondary": [], "comparison": [], "excluded_insufficient_coverage": []},
          "reference_sensors": {"S7": ["S6", "S8"]}, "resolutions": [{"name": "1min_mean", "step_s": 60, "agg": "mean"}],
          "min_bin_coverage": 0.75, "horizons_min": [5, 10], "lag_minutes": [1, 5], "roll_minutes": [5], "ref_diff_minutes": [5],
          "event_window_min": 60, "event_cap_min": 1440, "disturbance_post_min": 15, "regime": {"delta_c": 5.0, "window_min": 10},
          "split": {"train": 0.6, "val": 0.2, "test": 0.2, "boundaries_override": None}}
    events = pd.DataFrame({"action": ["Door opened", "Door closed", "Door opened", "Door closed"],
                           "start": pd.to_datetime(["2024-09-02 10:00", "2024-09-02 10:10", "2024-09-02 12:00", "2024-09-02 12:20"]),
                           "end": pd.to_datetime(["2024-09-02 10:10", "2024-09-02 10:40", "2024-09-02 12:20", "2024-09-02 13:00"])})
    ctx = Context(tmp_path, pp, audit, events, {"S7": obs(7.0, 1), "S6": obs(6.5, 2), "S8": obs(9.0, 3)})
    out = mrun.run_target(ctx, "S7", "1min_mean", tmp_path / "models")
    res = out["results"]
    assert set(res["model"]) >= {"persistence", "physics_newton", "physics_door", "xgb_direct", "xgb_delta", "pgrl_door"}
    assert (res["MAE"] >= 0).all() and set(res["split"]) == {"val", "test"}
    assert (tmp_path / "models" / "S7_1min_mean" / "pgrl_door_5m.json").is_file()
    parts = tmp_path / "rep" / "parts"
    parts.mkdir(parents=True)
    res.to_csv(parts / "results_S7.csv", index=False)
    out["hyper"].to_csv(parts / "hyper_S7.csv", index=False)
    (parts / "meta_S7.json").write_text(__import__("json").dumps({"physics_params": out["physics_params"], "importance": {}}))
    path = mrun._merge_and_report(tmp_path / "rep", "1min_mean", "S7")
    assert "Model results" in path.read_text(encoding="utf-8")
