"""
Tests for src/quantplan/mosca_stability.py.
"""

import pytest

from quantplan.mosca_stability import (
    mosca_margin,
    mosca_margin_refined,
    identity_exposed,
    rank_assets,
    stability_of_ranking,
    AssetRisk,
)


# ─── Mosca margin (classical) ───


def test_mosca_margin_negative():
    # Z = 8, T_cert = 8, X = 2 → M = -2 (exposed)
    assert mosca_margin(T_cert=8.0, X=2.0, Z=8.0) == pytest.approx(-2.0)


def test_mosca_margin_positive():
    # Z = 20, T_cert = 5, X = 2 → M = 13 (safe)
    assert mosca_margin(T_cert=5.0, X=2.0, Z=20.0) == pytest.approx(13.0)


def test_mosca_margin_zero():
    # Z = 10, T_cert = 8, X = 2 → M = 0 (boundary)
    assert mosca_margin(T_cert=8.0, X=2.0, Z=10.0) == pytest.approx(0.0)


# ─── Refined margin (Decision 2) ───


def test_refined_defaults_to_classical():
    # If client_trust_horizon = issuance + T_cert, refined equals classical.
    classical = mosca_margin(T_cert=8.0, X=2.0, Z=8.0)
    refined = mosca_margin_refined(T_cert=8.0, X=2.0, Z=8.0)
    assert refined == pytest.approx(classical)


def test_refined_client_trusts_shorter():
    # Client stops trusting key at year 5 (before issuance + T_cert = 8).
    # Classical M = -2. Refined M = min(5, 8) - 8 = -3.
    refined = mosca_margin_refined(
        T_cert=8.0, X=2.0, Z=8.0, client_trust_horizon=5.0
    )
    assert refined == pytest.approx(-3.0)


def test_refined_client_trusts_longer():
    # Client stops trusting at year 15 (after issuance + T_cert = 8).
    # Effective = min(15, 8) = 8. Refined M = 8 - 8 = 0.
    refined = mosca_margin_refined(
        T_cert=8.0, X=2.0, Z=8.0, client_trust_horizon=15.0
    )
    assert refined == pytest.approx(0.0)


def test_refined_safe_when_z_small():
    # Client trusts until 15, Z = 10, T_cert = 8. Refined M = min(15, 8) - 10 = -2.
    refined = mosca_margin_refined(
        T_cert=8.0, X=2.0, Z=10.0, client_trust_horizon=15.0
    )
    assert refined == pytest.approx(-2.0)


# ─── identity_exposed wrapper ───


def test_identity_exposed_classical_yes():
    assert identity_exposed(T_cert=8.0, X=2.0, Z=8.0) is True


def test_identity_exposed_classical_no():
    assert identity_exposed(T_cert=5.0, X=2.0, Z=20.0) is False


def test_identity_exposed_refined_yes():
    assert (
        identity_exposed(
            T_cert=8.0, X=2.0, Z=8.0, refined=True, client_trust_horizon=5.0
        )
        is True
    )


def test_identity_exposed_refined_no():
    assert (
        identity_exposed(
            T_cert=8.0, X=2.0, Z=5.0, refined=True, client_trust_horizon=15.0
        )
        is False
    )


# ─── AssetRisk ───


def test_asset_risk_m_cert():
    a = AssetRisk(name="A", T_cert=8.0, Y_data=10.0, X=2.0, Z=8.0)
    assert a.M_cert == pytest.approx(-2.0)


def test_asset_risk_m_data():
    a = AssetRisk(name="A", T_cert=8.0, Y_data=10.0, X=2.0, Z=8.0)
    assert a.M_data == pytest.approx(-4.0)


def test_asset_risk_min_margin():
    a = AssetRisk(name="A", T_cert=8.0, Y_data=10.0, X=2.0, Z=8.0)
    # min(-2, -4) = -4
    assert a.min_margin == pytest.approx(-4.0)


# ─── rank_assets ───


def test_rank_assets_by_min_margin():
    a = AssetRisk(name="A", T_cert=2.0, Y_data=2.0, X=2.0, Z=10.0)  # min_margin = 6
    b = AssetRisk(name="B", T_cert=15.0, Y_data=15.0, X=2.0, Z=10.0)  # min_margin = -7
    c = AssetRisk(name="C", T_cert=8.0, Y_data=8.0, X=2.0, Z=10.0)  # min_margin = 0
    ranked = rank_assets([a, b, c])
    assert ranked == ["B", "C", "A"]


def test_rank_assets_by_m_cert():
    a = AssetRisk(name="A", T_cert=2.0, Y_data=15.0, X=2.0, Z=10.0)  # M_cert = 6
    b = AssetRisk(name="B", T_cert=15.0, Y_data=2.0, X=2.0, Z=10.0)  # M_cert = -7
    ranked = rank_assets([a, b], metric="M_cert")
    assert ranked == ["B", "A"]


def test_rank_assets_dict_input():
    a = AssetRisk(name="A", T_cert=2.0, Y_data=2.0, X=2.0, Z=10.0)
    b = AssetRisk(name="B", T_cert=15.0, Y_data=15.0, X=2.0, Z=10.0)
    ranked = rank_assets({"a": a, "b": b})
    assert ranked == ["B", "A"]


def test_rank_assets_invalid_metric():
    a = AssetRisk(name="A", T_cert=2.0, Y_data=2.0, X=2.0, Z=10.0)
    with pytest.raises(ValueError):
        rank_assets([a], metric="foo")


def test_rank_assets_tie_alphabetical():
    # Two assets with same margin → alphabetical tie-break.
    a = AssetRisk(name="A", T_cert=8.0, Y_data=8.0, X=2.0, Z=10.0)
    b = AssetRisk(name="B", T_cert=8.0, Y_data=8.0, X=2.0, Z=10.0)
    ranked = rank_assets([b, a])
    assert ranked == ["A", "B"]


# ─── stability_of_ranking ───


def test_stability_identical_perturbation():
    nominal = ["A", "B", "C", "D", "E"]
    perturbed = [nominal.copy() for _ in range(100)]
    result = stability_of_ranking(nominal, perturbed, k=3)
    assert result["kendall_tau_mean"] == pytest.approx(1.0)
    assert result["top_k_overlap_mean"] == pytest.approx(1.0)
    assert result["decision_flip_probability"] == pytest.approx(1.0)
    assert result["expected_regret"] == pytest.approx(0.0)


def test_stability_reversed():
    nominal = ["A", "B", "C", "D", "E"]
    reversed_ = ["E", "D", "C", "B", "A"]
    result = stability_of_ranking(nominal, [reversed_], k=3)
    # Kendall's τ is fully reversed → -1.0.
    assert result["kendall_tau_mean"] == pytest.approx(-1.0)
    # Top-3 of nominal = {A, B, C}; top-3 of reversed = {E, D, C}.
    # Intersection = {C} → 1/3.
    assert result["top_k_overlap_mean"] == pytest.approx(1.0 / 3.0)
    # Expected regret = 1.0: the reversed ranking's top item (E) is not
    # the nominal top item (A).
    assert result["expected_regret"] == pytest.approx(1.0)


def test_stability_mixed():
    nominal = ["A", "B", "C"]
    perturbed = [
        ["A", "B", "C"],
        ["A", "C", "B"],
        ["B", "A", "C"],
    ]
    result = stability_of_ranking(nominal, perturbed, k=2)
    assert 0.0 < result["kendall_tau_mean"] < 1.0
    assert result["top_k_overlap_mean"] > 0.0


def test_stability_empty_perturbed():
    with pytest.raises(ValueError):
        stability_of_ranking(["A", "B"], [])
