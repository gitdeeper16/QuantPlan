"""
QuantPlan — The four experiments (Decision 5).

This module is the operational layer that wires together the Monte Carlo
engine and writes structured results to disk. Each experiment produces
JSON and NumPy files that the paper's figures will consume.

Experiments:
    Exp 1 — Nominal Decision (baseline ranking).
    Exp 2 — Parameter Uncertainty (vary Z, X, T_cert individually).
    Exp 3 — Joint Uncertainty (Monte Carlo, 10,000 samples).
    Exp 4 — Decision Stability (map over the (Z, X) plane).

Author: Samir Baladi
Version: 0.1.0
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence

import numpy as np

from quantplan.monte_carlo import (
    make_default_assets,
    run_nominal_decision,
    run_parameter_uncertainty,
    run_joint_uncertainty,
    run_decision_stability,
)
from quantplan.mosca_stability import AssetRisk


__all__ = [
    "run_experiment_1",
    "run_experiment_2",
    "run_experiment_3",
    "run_experiment_4",
    "run_all_experiments",
]


# ───────────────────────────────────────────────────────────────
# Helpers
# ───────────────────────────────────────────────────────────────


def _ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def _json_safe(obj):
    """
    Recursively convert NumPy scalars/arrays and tuples to JSON-safe types.
    """
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(x) for x in obj]
    return obj


def _save_json(path: Path, data) -> None:
    path.write_text(json.dumps(_json_safe(data), indent=2))


# ───────────────────────────────────────────────────────────────
# Experiment 1 — Nominal Decision
# ───────────────────────────────────────────────────────────────


def run_experiment_1(
    assets: Sequence[AssetRisk],
    output_dir: str | Path = "results/exp1",
) -> dict:
    """
    Experiment 1 — build the baseline migration order.

    Saves:
        ranking.json — ordered list of asset names.
        margins.json — M_cert, M_data, min_margin per asset.
        summary.json — counts of exposed vs safe.

    Parameters
    ----------
    assets : sequence of AssetRisk
    output_dir : str or Path

    Returns
    -------
    dict — the in-memory result (same contents as the saved files).
    """
    out = _ensure_dir(Path(output_dir))
    result = run_nominal_decision(assets)

    _save_json(out / "ranking.json", result["ranking"])
    _save_json(out / "margins.json", result["margins"])

    margins = result["margins"]
    n_exposed = sum(1 for m in margins.values() if m["min_margin"] < 0)
    n_safe = len(margins) - n_exposed

    summary = {
        "metric": result["metric"],
        "n_assets": len(margins),
        "n_exposed": int(n_exposed),
        "n_safe": int(n_safe),
        "mean_M_cert": float(np.mean([m["M_cert"] for m in margins.values()])),
        "mean_M_data": float(np.mean([m["M_data"] for m in margins.values()])),
    }
    _save_json(out / "summary.json", summary)

    return {"ranking": result["ranking"], "margins": margins, "summary": summary}


# ───────────────────────────────────────────────────────────────
# Experiment 2 — Parameter Uncertainty
# ───────────────────────────────────────────────────────────────


def run_experiment_2(
    assets: Sequence[AssetRisk],
    output_dir: str | Path = "results/exp2",
    n_points: int = 30,
) -> dict:
    """
    Experiment 2 — vary Z, X, T_cert individually.

    For each parameter, sweeps a plausible range and records Kendall's τ
    at each value. Saves one JSON file per parameter plus a summary.

    Parameters
    ----------
    assets : sequence of AssetRisk
    output_dir : str or Path
    n_points : int, default 30

    Returns
    -------
    dict with one entry per parameter.
    """
    out = _ensure_dir(Path(output_dir))

    sweeps = {
        "Z": np.linspace(5.0, 20.0, n_points),
        "X": np.linspace(1.0, 10.0, n_points),
        "T_cert": np.linspace(1.0, 30.0, n_points),
    }

    results: dict[str, dict] = {}
    summary: dict[str, dict] = {}

    for param, values in sweeps.items():
        r = run_parameter_uncertainty(assets, param, values)
        results[param] = r

        _save_json(out / f"{param}.json", {
            "param": r["param"],
            "param_values": r["param_values"].tolist(),
            "taus": r["taus"].tolist(),
            "top_k_overlaps": r["top_k_overlaps"].tolist(),
            "threshold": r["threshold"],
            "ranking_at_extremes": r["ranking_at_extremes"],
        })

        summary[param] = {
            "threshold": r["threshold"],
            "min_tau": float(r["taus"].min()),
            "max_tau": float(r["taus"].max()),
            "range": [float(values[0]), float(values[-1])],
        }

    _save_json(out / "summary.json", summary)
    return results


# ───────────────────────────────────────────────────────────────
# Experiment 3 — Joint Uncertainty
# ───────────────────────────────────────────────────────────────


def run_experiment_3(
    assets: Sequence[AssetRisk],
    output_dir: str | Path = "results/exp3",
    n_samples: int = 10_000,
    seed: int = 20261205,
) -> dict:
    """
    Experiment 3 — Monte Carlo with independent parameter draws.

    Saves:
        taus.npy        — Kendall's τ per simulation.
        top_k.npy       — Top-3 overlap per simulation.
        flip_matrix.json — pairwise flip probabilities.
        summary.json    — mean τ, mean top-k, p_unchanged.

    Parameters
    ----------
    assets : sequence of AssetRisk
    output_dir : str or Path
    n_samples : int, default 10_000
    seed : int

    Returns
    -------
    dict
    """
    out = _ensure_dir(Path(output_dir))

    result = run_joint_uncertainty(
        assets, n_samples=n_samples, seed=seed
    )

    np.save(out / "taus.npy", result["taus"])
    np.save(out / "top_k.npy", result["top_k_overlaps"])

    # Flatten flip matrix to a JSON-friendly list of records.
    flip_records = [
        {"a": a, "b": b, "p": p} for (a, b), p in result["flip_matrix"].items()
    ]
    _save_json(out / "flip_matrix.json", flip_records)

    summary = {
        "n_samples": int(n_samples),
        "mean_tau": result["mean_tau"],
        "mean_top_k": result["mean_top_k"],
        "p_ranking_unchanged": result["p_ranking_unchanged"],
        "nominal_ranking": result["ranking"],
    }
    _save_json(out / "summary.json", summary)

    return {
        "taus": result["taus"],
        "top_k": result["top_k_overlaps"],
        "flip_matrix": result["flip_matrix"],
        "summary": summary,
    }


# ───────────────────────────────────────────────────────────────
# Experiment 4 — Decision Stability
# ───────────────────────────────────────────────────────────────


def run_experiment_4(
    assets: Sequence[AssetRisk],
    output_dir: str | Path = "results/exp4",
    resolution: int = 20,
    Z_range: tuple[float, float] = (5.0, 20.0),
    X_range: tuple[float, float] = (1.0, 10.0),
) -> dict:
    """
    Experiment 4 — Comparative Stability Analysis.

    Saves:
        Z_grid.npy, X_grid.npy
        tau_cert_grid.npy, tau_refined_grid.npy
        top_k_cert_grid.npy, top_k_refined_grid.npy
        summary.json (all counts + rates)
        nominal_rankings.json
    """
    out = _ensure_dir(Path(output_dir))

    result = run_decision_stability(
        assets,
        Z_range=Z_range,
        X_range=X_range,
        resolution=resolution,
    )

    np.save(out / "Z_grid.npy", result["Z_grid"])
    np.save(out / "X_grid.npy", result["X_grid"])
    np.save(out / "tau_cert_grid.npy", result["tau_cert_grid"])
    np.save(out / "tau_refined_grid.npy", result["tau_refined_grid"])
    np.save(out / "tau_grid.npy", result["tau_grid"])  # backward compat
    np.save(out / "top_k_cert_grid.npy", result["top_k_cert_grid"])
    np.save(out / "top_k_refined_grid.npy", result["top_k_refined_grid"])

    summary = {
        "metric": result["metric"],
        "resolution": result["resolution"],
        "n_assets": result["n_assets"],
        "total_cells": result["total_cells"],
        "classification_flips_cert": result["classification_flips_cert"],
        "classification_flips_refined": result["classification_flips_refined"],
        "classification_flip_rate_cert": result["classification_flip_rate_cert"],
        "classification_flip_rate_refined": result["classification_flip_rate_refined"],
        "ranking_changed_cert": result["ranking_changed_cert"],
        "ranking_changed_refined": result["ranking_changed_refined"],
        "ranking_changed_rate_cert": result["ranking_changed_rate_cert"],
        "ranking_changed_rate_refined": result["ranking_changed_rate_refined"],
        "ranking_differs": result["ranking_differs"],
        "ranking_differs_rate": result["ranking_differs_rate"],
        "nominal_point": {
            "Z": result["nominal_point"][0],
            "X": result["nominal_point"][1],
        },
    }
    _save_json(out / "summary.json", summary)
    _save_json(out / "nominal_rankings.json", {
        "cert": result["nominal_ranking_cert"],
        "refined": result["nominal_ranking_refined"],
    })
    _save_json(out / "threshold_zx.json", result["threshold_zx"])
    _save_json(
        out / "nominal_point.json",
        {"Z": result["nominal_point"][0], "X": result["nominal_point"][1]},
    )

    # Backward-compatible alias for run_all_experiments
    result["n_threshold_points"] = len(result["threshold_zx"])

    return result

def run_all_experiments(
    assets: Sequence[AssetRisk] | None = None,
    output_dir: str | Path = "results",
    n_assets: int = 10,
    seed: int = 20261205,
) -> dict:
    """
    Run all four experiments and save results under `output_dir`.

    Parameters
    ----------
    assets : sequence of AssetRisk, optional
        If None, generate `n_assets` default assets.
    output_dir : str or Path
    n_assets : int, default 10
    seed : int

    Returns
    -------
    dict with keys 'exp1', 'exp2', 'exp3', 'exp4'.
    """
    if assets is None:
        assets = make_default_assets(n=n_assets, seed=seed)

    root = _ensure_dir(Path(output_dir))

    print(f"Running 4 experiments on {len(assets)} assets...")

    exp1 = run_experiment_1(assets, output_dir=root / "exp1")
    print(f"  ✅ Exp 1 done: {exp1['summary']['n_exposed']} exposed "
          f"/ {exp1['summary']['n_safe']} safe")

    exp2 = run_experiment_2(assets, output_dir=root / "exp2")
    print(f"  ✅ Exp 2 done: 3 parameter sweeps")

    exp3 = run_experiment_3(assets, output_dir=root / "exp3", seed=seed)
    print(f"  ✅ Exp 3 done: mean τ = {exp3['summary']['mean_tau']:.3f}")

    exp4 = run_experiment_4(assets, output_dir=root / "exp4")
    print(f"  ✅ Exp 4 done: {exp4['n_threshold_points']} threshold points")

    return {
        "exp1": exp1,
        "exp2": exp2,
        "exp3": exp3,
        "exp4": exp4,
    }
