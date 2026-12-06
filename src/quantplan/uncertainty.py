"""
QuantPlan — Uncertainty modeling.

This module distinguishes two kinds of uncertainty (see Decision 3 in
docs/decisions/log.md):

- Aleatory: irreducible natural randomness (measurement noise, workload
  jitter). Modeled as probability distributions.

- Epistemic: reducible uncertainty due to lack of knowledge (unknown Q-Day,
  unknown migration time). Modeled as ranges or scenarios.

Author: Samir Baladi
Version: 0.1.0
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

import numpy as np


# ───────────────────────────────────────────────────────────────
# Standard normal CDF (implemented without scipy.stats)
# ───────────────────────────────────────────────────────────────


def _norm_cdf(x: np.ndarray) -> np.ndarray:
    """
    Standard normal CDF via the error function.

    scipy.stats.norm.cdf(x) == 0.5 * (1 + erf(x / sqrt(2)))

    We avoid depending on scipy.stats because it is not always available
    in minimal Python environments (e.g., Termux).
    """
    return 0.5 * (1.0 + np.vectorize(math.erf)(x / math.sqrt(2.0)))


# ───────────────────────────────────────────────────────────────
# Base class
# ───────────────────────────────────────────────────────────────


class Uncertainty:
    """Abstract base class for an uncertainty source."""

    name: str = "unnamed"

    def sample(self, n: int, rng: np.random.Generator) -> np.ndarray:
        raise NotImplementedError

    def describe(self) -> str:
        raise NotImplementedError


# ───────────────────────────────────────────────────────────────
# Aleatory
# ───────────────────────────────────────────────────────────────


@dataclass
class Aleatory(Uncertainty):
    """
    Aleatory uncertainty: irreducible natural randomness.

    Parameters
    ----------
    mean : float
        Central tendency of the distribution.
    std : float
        Standard deviation (must be > 0).
    distribution : {"normal", "lognormal"}
        Family of the sampling distribution.
    name : str
        Identifier used in results and figures.
    """

    mean: float
    std: float
    distribution: Literal["normal", "lognormal"] = "normal"
    name: str = "aleatory"

    def __post_init__(self) -> None:
        if self.std <= 0:
            raise ValueError(f"std must be > 0, got {self.std}")
        if self.distribution not in ("normal", "lognormal"):
            raise ValueError(
                f"distribution must be 'normal' or 'lognormal', got {self.distribution!r}"
            )
        if self.distribution == "lognormal" and self.mean <= 0:
            raise ValueError("lognormal requires mean > 0")

    def sample(self, n: int, rng: np.random.Generator) -> np.ndarray:
        if self.distribution == "normal":
            samples = rng.normal(self.mean, self.std, n)
        else:
            # Convert (mean, std) into the underlying mu, sigma.
            mu = math.log(self.mean**2 / math.sqrt(self.mean**2 + self.std**2))
            sigma = math.sqrt(math.log(1 + (self.std**2) / (self.mean**2)))
            samples = rng.lognormal(mu, sigma, n)
        return np.clip(samples, 0.0, None)

    def describe(self) -> str:
        return (
            f"Aleatory({self.name}): {self.distribution}"
            f" mean={self.mean:.3f}, std={self.std:.3f}"
        )


# ───────────────────────────────────────────────────────────────
# Epistemic
# ───────────────────────────────────────────────────────────────


@dataclass
class Epistemic(Uncertainty):
    """
    Epistemic uncertainty: reducible by gathering more data.

    Parameters
    ----------
    low : float
        Lower bound of plausible values.
    high : float
        Upper bound of plausible values.
    distribution : {"uniform", "triangular"}
        Family of the sampling distribution.
    mode : float or None
        Mode for the triangular distribution (must be in [low, high]).
    name : str
        Identifier used in results and figures.
    """

    low: float
    high: float
    distribution: Literal["uniform", "triangular"] = "uniform"
    mode: float | None = None
    name: str = "epistemic"

    def __post_init__(self) -> None:
        if self.high <= self.low:
            raise ValueError(f"high must be > low, got low={self.low}, high={self.high}")
        if self.distribution == "triangular":
            if self.mode is None:
                self.mode = 0.5 * (self.low + self.high)
            if not (self.low <= self.mode <= self.high):
                raise ValueError(
                    f"mode must be in [low, high], got mode={self.mode}"
                )

    def sample(self, n: int, rng: np.random.Generator) -> np.ndarray:
        if self.distribution == "uniform":
            return rng.uniform(self.low, self.high, n)
        else:
            assert self.mode is not None
            return rng.triangular(self.low, self.mode, self.high, n)

    def describe(self) -> str:
        if self.distribution == "triangular":
            return (
                f"Epistemic({self.name}): triangular"
                f" low={self.low:.3f}, mode={self.mode:.3f}, high={self.high:.3f}"
            )
        return (
            f"Epistemic({self.name}): uniform"
            f" low={self.low:.3f}, high={self.high:.3f}"
        )


# ───────────────────────────────────────────────────────────────
# Joint sampling with Gaussian copula
# ───────────────────────────────────────────────────────────────


def joint_sample(
    aleatory: dict[str, Aleatory],
    epistemic: dict[str, Epistemic],
    n_samples: int,
    correlation: np.ndarray | None = None,
    seed: int = 20261205,
) -> dict[str, np.ndarray]:
    """
    Draw samples from all uncertainty sources jointly.

    If `correlation` is provided, apply a Gaussian copula so that the
    marginal distributions are preserved but the samples are correlated.

    Parameters
    ----------
    aleatory : dict[str, Aleatory]
    epistemic : dict[str, Epistemic]
    n_samples : int
    correlation : np.ndarray, shape (d, d), optional
    seed : int

    Returns
    -------
    dict[str, np.ndarray]
    """
    if n_samples <= 0:
        raise ValueError(f"n_samples must be > 0, got {n_samples}")

    sources = {**aleatory, **epistemic}
    d = len(sources)
    if d == 0:
        raise ValueError("at least one uncertainty source is required")

    rng = np.random.default_rng(seed)

    # Independent draws first (used as empirical marginals).
    raw: dict[str, np.ndarray] = {}
    for name, source in sources.items():
        raw[name] = source.sample(n_samples, rng)

    if correlation is None:
        return raw

    corr = np.asarray(correlation, dtype=float)
    if corr.shape != (d, d):
        raise ValueError(f"correlation must be ({d}, {d}), got {corr.shape}")

    try:
        L = np.linalg.cholesky(corr)
    except np.linalg.LinAlgError as exc:
        raise ValueError("correlation matrix is not positive definite") from exc

    # Independent standard normal draws.
    z = rng.standard_normal((n_samples, d))
    # Correlated standard normal draws.
    z_corr = z @ L.T
    # Map to uniform via the standard normal CDF (no scipy needed).
    u = _norm_cdf(z_corr)

    names = list(sources.keys())
    out: dict[str, np.ndarray] = {}
    for i, name in enumerate(names):
        marginal = np.sort(raw[name])
        idx = np.clip((u[:, i] * (n_samples - 1)).astype(int), 0, n_samples - 1)
        out[name] = marginal[idx]

    return out


# ───────────────────────────────────────────────────────────────
# Value of Information
# ───────────────────────────────────────────────────────────────


def value_of_information(
    prior_decision_loss: float,
    posterior_decision_loss: float,
    cost_of_data: float = 0.0,
) -> float:
    """
    Expected Value of Information (VoI) for a single binary decision.

    VoI = (loss under prior) - (loss under posterior) - (cost of data)

    A positive value means the data is worth collecting.
    """
    if prior_decision_loss < 0 or posterior_decision_loss < 0:
        raise ValueError("losses must be non-negative")
    if cost_of_data < 0:
        raise ValueError("cost_of_data must be non-negative")
    return prior_decision_loss - posterior_decision_loss - cost_of_data


# ───────────────────────────────────────────────────────────────
# Default sources
# ───────────────────────────────────────────────────────────────


def default_sources(
    T_cert: float = 8.0,
    Y_data: float = 10.0,
) -> tuple[dict[str, Aleatory], dict[str, Epistemic]]:
    """
    Return the default QuantPlan uncertainty sources.
    """
    aleatory = {
        "cost": Aleatory(name="cost", mean=72.0, std=5.0, distribution="normal"),
    }
    epistemic = {
        "Z": Epistemic(name="Z", low=5.0, high=20.0, distribution="uniform"),
        "X": Epistemic(name="X", low=1.0, high=10.0, distribution="uniform"),
        "T_cert": Epistemic(
            name="T_cert",
            low=max(0.25, T_cert - 3.0),
            high=T_cert + 3.0,
            distribution="triangular",
            mode=T_cert,
        ),
        "Y_data": Epistemic(
            name="Y_data",
            low=max(1.0, Y_data - 2.0),
            high=Y_data + 2.0,
            distribution="triangular",
            mode=Y_data,
        ),
    }
    return aleatory, epistemic
