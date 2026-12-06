"""
Tests for src/quantplan/uncertainty.py.

Covers:
- Aleatory: normal, lognormal, validation.
- Epistemic: uniform, triangular, validation.
- Joint sampling: independent, correlated.
- Value of Information.
- Default sources.
"""

import numpy as np
import pytest

from quantplan.uncertainty import (
    Aleatory,
    Epistemic,
    joint_sample,
    value_of_information,
    default_sources,
)


# ─── Aleatory ───


def test_aleatory_normal_mean_close():
    src = Aleatory(name="cpu", mean=72.0, std=5.0, distribution="normal")
    rng = np.random.default_rng(0)
    samples = src.sample(50_000, rng)
    assert abs(samples.mean() - 72.0) < 0.2
    assert abs(samples.std() - 5.0) < 0.2


def test_aleatory_normal_non_negative():
    src = Aleatory(name="cpu", mean=1.0, std=5.0, distribution="normal")
    rng = np.random.default_rng(0)
    samples = src.sample(10_000, rng)
    assert (samples >= 0).all()


def test_aleatory_lognormal_mean_close():
    src = Aleatory(name="latency", mean=10.0, std=2.0, distribution="lognormal")
    rng = np.random.default_rng(0)
    samples = src.sample(50_000, rng)
    assert abs(samples.mean() - 10.0) < 0.3


def test_aleatory_invalid_std():
    with pytest.raises(ValueError):
        Aleatory(name="x", mean=1.0, std=0.0)


def test_aleatory_invalid_distribution():
    with pytest.raises(ValueError):
        Aleatory(name="x", mean=1.0, std=1.0, distribution="cauchy")


def test_aleatory_lognormal_non_positive_mean():
    with pytest.raises(ValueError):
        Aleatory(name="x", mean=-1.0, std=1.0, distribution="lognormal")


def test_aleatory_describe():
    src = Aleatory(name="cpu", mean=72.0, std=5.0)
    desc = src.describe()
    assert "Aleatory(cpu)" in desc
    assert "72.000" in desc


# ─── Epistemic ───


def test_epistemic_uniform_range():
    src = Epistemic(name="Z", low=5.0, high=20.0, distribution="uniform")
    rng = np.random.default_rng(0)
    samples = src.sample(10_000, rng)
    assert samples.min() >= 5.0
    assert samples.max() <= 20.0


def test_epistemic_triangular_mode():
    src = Epistemic(
        name="Z", low=5.0, high=20.0, mode=8.0, distribution="triangular"
    )
    rng = np.random.default_rng(0)
    samples = src.sample(50_000, rng)
    # Mode should be near 8.0
    hist, edges = np.histogram(samples, bins=20)
    peak_idx = np.argmax(hist)
    peak_center = 0.5 * (edges[peak_idx] + edges[peak_idx + 1])
    assert 6.0 <= peak_center <= 10.0


def test_epistemic_default_mode():
    src = Epistemic(name="Z", low=5.0, high=20.0, distribution="triangular")
    assert src.mode == 12.5


def test_epistemic_invalid_bounds():
    with pytest.raises(ValueError):
        Epistemic(name="Z", low=20.0, high=5.0)


def test_epistemic_invalid_mode():
    with pytest.raises(ValueError):
        Epistemic(name="Z", low=5.0, high=20.0, mode=30.0, distribution="triangular")


def test_epistemic_describe_uniform():
    src = Epistemic(name="Z", low=5.0, high=20.0)
    assert "uniform" in src.describe()
    assert "5.000" in src.describe()


def test_epistemic_describe_triangular():
    src = Epistemic(name="Z", low=5.0, high=20.0, mode=8.0, distribution="triangular")
    desc = src.describe()
    assert "triangular" in desc
    assert "mode=8.000" in desc


# ─── Joint sampling ───


def test_joint_sample_independent():
    alea = {"cost": Aleatory(name="cost", mean=72.0, std=5.0)}
    epis = {"Z": Epistemic(name="Z", low=5.0, high=20.0)}
    result = joint_sample(alea, epis, n_samples=1000)
    assert set(result.keys()) == {"cost", "Z"}
    assert result["cost"].shape == (1000,)
    assert result["Z"].shape == (1000,)


def test_joint_sample_correlated():
    alea = {"a": Aleatory(name="a", mean=0.0 + 10.0, std=1.0)}
    epis = {"b": Epistemic(name="b", low=0.0, high=10.0)}
    corr = np.array([[1.0, 0.9], [0.9, 1.0]])
    result = joint_sample(alea, epis, n_samples=5000, correlation=corr)
    # With high correlation, the rank order should match.
    a_rank = np.argsort(result["a"])
    b_rank = np.argsort(result["b"])
    overlap = len(set(a_rank[:500]) & set(b_rank[:500]))
    assert overlap > 300  # loose but meaningful check


def test_joint_sample_invalid_shape():
    alea = {"a": Aleatory(name="a", mean=1.0, std=1.0)}
    epis = {"b": Epistemic(name="b", low=0.0, high=1.0)}
    corr = np.eye(3)  # wrong shape
    with pytest.raises(ValueError):
        joint_sample(alea, epis, n_samples=10, correlation=corr)


def test_joint_sample_not_positive_definite():
    alea = {"a": Aleatory(name="a", mean=1.0, std=1.0)}
    epis = {"b": Epistemic(name="b", low=0.0, high=1.0)}
    corr = np.array([[1.0, 2.0], [2.0, 1.0]])  # not PSD
    with pytest.raises(ValueError):
        joint_sample(alea, epis, n_samples=10, correlation=corr)


def test_joint_sample_empty():
    with pytest.raises(ValueError):
        joint_sample({}, {}, n_samples=10)


# ─── Value of Information ───


def test_voi_positive():
    voi = value_of_information(
        prior_decision_loss=10.0,
        posterior_decision_loss=6.0,
        cost_of_data=1.0,
    )
    assert voi == pytest.approx(3.0)


def test_voi_negative():
    voi = value_of_information(
        prior_decision_loss=10.0,
        posterior_decision_loss=6.0,
        cost_of_data=5.0,
    )
    assert voi == pytest.approx(-1.0)


def test_voi_invalid_loss():
    with pytest.raises(ValueError):
        value_of_information(prior_decision_loss=-1.0, posterior_decision_loss=1.0)


def test_voi_invalid_cost():
    with pytest.raises(ValueError):
        value_of_information(
            prior_decision_loss=10.0, posterior_decision_loss=5.0, cost_of_data=-1.0
        )


# ─── Default sources ───


def test_default_sources_keys():
    alea, epis = default_sources()
    assert set(alea.keys()) == {"cost"}
    assert set(epis.keys()) == {"Z", "X", "T_cert", "Y_data"}


def test_default_sources_ranges():
    alea, epis = default_sources(T_cert=8.0, Y_data=10.0)
    assert epis["Z"].low == 5.0
    assert epis["Z"].high == 20.0
    assert epis["X"].low == 1.0
    assert epis["X"].high == 10.0
    assert epis["T_cert"].mode == 8.0
    assert epis["Y_data"].mode == 10.0


def test_default_sources_reproducible():
    alea, epis = default_sources()
    r1 = joint_sample(alea, epis, n_samples=100, seed=42)
    r2 = joint_sample(alea, epis, n_samples=100, seed=42)
    for k in r1:
        np.testing.assert_array_equal(r1[k], r2[k])
