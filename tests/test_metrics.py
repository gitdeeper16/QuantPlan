"""
Tests for src/quantplan/metrics.py.
"""

import numpy as np
import pytest

from quantplan.metrics import (
    kendall_tau,
    top_k_overlap,
    decision_flip_probability,
    pairwise_flip_matrix,
    expected_regret,
    sensitivity_threshold,
    value_of_information,
)


# ─── Kendall's τ ───


def test_kendall_tau_identical():
    r = ["A", "B", "C", "D", "E"]
    assert kendall_tau(r, r) == pytest.approx(1.0)


def test_kendall_tau_reversed():
    a = ["A", "B", "C", "D", "E"]
    b = ["E", "D", "C", "B", "A"]
    assert kendall_tau(a, b) == pytest.approx(-1.0)


def test_kendall_tau_swap_adjacent():
    a = ["A", "B", "C", "D", "E"]
    b = ["A", "B", "C", "E", "D"]
    assert kendall_tau(a, b) == pytest.approx(0.8)


def test_kendall_tau_unequal_sets():
    with pytest.raises(ValueError):
        kendall_tau(["A", "B"], ["A", "C"])


def test_kendall_tau_single_element():
    assert kendall_tau(["A"], ["A"]) == 1.0


# ─── Top-k overlap ───


def test_top_k_overlap_identical():
    r = ["A", "B", "C", "D", "E"]
    assert top_k_overlap(r, r, k=3) == pytest.approx(1.0)


def test_top_k_overlap_disjoint():
    a = ["A", "B", "C", "D", "E"]
    b = ["F", "G", "H", "I", "J"]
    with pytest.raises(ValueError):
        top_k_overlap(a, b, k=3)


def test_top_k_overlap_partial():
    a = ["A", "B", "C", "D", "E"]
    b = ["A", "B", "X", "Y", "Z"]
    with pytest.raises(ValueError):
        top_k_overlap(a, b, k=3)


def test_top_k_overlap_two_of_three():
    # top-3 of a: {A, B, C}
    # top-3 of b: {A, B, D}
    # intersection: {A, B} → 2/3 ≈ 0.667
    a = ["A", "B", "C", "D", "E"]
    b = ["A", "B", "D", "C", "E"]
    assert top_k_overlap(a, b, k=3) == pytest.approx(2 / 3)


def test_top_k_overlap_valid_disjoint_top():
    a = ["A", "B", "C", "D", "E"]
    b = ["C", "D", "A", "B", "E"]
    # top-2 of a: {A, B}; top-2 of b: {C, D} → 0/2 = 0
    assert top_k_overlap(a, b, k=2) == pytest.approx(0.0)


def test_top_k_overlap_invalid_k():
    r = ["A", "B", "C"]
    with pytest.raises(ValueError):
        top_k_overlap(r, r, k=0)
    with pytest.raises(ValueError):
        top_k_overlap(r, r, k=10)


# ─── Decision Flip Probability ───


def test_flip_probability_always_a_first():
    rankings = [
        ["A", "B", "C"],
        ["A", "C", "B"],
        ["A", "B", "C"],
    ]
    assert decision_flip_probability(rankings, "A", "B") == pytest.approx(1.0)


def test_flip_probability_never_a_first():
    # In every ranking, B appears before A.
    rankings = [
        ["B", "A", "C"],
        ["B", "C", "A"],
    ]
    assert decision_flip_probability(rankings, "A", "B") == pytest.approx(0.0)


def test_flip_probability_half():
    rankings = [
        ["A", "B", "C"],
        ["B", "A", "C"],
    ]
    assert decision_flip_probability(rankings, "A", "B") == pytest.approx(0.5)


def test_flip_probability_empty():
    with pytest.raises(ValueError):
        decision_flip_probability([], "A", "B")


def test_flip_probability_missing_asset():
    rankings = [["A", "B", "C"]]
    with pytest.raises(ValueError):
        decision_flip_probability(rankings, "A", "Z")


# ─── Pairwise flip matrix ───


def test_pairwise_flip_matrix_keys():
    rankings = [["A", "B", "C"], ["A", "B", "C"]]
    m = pairwise_flip_matrix(rankings)
    assert set(m.keys()) == {("A", "B"), ("A", "C"), ("B", "C")}


def test_pairwise_flip_matrix_values():
    rankings = [["A", "B", "C"], ["A", "B", "C"]]
    m = pairwise_flip_matrix(rankings)
    for v in m.values():
        assert v == pytest.approx(1.0)


# ─── Expected Regret ───


def test_regret_zero_when_nominal_is_best():
    scores = {"A": 10.0, "B": 5.0, "C": 3.0}
    ordering = ["A", "B", "C"]
    assert expected_regret(ordering, scores) == pytest.approx(0.0)


def test_regret_positive_when_wrong():
    scores = {"A": 10.0, "B": 5.0, "C": 3.0}
    ordering = ["B", "A", "C"]
    assert expected_regret(ordering, scores) == pytest.approx(5.0)


def test_regret_invalid_missing():
    with pytest.raises(ValueError):
        expected_regret(["A"], {"B": 1.0})


def test_regret_empty():
    with pytest.raises(ValueError):
        expected_regret([], {})


# ─── Sensitivity Threshold ───


def test_sensitivity_threshold_crossed():
    params = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    taus = np.array([0.95, 0.90, 0.85, 0.70, 0.60])
    result = sensitivity_threshold(params, taus, threshold=0.8)
    assert result == pytest.approx(4.0)


def test_sensitivity_threshold_never_crossed():
    params = np.array([1.0, 2.0, 3.0])
    taus = np.array([0.95, 0.92, 0.88])
    assert sensitivity_threshold(params, taus, threshold=0.8) is None


def test_sensitivity_threshold_immediate_cross():
    params = np.array([1.0, 2.0, 3.0])
    taus = np.array([0.70, 0.60, 0.50])
    assert sensitivity_threshold(params, taus, threshold=0.8) == pytest.approx(1.0)


def test_sensitivity_threshold_length_mismatch():
    with pytest.raises(ValueError):
        sensitivity_threshold(np.array([1.0, 2.0]), np.array([0.9]))


def test_sensitivity_threshold_empty():
    with pytest.raises(ValueError):
        sensitivity_threshold(np.array([]), np.array([]))


def test_sensitivity_threshold_invalid_threshold():
    with pytest.raises(ValueError):
        sensitivity_threshold(
            np.array([1.0]), np.array([0.9]), threshold=1.5
        )


# ─── Value of Information (re-export) ───


def test_voi_re_export_works():
    voi = value_of_information(10.0, 6.0, 1.0)
    assert voi == pytest.approx(3.0)
