"""
QuantPlan — Monte Carlo engine for the four experiments (Decision 5).

Author: Samir Baladi
Version: 0.1.0
"""

from __future__ import annotations

from typing import Sequence

import numpy as np

from quantplan.metrics import (
    kendall_tau,
    top_k_overlap,
    pairwise_flip_matrix,
)
from quantplan.mosca_stability import (
    AssetRisk,
    rank_assets,
)
from quantplan.uncertainty import (
    Aleatory,
    Epistemic,
    joint_sample,
)


__all__ = [
    "run_nominal_decision",
    "run_parameter_uncertainty",
    "run_joint_uncertainty",
    "run_decision_stability",
    "make_default_assets",
]


# ───────────────────────────────────────────────────────────────
# Default synthetic assets
# ───────────────────────────────────────────────────────────────


def make_default_assets(
    n: int = 10,
    seed: int = 20261205,
    include_trust_horizon: bool = True,
) -> list[AssetRisk]:
    """
    Generate a synthetic set of assets for the experiments.

    Each asset has a distinct certificate lifetime (T_cert), data lifetime
    (Y_data), migration time (X), and CRQC horizon (Z). If
    `include_trust_horizon` is True, each asset also gets a client trust
    horizon (typically 60–80% of T_cert), so the refined identity
    condition applies.
    """
    if not (5 <= n <= 30):
        raise ValueError(f"n must be in [5, 30], got {n}")
    rng = np.random.default_rng(seed)
    assets: list[AssetRisk] = []
    for i in range(n):
        T_cert = float(rng.uniform(1.0, 25.0))
        Y_data = float(rng.uniform(2.0, 25.0))
        X = float(rng.uniform(1.0, 10.0))
        Z = float(rng.uniform(5.0, 20.0))
        trust = float(rng.uniform(0.6, 0.8) * T_cert) if include_trust_horizon else None
        assets.append(
            AssetRisk(
                name=f"A{i + 1}",
                T_cert=T_cert,
                Y_data=Y_data,
                X=X,
                Z=Z,
                client_trust_horizon=trust,
            )
        )
    return assets


# ───────────────────────────────────────────────────────────────
# Exp 1
# ───────────────────────────────────────────────────────────────


def run_nominal_decision(
    assets: Sequence[AssetRisk],
    metric: str = "min_margin",
) -> dict:
    """Experiment 1 — build the baseline migration order."""
    if not assets:
        raise ValueError("assets must not be empty")
    ranking = rank_assets(list(assets), metric=metric)
    margins = {
        a.name: {
            "M_cert": a.M_cert,
            "M_data": a.M_data,
            "M_refined": a.M_refined,
            "min_margin": a.min_margin,
        }
        for a in assets
    }
    return {"ranking": ranking, "margins": margins, "metric": metric}


# ───────────────────────────────────────────────────────────────
# Exp 2
# ───────────────────────────────────────────────────────────────


def run_parameter_uncertainty(
    assets: Sequence[AssetRisk],
    param: str,
    values: np.ndarray,
    metric: str = "min_margin",
) -> dict:
    """Experiment 2 — vary one parameter and track the ranking."""
    if param not in ("Z", "X", "T_cert", "Y_data"):
        raise ValueError(
            f"param must be 'Z', 'X', 'T_cert', or 'Y_data', got {param!r}"
        )
    if values.size == 0:
        raise ValueError("values must not be empty")

    nominal = rank_assets(list(assets), metric=metric)

    taus = np.zeros_like(values, dtype=float)
    overlaps = np.zeros_like(values, dtype=float)
    rankings: list[list[str]] = []

    for i, v in enumerate(values):
        perturbed_assets = [
            AssetRisk(
                name=a.name,
                T_cert=v if param == "T_cert" else a.T_cert,
                Y_data=v if param == "Y_data" else a.Y_data,
                X=v if param == "X" else a.X,
                Z=v if param == "Z" else a.Z,
                client_trust_horizon=a.client_trust_horizon,
            )
            for a in assets
        ]
        ranking_v = rank_assets(perturbed_assets, metric=metric)
        rankings.append(ranking_v)
        taus[i] = kendall_tau(nominal, ranking_v)
        overlaps[i] = top_k_overlap(nominal, ranking_v, k=min(3, len(nominal)))

    threshold: float | None = None
    below = taus < 0.8
    if below.any():
        threshold = float(values[int(np.argmax(below))])

    return {
        "param": param,
        "param_values": np.asarray(values, dtype=float),
        "taus": taus,
        "top_k_overlaps": overlaps,
        "threshold": threshold,
        "ranking_at_extremes": {"low": rankings[0], "high": rankings[-1]},
    }


# ───────────────────────────────────────────────────────────────
# Exp 3
# ───────────────────────────────────────────────────────────────


def run_joint_uncertainty(
    assets: Sequence[AssetRisk],
    n_samples: int = 10_000,
    correlation: np.ndarray | None = None,
    metric: str = "min_margin",
    seed: int = 20261205,
) -> dict:
    """Experiment 3 — Monte Carlo with correlated draws."""
    if n_samples <= 0:
        raise ValueError(f"n_samples must be > 0, got {n_samples}")

    rng = np.random.default_rng(seed)

    alea_dict: dict[str, Aleatory] = {}
    epis_dict: dict[str, Epistemic] = {}
    for a in assets:
        epis_dict[f"{a.name}_Z"] = Epistemic(
            name=f"{a.name}_Z", low=max(1.0, a.Z - 5.0), high=a.Z + 5.0
        )
        epis_dict[f"{a.name}_X"] = Epistemic(
            name=f"{a.name}_X", low=max(0.25, a.X * 0.5), high=a.X * 1.5
        )
        epis_dict[f"{a.name}_T_cert"] = Epistemic(
            name=f"{a.name}_T_cert", low=max(0.25, a.T_cert * 0.7), high=a.T_cert * 1.3
        )
        epis_dict[f"{a.name}_Y_data"] = Epistemic(
            name=f"{a.name}_Y_data", low=max(0.25, a.Y_data * 0.7), high=a.Y_data * 1.3
        )

    n_vars = 4 * len(assets)
    if correlation is not None:
        correlation = np.asarray(correlation, dtype=float)
        if correlation.shape != (n_vars, n_vars):
            raise ValueError(
                f"correlation must be ({n_vars}, {n_vars}), got {correlation.shape}"
            )

    samples = joint_sample(
        aleatory=alea_dict,
        epistemic=epis_dict,
        n_samples=n_samples,
        correlation=correlation,
        seed=seed,
    )

    nominal = rank_assets(list(assets), metric=metric)
    taus = np.zeros(n_samples, dtype=float)
    overlaps = np.zeros(n_samples, dtype=float)
    rankings: list[list[str]] = []

    for i in range(n_samples):
        perturbed = [
            AssetRisk(
                name=a.name,
                Z=float(samples[f"{a.name}_Z"][i]),
                X=float(samples[f"{a.name}_X"][i]),
                T_cert=float(samples[f"{a.name}_T_cert"][i]),
                Y_data=float(samples[f"{a.name}_Y_data"][i]),
                client_trust_horizon=a.client_trust_horizon,
            )
            for a in assets
        ]
        ranking_i = rank_assets(perturbed, metric=metric)
        rankings.append(ranking_i)
        taus[i] = kendall_tau(nominal, ranking_i)
        overlaps[i] = top_k_overlap(nominal, ranking_i, k=min(3, len(nominal)))

    flip_matrix = pairwise_flip_matrix(rankings)
    unchanged = sum(1 for r in rankings if r == nominal) / n_samples

    return {
        "ranking": nominal,
        "flip_matrix": flip_matrix,
        "taus": taus,
        "top_k_overlaps": overlaps,
        "mean_tau": float(taus.mean()),
        "mean_top_k": float(overlaps.mean()),
        "p_ranking_unchanged": float(unchanged),
    }


# ───────────────────────────────────────────────────────────────
# Exp 4 — FIXED: uses M_refined
# ───────────────────────────────────────────────────────────────


def run_decision_stability(
    assets: Sequence[AssetRisk],
    Z_range: tuple[float, float] = (5.0, 20.0),
    X_range: tuple[float, float] = (1.0, 10.0),
    resolution: int = 20,
    metric: str = "M_refined",
) -> dict:
    """
    Experiment 4 — Comparative Decision Stability Analysis.

    Compares:
        A: Classical M_cert = Z - (T_cert + X)
        B: Refined M_refined = min(client_trust_horizon, T_cert) - Z

    Both models use their original equations without modification.

    Metrics:
        - tau_cert_grid
        - tau_refined_grid
        - classification_flips_cert
        - classification_flips_refined
        - ranking_changed_cert
        - ranking_changed_refined
        - ranking_differs
    """

    if not assets:
        raise ValueError("assets must not be empty")
    if resolution < 2:
        raise ValueError(f"resolution must be >= 2, got {resolution}")
    if metric not in ("M_cert", "M_refined", "M_data", "min_margin"):
        raise ValueError(f"Unsupported metric: {metric!r}")
    if Z_range[0] >= Z_range[1]:
        raise ValueError("Z_range must be increasing")
    if X_range[0] >= X_range[1]:
        raise ValueError("X_range must be increasing")
    if len({a.name for a in assets}) != len(assets):
        raise ValueError("Asset names must be unique")

    # 1. Nominal rankings — use a common nominal reference point (Decision)
    # Each asset's Z and X are replaced by their means across the set,
    # so the nominal ranking is comparable to the grid rankings where
    # Z and X are shared.
    nominal_z = float(np.mean([a.Z for a in assets]))
    nominal_x = float(np.mean([a.X for a in assets]))

    nominal_assets = [
        AssetRisk(
            name=a.name,
            T_cert=a.T_cert,
            Y_data=a.Y_data,
            X=nominal_x,
            Z=nominal_z,
            client_trust_horizon=a.client_trust_horizon,
        )
        for a in assets
    ]

    nominal_cert = rank_assets(nominal_assets, metric="M_cert")
    nominal_refined = rank_assets(nominal_assets, metric="M_refined")

    nominal_cert_status = {a.name: a.M_cert < 0 for a in nominal_assets}
    nominal_refined_status = {a.name: a.M_refined < 0 for a in nominal_assets}

    # 2. Parameter grid
    Z_vals = np.linspace(Z_range[0], Z_range[1], resolution)
    X_vals = np.linspace(X_range[0], X_range[1], resolution)
    Z_grid, X_grid = np.meshgrid(Z_vals, X_vals)

    tau_cert_grid = np.zeros_like(Z_grid)
    tau_refined_grid = np.zeros_like(Z_grid)
    top_k_cert_grid = np.zeros_like(Z_grid)
    top_k_refined_grid = np.zeros_like(Z_grid)

    # 3. Counters
    classification_flips_cert = 0
    classification_flips_refined = 0
    ranking_changed_cert = 0
    ranking_changed_refined = 0
    ranking_differs = 0

    n_assets = len(assets)
    top_k = min(3, n_assets)

    # 4. Evaluate every (Z, X) cell
    for i in range(resolution):
        for j in range(resolution):
            Z_ij = float(Z_grid[i, j])
            X_ij = float(X_grid[i, j])

            perturbed = [
                AssetRisk(
                    name=a.name,
                    T_cert=a.T_cert,
                    Y_data=a.Y_data,
                    X=X_ij,
                    Z=Z_ij,
                    client_trust_horizon=a.client_trust_horizon,
                )
                for a in assets
            ]

            # A. Classical
            ranking_cert = rank_assets(perturbed, metric="M_cert")
            tau_cert_grid[i, j] = kendall_tau(nominal_cert, ranking_cert)
            top_k_cert_grid[i, j] = top_k_overlap(nominal_cert, ranking_cert, k=top_k)
            if ranking_cert != nominal_cert:
                ranking_changed_cert += 1

            # B. Refined
            ranking_refined = rank_assets(perturbed, metric="M_refined")
            tau_refined_grid[i, j] = kendall_tau(nominal_refined, ranking_refined)
            top_k_refined_grid[i, j] = top_k_overlap(nominal_refined, ranking_refined, k=top_k)
            if ranking_refined != nominal_refined:
                ranking_changed_refined += 1

            # C. Compare
            if ranking_cert != ranking_refined:
                ranking_differs += 1

            # D. Classification flips: M_cert
            for a in perturbed:
                if (a.M_cert < 0) != nominal_cert_status[a.name]:
                    classification_flips_cert += 1

            # E. Classification flips: M_refined
            for a in perturbed:
                if (a.M_refined < 0) != nominal_refined_status[a.name]:
                    classification_flips_refined += 1

    # 5. Threshold region (backward compatibility)
    if metric == "M_cert":
        tau_grid = tau_cert_grid
    else:
        tau_grid = tau_refined_grid

    threshold_zx = [
        (float(Z_grid[i, j]), float(X_grid[i, j]))
        for i in range(resolution)
        for j in range(resolution)
        if tau_grid[i, j] < 0.5
    ]

    total_cells = resolution * resolution
    total_asset_cells = total_cells * n_assets

    return {
        "Z_grid": Z_grid,
        "X_grid": X_grid,
        "tau_cert_grid": tau_cert_grid,
        "tau_refined_grid": tau_refined_grid,
        "tau_grid": tau_grid,
        "top_k_cert_grid": top_k_cert_grid,
        "top_k_refined_grid": top_k_refined_grid,
        "classification_flips_cert": classification_flips_cert,
        "classification_flips_refined": classification_flips_refined,
        "classification_flip_rate_cert": classification_flips_cert / total_asset_cells,
        "classification_flip_rate_refined": classification_flips_refined / total_asset_cells,
        "ranking_changed_cert": ranking_changed_cert,
        "ranking_changed_refined": ranking_changed_refined,
        "ranking_changed_rate_cert": ranking_changed_cert / total_cells,
        "ranking_changed_rate_refined": ranking_changed_refined / total_cells,
        "ranking_differs": ranking_differs,
        "ranking_differs_rate": ranking_differs / total_cells,
        "nominal_ranking_cert": nominal_cert,
        "nominal_ranking_refined": nominal_refined,
        "nominal_point": (nominal_z, nominal_x),
        "threshold_zx": threshold_zx,
        "resolution": resolution,
        "n_assets": n_assets,
        "total_cells": total_cells,
        "metric": metric,
    }
