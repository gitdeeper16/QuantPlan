"""
Tests for src/quantplan/monte_carlo.py.
"""

import numpy as np
import pytest

from quantplan.monte_carlo import (
    make_default_assets,
    run_nominal_decision,
    run_parameter_uncertainty,
    run_joint_uncertainty,
    run_decision_stability,
)
from quantplan.mosca_stability import AssetRisk


# ─── make_default_assets ───


def test_make_default_assets_n():
    assets = make_default_assets(n=5)
    assert len(assets) == 5
    assert all(isinstance(a, AssetRisk) for a in assets)


def test_make_default_assets_unique_names():
    assets = make_default_assets(n=10)
    names = [a.name for a in assets]
    assert len(names) == len(set(names))


def test_make_default_assets_reproducible():
    a = make_default_assets(n=5, seed=42)
    b = make_default_assets(n=5, seed=42)
    for x, y in zip(a, b):
        assert x.T_cert == y.T_cert
        assert x.X == y.X
        assert x.Z == y.Z


def test_make_default_assets_invalid_n():
    with pytest.raises(ValueError):
        make_default_assets(n=3)
    with pytest.raises(ValueError):
        make_default_assets(n=50)


# ─── Exp 1 ───


def test_nominal_decision_returns_ranking():
    assets = make_default_assets(n=5)
    result = run_nominal_decision(assets)
    assert set(result["ranking"]) == {a.name for a in assets}
    assert "margins" in result
    assert result["metric"] == "min_margin"


def test_nominal_decision_margins():
    assets = make_default_assets(n=5)
    result = run_nominal_decision(assets)
    for a in assets:
        m = result["margins"][a.name]
        assert m["M_cert"] == pytest.approx(a.M_cert)
        assert m["M_data"] == pytest.approx(a.M_data)


def test_nominal_decision_empty():
    with pytest.raises(ValueError):
        run_nominal_decision([])


# ─── Exp 2 ───


def test_parameter_uncertainty_Z():
    assets = make_default_assets(n=5)
    values = np.linspace(5.0, 20.0, 10)
    result = run_parameter_uncertainty(assets, "Z", values)
    assert result["param"] == "Z"
    assert result["param_values"].shape == (10,)
    assert result["taus"].shape == (10,)
    # At extreme Z (small), everything is exposed; ranking may or may not shift.


def test_parameter_uncertainty_invalid_param():
    assets = make_default_assets(n=5)
    with pytest.raises(ValueError):
        run_parameter_uncertainty(assets, "foo", np.array([1.0]))


def test_parameter_uncertainty_empty_values():
    assets = make_default_assets(n=5)
    with pytest.raises(ValueError):
        run_parameter_uncertainty(assets, "Z", np.array([]))


# ─── Exp 3 ───


def test_joint_uncertainty_smoke():
    assets = make_default_assets(n=5)
    result = run_joint_uncertainty(assets, n_samples=500, seed=42)
    assert result["taus"].shape == (500,)
    assert result["top_k_overlaps"].shape == (500,)
    assert 0.0 <= result["mean_tau"] <= 1.0
    assert 0.0 <= result["p_ranking_unchanged"] <= 1.0


def test_joint_uncertainty_invalid_n():
    assets = make_default_assets(n=5)
    with pytest.raises(ValueError):
        run_joint_uncertainty(assets, n_samples=0)


def test_joint_uncertainty_correlation_shape():
    assets = make_default_assets(n=5)
    # 5 assets × 4 parameters = 20 variables. A 5×5 matrix is wrong.
    bad = np.eye(5)
    with pytest.raises(ValueError):
        run_joint_uncertainty(assets, n_samples=100, correlation=bad)


# ─── Exp 4 ───


def test_decision_stability_shapes():
    assets = make_default_assets(n=5)
    result = run_decision_stability(assets, resolution=5)
    assert result["Z_grid"].shape == (5, 5)
    assert result["X_grid"].shape == (5, 5)
    assert result["tau_grid"].shape == (5, 5)


def test_decision_stability_taus_in_range():
    assets = make_default_assets(n=5)
    result = run_decision_stability(assets, resolution=5)
    taus = result["tau_grid"]
    assert np.all(taus >= -1.0 - 1e-9)
    assert np.all(taus <= 1.0 + 1e-9)


def test_decision_stability_invalid_resolution():
    assets = make_default_assets(n=5)
    with pytest.raises(ValueError):
        run_decision_stability(assets, resolution=1)
