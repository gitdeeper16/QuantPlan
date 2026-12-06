"""
QuantPlan — The six stability metrics (see Decision 4 in docs/decisions/log.md).

The six metrics measure how stable a migration decision (a ranking of
assets by urgency) remains when the underlying assumptions change.

1. kendall_tau                — rank correlation between two rankings.
2. top_k_overlap              — fraction of top-k that remains in top-k.
3. decision_flip_probability  — probability that A overtakes B.
4. expected_regret            — loss relative to the optimal decision.
5. sensitivity_threshold      — parameter value at which τ drops below a threshold.
6. value_of_information       — (implemented in uncertainty.py; re-exported here).

Author: Samir Baladi
Version: 0.1.0
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations

import numpy as np

from quantplan.uncertainty import value_of_information  # re-export


__all__ = [
    "kendall_tau",
    "top_k_overlap",
    "decision_flip_probability",
    "expected_regret",
    "sensitivity_threshold",
    "value_of_information",
]


# ───────────────────────────────────────────────────────────────
# 1. Kendall's τ
# ───────────────────────────────────────────────────────────────


def kendall_tau(ranking_a: list[str], ranking_b: list[str]) -> float:
    """
    Kendall's τ rank correlation between two rankings.

    Parameters
    ----------
    ranking_a : list[str]
        First ranking, ordered from most urgent (index 0) to least urgent.
    ranking_b : list[str]
        Second ranking, same convention.

    Returns
    -------
    float
        τ ∈ [-1, 1].
        τ = +1 → identical order.
        τ =  0 → uncorrelated.
        τ = -1 → fully reversed order.
    """
    if set(ranking_a) != set(ranking_b):
        raise ValueError("both rankings must contain the same items")
    n = len(ranking_a)
    if n < 2:
        return 1.0

    pos_a = {item: i for i, item in enumerate(ranking_a)}
    pos_b = {item: i for i, item in enumerate(ranking_b)}

    concordant = 0
    discordant = 0
    for x, y in combinations(ranking_a, 2):
        da = pos_a[x] - pos_a[y]
        db = pos_b[x] - pos_b[y]
        product = da * db
        if product > 0:
            concordant += 1
        elif product < 0:
            discordant += 1
        # ties (product == 0) are not counted in τ-b; but since we assume
        # a total order per ranking, ties do not occur in practice.

    pairs = concordant + discordant
    if pairs == 0:
        return 1.0
    return (concordant - discordant) / pairs


# ───────────────────────────────────────────────────────────────
# 2. Top-k overlap
# ───────────────────────────────────────────────────────────────


def top_k_overlap(ranking_a: list[str], ranking_b: list[str], k: int = 5) -> float:
    """
    Fraction of the top-k items in ranking_a that also appear in the top-k
    of ranking_b.

    Parameters
    ----------
    ranking_a, ranking_b : list[str]
    k : int
        Size of the prefix to compare. Must be in [1, len(ranking_a)].

    Returns
    -------
    float
        Overlap in [0, 1].
    """
    if set(ranking_a) != set(ranking_b):
        raise ValueError("both rankings must contain the same items")
    n = len(ranking_a)
    if not (1 <= k <= n):
        raise ValueError(f"k must be in [1, {n}], got {k}")
    top_a = set(ranking_a[:k])
    top_b = set(ranking_b[:k])
    return len(top_a & top_b) / k


# ───────────────────────────────────────────────────────────────
# 3. Decision Flip Probability
# ───────────────────────────────────────────────────────────────


def decision_flip_probability(
    all_rankings: list[list[str]],
    asset_a: str,
    asset_b: str,
) -> float:
    """
    Probability that asset A overtakes asset B across a set of rankings.

    Parameters
    ----------
    all_rankings : list[list[str]]
        One ranking per simulation.
    asset_a, asset_b : str
        The two items to compare.

    Returns
    -------
    float
        Fraction of rankings in which A appears before B.
    """
    if not all_rankings:
        raise ValueError("all_rankings must not be empty")

    count = 0
    total = 0
    for ranking in all_rankings:
        if asset_a not in ranking or asset_b not in ranking:
            raise ValueError(f"asset missing in ranking: {ranking}")
        total += 1
        if ranking.index(asset_a) < ranking.index(asset_b):
            count += 1
    return count / total


def pairwise_flip_matrix(all_rankings: list[list[str]]) -> dict[tuple[str, str], float]:
    """
    Compute flip probability for every pair of assets across all rankings.

    Returns
    -------
    dict[(a, b), p]
        Probability that a ranks before b, for every unordered pair with a < b
        lexicographically; the symmetric entry is p(b, a) = 1 - p(a, b).
    """
    if not all_rankings:
        raise ValueError("all_rankings must not be empty")
    assets = sorted(all_rankings[0])
    result: dict[tuple[str, str], float] = {}
    for a, b in combinations(assets, 2):
        result[(a, b)] = decision_flip_probability(all_rankings, a, b)
    return result


# ───────────────────────────────────────────────────────────────
# 4. Expected Regret
# ───────────────────────────────────────────────────────────────


def expected_regret(
    nominal_ordering: list[str],
    actual_scores: dict[str, float],
) -> float:
    """
    Expected regret of the nominal ordering under a known outcome.

    We interpret "regret" as the difference between the score of the
    first item in the nominal ordering and the score of the truly best item.
    This is the loss incurred because the nominal ranking put the wrong
    item first.

    Parameters
    ----------
    nominal_ordering : list[str]
        Ordered from most urgent to least urgent.
    actual_scores : dict[str, float]
        True urgency score per asset (higher = more urgent).

    Returns
    -------
    float
        regret ≥ 0 (0 means the nominal ranking put the best item first).
    """
    if not nominal_ordering:
        raise ValueError("nominal_ordering must not be empty")
    if set(nominal_ordering) != set(actual_scores):
        raise ValueError("nominal_ordering and actual_scores must cover the same assets")

    chosen = nominal_ordering[0]
    best_score = max(actual_scores.values())
    chosen_score = actual_scores[chosen]
    return best_score - chosen_score


# ───────────────────────────────────────────────────────────────
# 5. Sensitivity Threshold
# ───────────────────────────────────────────────────────────────


def sensitivity_threshold(
    param_values: np.ndarray,
    taus: np.ndarray,
    threshold: float = 0.8,
) -> float | None:
    """
    Find the parameter value where τ first drops below a threshold.

    The arrays are assumed to be ordered by increasing parameter value.

    Parameters
    ----------
    param_values : np.ndarray
        Parameter values (sorted ascending).
    taus : np.ndarray
        Kendall's τ at each parameter value.
    threshold : float, default 0.8
        Value below which the decision is considered unstable.

    Returns
    -------
    float or None
        The parameter value at which τ first drops below `threshold`.
        None if the threshold is never crossed.
    """
    if len(param_values) != len(taus):
        raise ValueError("param_values and taus must have the same length")
    if len(param_values) == 0:
        raise ValueError("arrays must not be empty")
    if not (0.0 <= threshold <= 1.0):
        raise ValueError(f"threshold must be in [0, 1], got {threshold}")

    below = taus < threshold
    if not below.any():
        return None
    first_idx = int(np.argmax(below))
    return float(param_values[first_idx])
