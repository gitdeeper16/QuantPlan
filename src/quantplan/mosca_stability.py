"""
QuantPlan — Mosca margin and decision stability (see Decisions 1 & 2).

This module implements:

- The classical Mosca margin for identity exposure (Decision 1).
- A refined identity condition based on key continuity (Decision 2).
- Asset ranking by urgency.
- Stability of a ranking under perturbation.

Author: Samir Baladi
Version: 0.1.0
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

import numpy as np

from quantplan.metrics import (
    kendall_tau,
    top_k_overlap,
    decision_flip_probability,
)


__all__ = [
    "mosca_margin",
    "mosca_margin_refined",
    "identity_exposed",
    "rank_assets",
    "stability_of_ranking",
    "AssetRisk",
]


# ───────────────────────────────────────────────────────────────
# Classical Mosca margin (Decision 1)
# ───────────────────────────────────────────────────────────────


def mosca_margin(T_cert: float, X: float, Z: float) -> float:
    """
    Classical Mosca margin for identity exposure.

    M_cert = Z - (T_cert + X)

    Negative → identity exposure. Positive → safe.
    """
    return Z - (T_cert + X)


# ───────────────────────────────────────────────────────────────
# Refined identity condition (Decision 2)
# ───────────────────────────────────────────────────────────────


def mosca_margin_refined(
    T_cert: float,
    X: float,
    Z: float,
    issuance_time: float = 0.0,
    client_trust_horizon: float | None = None,
) -> float:
    """
    Refined identity condition based on key continuity (Decision 2).

    If the client stops trusting the key at `client_trust_horizon`,
    the exposure ends earlier than the certificate lifetime would suggest.

    Returns
    -------
    float
        M_refined. Negative → identity exposure.
    """
    if client_trust_horizon is None:
        # Classical fallback.
        return Z - (T_cert + X)
    key_valid_until = issuance_time + T_cert
    effective_horizon = min(client_trust_horizon, key_valid_until)
    return effective_horizon - Z


def identity_exposed(
    T_cert: float,
    X: float,
    Z: float,
    refined: bool = False,
    **kwargs,
) -> bool:
    """Is the identity exposed?"""
    if refined:
        return mosca_margin_refined(T_cert, X, Z, **kwargs) < 0.0
    return mosca_margin(T_cert, X, Z) < 0.0


# ───────────────────────────────────────────────────────────────
# Asset risk
# ───────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class AssetRisk:
    """A single asset with its risk inputs."""

    name: str
    T_cert: float
    Y_data: float
    X: float
    Z: float
    client_trust_horizon: float | None = None

    @property
    def M_cert(self) -> float:
        return mosca_margin(self.T_cert, self.X, self.Z)

    @property
    def M_data(self) -> float:
        return mosca_margin(self.Y_data, self.X, self.Z)

    @property
    def M_refined(self) -> float:
        return mosca_margin_refined(
            self.T_cert, self.X, self.Z,
            client_trust_horizon=self.client_trust_horizon,
        )

    @property
    def min_margin(self) -> float:
        return min(self.M_cert, self.M_data)


def rank_assets(
    assets: Mapping[str, AssetRisk] | list[AssetRisk],
    metric: str = "min_margin",
) -> list[str]:
    """
    Rank assets by urgency (most negative margin first).

    Parameters
    ----------
    assets : dict or list of AssetRisk
    metric : {"min_margin", "M_cert", "M_data", "M_refined"}

    Returns
    -------
    list[str]
        Asset names, most urgent first.
    """
    if isinstance(assets, dict):
        items = list(assets.values())
    else:
        items = list(assets)

    if metric not in ("min_margin", "M_cert", "M_data", "M_refined"):
        raise ValueError(
            f"metric must be 'min_margin', 'M_cert', 'M_data', or 'M_refined', "
            f"got {metric!r}"
        )

    def key(asset: AssetRisk) -> tuple[float, str]:
        return (getattr(asset, metric), asset.name)

    return [a.name for a in sorted(items, key=key)]


# ───────────────────────────────────────────────────────────────
# Stability of a ranking
# ───────────────────────────────────────────────────────────────


def stability_of_ranking(
    nominal: list[str],
    perturbed: list[list[str]],
    k: int = 5,
) -> dict[str, float | list[float]]:
    """
    Compute the six stability metrics for a set of perturbed rankings.
    """
    if not perturbed:
        raise ValueError("perturbed must not be empty")

    taus = np.array([kendall_tau(nominal, p) for p in perturbed])
    overlaps = np.array([top_k_overlap(nominal, p, k=k) for p in perturbed])

    from itertools import combinations
    assets = sorted(nominal)
    n_pairs = 0
    total_p = 0.0
    flip_matrix: dict[tuple[str, str], float] = {}
    for a, b in combinations(assets, 2):
        p = decision_flip_probability(perturbed, a, b)
        flip_matrix[(a, b)] = p
        total_p += p
        n_pairs += 1
    mean_flip = total_p / n_pairs if n_pairs > 0 else 0.0

    nominal_top = nominal[0]
    regret_sum = sum(1.0 for p in perturbed if p[0] != nominal_top)
    mean_regret = regret_sum / len(perturbed)

    return {
        "kendall_tau_mean": float(taus.mean()),
        "kendall_tau_std": float(taus.std()),
        "top_k_overlap_mean": float(overlaps.mean()),
        "top_k_overlap_std": float(overlaps.std()),
        "decision_flip_probability": float(mean_flip),
        "decision_flip_matrix": flip_matrix,
        "expected_regret": float(mean_regret),
    }
