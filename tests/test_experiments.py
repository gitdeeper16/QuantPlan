"""
Tests for src/quantplan/experiments.py.
"""

import json
from pathlib import Path

import numpy as np
import pytest

from quantplan.experiments import (
    run_experiment_1,
    run_experiment_2,
    run_experiment_3,
    run_experiment_4,
    run_all_experiments,
)
from quantplan.monte_carlo import make_default_assets


@pytest.fixture
def assets():
    return make_default_assets(n=5, seed=42)


@pytest.fixture
def tmp_results(tmp_path):
    return tmp_path / "results"


# ─── Exp 1 ───


def test_experiment_1_writes_files(assets, tmp_results):
    run_experiment_1(assets, output_dir=tmp_results / "exp1")
    out = tmp_results / "exp1"
    assert (out / "ranking.json").exists()
    assert (out / "margins.json").exists()
    assert (out / "summary.json").exists()


def test_experiment_1_summary_valid(assets, tmp_results):
    result = run_experiment_1(assets, output_dir=tmp_results / "exp1")
    s = result["summary"]
    assert s["n_assets"] == 5
    assert s["n_exposed"] + s["n_safe"] == 5


def test_experiment_1_ranking_matches_assets(assets, tmp_results):
    result = run_experiment_1(assets, output_dir=tmp_results / "exp1")
    assert set(result["ranking"]) == {a.name for a in assets}


# ─── Exp 2 ───


def test_experiment_2_writes_files(assets, tmp_results):
    run_experiment_2(assets, output_dir=tmp_results / "exp2", n_points=10)
    out = tmp_results / "exp2"
    assert (out / "Z.json").exists()
    assert (out / "X.json").exists()
    assert (out / "T_cert.json").exists()
    assert (out / "summary.json").exists()


def test_experiment_2_results_shapes(assets, tmp_results):
    result = run_experiment_2(assets, output_dir=tmp_results / "exp2", n_points=10)
    assert set(result.keys()) == {"Z", "X", "T_cert"}
    for param in result:
        assert result[param]["taus"].shape == (10,)


def test_experiment_2_summary_has_thresholds(assets, tmp_results):
    run_experiment_2(assets, output_dir=tmp_results / "exp2", n_points=10)
    summary = json.loads((tmp_results / "exp2" / "summary.json").read_text())
    assert set(summary.keys()) == {"Z", "X", "T_cert"}
    for param in summary:
        assert "threshold" in summary[param]
        assert "min_tau" in summary[param]


# ─── Exp 3 ───


def test_experiment_3_writes_files(assets, tmp_results):
    run_experiment_3(assets, output_dir=tmp_results / "exp3", n_samples=200)
    out = tmp_results / "exp3"
    assert (out / "taus.npy").exists()
    assert (out / "top_k.npy").exists()
    assert (out / "flip_matrix.json").exists()
    assert (out / "summary.json").exists()


def test_experiment_3_taus_shape(assets, tmp_results):
    result = run_experiment_3(
        assets, output_dir=tmp_results / "exp3", n_samples=200
    )
    assert result["taus"].shape == (200,)


def test_experiment_3_summary_valid(assets, tmp_results):
    result = run_experiment_3(
        assets, output_dir=tmp_results / "exp3", n_samples=200
    )
    s = result["summary"]
    assert 0.0 <= s["mean_tau"] <= 1.0
    assert 0.0 <= s["p_ranking_unchanged"] <= 1.0


# ─── Exp 4 ───


def test_experiment_4_writes_files(assets, tmp_results):
    run_experiment_4(assets, output_dir=tmp_results / "exp4", resolution=5)
    out = tmp_results / "exp4"
    assert (out / "Z_grid.npy").exists()
    assert (out / "X_grid.npy").exists()
    assert (out / "tau_grid.npy").exists()
    assert (out / "nominal_point.json").exists()
    assert (out / "threshold_zx.json").exists()


def test_experiment_4_shapes(assets, tmp_results):
    result = run_experiment_4(
        assets, output_dir=tmp_results / "exp4", resolution=5
    )
    assert result["tau_grid"].shape == (5, 5)


# ─── run_all ───


def test_run_all_experiments(tmp_results):
    result = run_all_experiments(
        output_dir=tmp_results, n_assets=5, seed=42
    )
    assert set(result.keys()) == {"exp1", "exp2", "exp3", "exp4"}
    # Check that all subdirectories exist.
    for sub in ("exp1", "exp2", "exp3", "exp4"):
        assert (tmp_results / sub).is_dir()


def test_run_all_experiments_custom_assets(assets, tmp_results):
    result = run_all_experiments(assets=assets, output_dir=tmp_results, seed=42)
    assert result["exp1"]["summary"]["n_assets"] == len(assets)
