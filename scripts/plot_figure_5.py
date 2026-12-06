#!/usr/bin/env python3
"""
Figure 5 — Joint Temporal-Operational Stability Map
of Classical and Refined Migration Decisions.

Panels:
    A. Classical Kendall τ (constant 1.0)
    B. Refined Kendall τ (constant 1.0)
    C1. Exposed count per cell — classical
    C2. Exposed count per cell — refined
    D. Classification disagreement between models per cell

Reads .npy files produced by Exp 4.
Does not modify monte_carlo.py.
"""

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from quantplan.monte_carlo import make_default_assets
from quantplan.mosca_stability import mosca_margin, mosca_margin_refined


# ─── Config ───
SEED = 20261205
N_ASSETS = 10
Z_RANGE = (5.0, 20.0)
X_RANGE = (1.0, 10.0)

# ─── Style ───
BG = "#07131f"
CYAN = "#72e5f4"
MINT = "#b9f36a"
AMBER = "#f6c969"
CORAL = "#ff826f"
WHITE = "#f3f8fa"
GRID = "#1e4358"

plt.style.use("dark_background")
plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "axes.edgecolor": CYAN,
    "axes.labelcolor": WHITE,
    "text.color": WHITE,
    "xtick.color": CYAN,
    "ytick.color": CYAN,
    "font.family": "monospace",
    "figure.dpi": 300,
    "savefig.dpi": 300,
})


def compute_exposed_counts(assets, Z_grid, X_grid):
    """Compute exposed counts per cell for both models."""
    n_Z, n_X = Z_grid.shape
    E_cert = np.zeros((n_Z, n_X), dtype=int)
    E_refined = np.zeros((n_Z, n_X), dtype=int)
    disagreement = np.zeros((n_Z, n_X), dtype=int)

    for i in range(n_Z):
        for j in range(n_X):
            Z_ij = Z_grid[i, j]
            X_ij = X_grid[i, j]
            for a in assets:
                m_cert = mosca_margin(a.T_cert, X_ij, Z_ij)
                m_ref = mosca_margin_refined(
                    a.T_cert, X_ij, Z_ij,
                    client_trust_horizon=a.client_trust_horizon,
                )
                cert_exposed = m_cert < 0
                ref_exposed = m_ref < 0
                if cert_exposed:
                    E_cert[i, j] += 1
                if ref_exposed:
                    E_refined[i, j] += 1
                if cert_exposed != ref_exposed:
                    disagreement[i, j] += 1

    return E_cert, E_refined, disagreement


def main():
    assets = make_default_assets(n=N_ASSETS, seed=SEED)

    # Load grids
    Z_grid = np.load("results/exp4/Z_grid.npy")
    X_grid = np.load("results/exp4/X_grid.npy")
    tau_cert = np.load("results/exp4/tau_cert_grid.npy")
    tau_refined = np.load("results/exp4/tau_refined_grid.npy")

    # Nominal point
    nominal_z = float(np.mean([a.Z for a in assets]))
    nominal_x = float(np.mean([a.X for a in assets]))

    # Compute exposed counts and disagreement
    E_cert, E_refined, disagreement = compute_exposed_counts(
        assets, Z_grid, X_grid
    )

    # ─── Figure ───
    fig = plt.figure(figsize=(18, 22))
    gs = fig.add_gridspec(3, 2, hspace=0.35, wspace=0.25)

    extent = [X_RANGE[0], X_RANGE[1], Z_RANGE[0], Z_RANGE[1]]
    # Note: Z_grid is (n_Z, n_X), so for imshow with extent
    # we transpose if needed. Z_grid[i,j] = Z, X_grid[i,j] = X.
    # Actually: Z_grid and X_grid are created via np.meshgrid(Z_vals, X_vals)
    # so shape is (n_X, n_Z), Z_grid[0] = Z_vals repeated, X_grid[:, 0] = X_vals.
    # For imshow, rows are usually y (Z), columns are x (X).
    # We need to transpose if the arrays are (n_X, n_Z).
    # Check shape:
    if Z_grid.shape[0] == len(X_RANGE) and False:
        pass
    # Simplify: use pcolormesh, which handles non-square shapes.

    # ─── Panel A: Classical τ ───
    ax_a = fig.add_subplot(gs[0, 0])
    im_a = ax_a.pcolormesh(X_grid, Z_grid, tau_cert, shading="auto",
                           cmap="viridis", vmin=0, vmax=1)
    ax_a.set_title("A. Classical Kendall τ (stable at 1.0)",
                   color=WHITE, fontsize=13, pad=12)
    ax_a.set_xlabel("X (migration time, years)", fontsize=11)
    ax_a.set_ylabel("Z (CRQC horizon, years)", fontsize=11)
    ax_a.scatter(nominal_x, nominal_z, s=100, c=WHITE, marker="o",
                 edgecolors="black", linewidths=1.5, zorder=5,
                 label=f"Nominal ({nominal_z:.2f}, {nominal_x:.2f})")
    ax_a.legend(loc="upper right", fontsize=9, facecolor=BG,
                edgecolor=GRID, framealpha=0.9)
    cb_a = fig.colorbar(im_a, ax=ax_a, fraction=0.046, pad=0.04)
    cb_a.set_label("Kendall τ", color=WHITE)
    cb_a.ax.tick_params(colors=WHITE)
    ax_a.text(0.02, 0.97, f"min={tau_cert.min():.3f} max={tau_cert.max():.3f}",
              transform=ax_a.transAxes, fontsize=9, color=WHITE,
              va="top", ha="left")

    # ─── Panel B: Refined τ ───
    ax_b = fig.add_subplot(gs[0, 1])
    im_b = ax_b.pcolormesh(X_grid, Z_grid, tau_refined, shading="auto",
                           cmap="viridis", vmin=0, vmax=1)
    ax_b.set_title("B. Refined Kendall τ (stable at 1.0)",
                   color=WHITE, fontsize=13, pad=12)
    ax_b.set_xlabel("X (migration time, years)", fontsize=11)
    ax_b.set_ylabel("Z (CRQC horizon, years)", fontsize=11)
    ax_b.scatter(nominal_x, nominal_z, s=100, c=WHITE, marker="o",
                 edgecolors="black", linewidths=1.5, zorder=5)
    cb_b = fig.colorbar(im_b, ax=ax_b, fraction=0.046, pad=0.04)
    cb_b.set_label("Kendall τ", color=WHITE)
    cb_b.ax.tick_params(colors=WHITE)
    ax_b.text(0.02, 0.97, f"min={tau_refined.min():.3f} max={tau_refined.max():.3f}",
              transform=ax_b.transAxes, fontsize=9, color=WHITE,
              va="top", ha="left")

    # ─── Panel C1: Exposed count — classical ───
    ax_c1 = fig.add_subplot(gs[1, 0])
    im_c1 = ax_c1.pcolormesh(X_grid, Z_grid, E_cert, shading="auto",
                             cmap="magma", vmin=0, vmax=N_ASSETS)
    ax_c1.set_title("C1. Exposed Count — Classical",
                    color=WHITE, fontsize=13, pad=12)
    ax_c1.set_xlabel("X (migration time, years)", fontsize=11)
    ax_c1.set_ylabel("Z (CRQC horizon, years)", fontsize=11)
    ax_c1.scatter(nominal_x, nominal_z, s=100, c=WHITE, marker="o",
                  edgecolors="black", linewidths=1.5, zorder=5)
    cb_c1 = fig.colorbar(im_c1, ax=ax_c1, fraction=0.046, pad=0.04)
    cb_c1.set_label("# exposed (of 10)", color=WHITE)
    cb_c1.ax.tick_params(colors=WHITE)
    ax_c1.text(0.02, 0.97, f"mean={E_cert.mean():.2f}",
               transform=ax_c1.transAxes, fontsize=9, color=WHITE,
               va="top", ha="left")

    # ─── Panel C2: Exposed count — refined ───
    ax_c2 = fig.add_subplot(gs[1, 1])
    im_c2 = ax_c2.pcolormesh(X_grid, Z_grid, E_refined, shading="auto",
                             cmap="magma", vmin=0, vmax=N_ASSETS)
    ax_c2.set_title("C2. Exposed Count — Refined",
                    color=WHITE, fontsize=13, pad=12)
    ax_c2.set_xlabel("X (migration time, years)", fontsize=11)
    ax_c2.set_ylabel("Z (CRQC horizon, years)", fontsize=11)
    ax_c2.scatter(nominal_x, nominal_z, s=100, c=WHITE, marker="o",
                  edgecolors="black", linewidths=1.5, zorder=5)
    cb_c2 = fig.colorbar(im_c2, ax=ax_c2, fraction=0.046, pad=0.04)
    cb_c2.set_label("# exposed (of 10)", color=WHITE)
    cb_c2.ax.tick_params(colors=WHITE)
    ax_c2.text(0.02, 0.97, f"mean={E_refined.mean():.2f}",
               transform=ax_c2.transAxes, fontsize=9, color=WHITE,
               va="top", ha="left")

    # ─── Panel D: Classification disagreement ───
    ax_d = fig.add_subplot(gs[2, :])
    im_d = ax_d.pcolormesh(X_grid, Z_grid, disagreement, shading="auto",
                           cmap="plasma", vmin=0, vmax=N_ASSETS)
    ax_d.set_title(
        "D. Classification Disagreement per Cell (|E_cert − E_refined| via per-asset comparison)",
        color=WHITE, fontsize=13, pad=12,
    )
    ax_d.set_xlabel("X (migration time, years)", fontsize=11)
    ax_d.set_ylabel("Z (CRQC horizon, years)", fontsize=11)
    ax_d.scatter(nominal_x, nominal_z, s=120, c=CORAL, marker="o",
                 edgecolors="black", linewidths=1.5, zorder=5,
                 label=f"Nominal ({nominal_z:.2f}, {nominal_x:.2f})")
    ax_d.legend(loc="upper right", fontsize=10, facecolor=BG,
                edgecolor=GRID, framealpha=0.9)
    cb_d = fig.colorbar(im_d, ax=ax_d, fraction=0.02, pad=0.02)
    cb_d.set_label("# assets classified differently", color=WHITE)
    cb_d.ax.tick_params(colors=WHITE)
    ax_d.text(0.02, 0.97, f"mean={disagreement.mean():.2f} / {N_ASSETS}",
              transform=ax_d.transAxes, fontsize=10, color=WHITE,
              va="top", ha="left")

    # ─── Suptitle ───
    fig.suptitle(
        "Figure 5. Joint Temporal–Operational Stability Map of "
        "Classical and Refined Migration Decisions",
        fontsize=15, color=WHITE, y=0.995,
    )

    # ─── Watermark ───
    fig.text(
        0.99, 0.005, "QuantPlan · v0.1.0 · Exp 4 · Comparative Stability",
        ha="right", va="bottom", color=CYAN, fontsize=8, alpha=0.7,
    )

    # ─── Save ───
    out_dir = Path("results/figures")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "Figure_05_QuantPlan_Stability_Threshold.png"
    plt.savefig(out_path, facecolor=BG, bbox_inches="tight")
    plt.close()
    print(f"✅ Saved: {out_path}")

    # ─── Numerical summary ───
    summary = {
        "tau_cert": {
            "min": float(tau_cert.min()),
            "max": float(tau_cert.max()),
            "mean": float(tau_cert.mean()),
            "std": float(tau_cert.std()),
        },
        "tau_refined": {
            "min": float(tau_refined.min()),
            "max": float(tau_refined.max()),
            "mean": float(tau_refined.mean()),
            "std": float(tau_refined.std()),
        },
        "exposed_count_cert": {
            "mean": float(E_cert.mean()),
            "min": int(E_cert.min()),
            "max": int(E_cert.max()),
            "total_asset_exposed": int(E_cert.sum()),
        },
        "exposed_count_refined": {
            "mean": float(E_refined.mean()),
            "min": int(E_refined.min()),
            "max": int(E_refined.max()),
            "total_asset_exposed": int(E_refined.sum()),
        },
        "classification_disagreement": {
            "mean": float(disagreement.mean()),
            "min": int(disagreement.min()),
            "max": int(disagreement.max()),
            "total_asset_cells": int(disagreement.sum()),
            "rate_of_asset_cells": float(disagreement.sum() / (disagreement.size * N_ASSETS)),
        },
        "nominal_point": {"Z": nominal_z, "X": nominal_x},
        "n_assets": N_ASSETS,
        "resolution": int(Z_grid.shape[0]),
    }
    out_json = Path("results/exp4/figure_5_summary.json")
    out_json.write_text(json.dumps(summary, indent=2))
    print(f"✅ Saved: {out_json}")
    print()
    print("=" * 70)
    print("FIGURE 5 — NUMERICAL SUMMARY")
    print("=" * 70)
    print(f"tau_cert:    min={summary['tau_cert']['min']:.3f}  max={summary['tau_cert']['max']:.3f}")
    print(f"tau_refined: min={summary['tau_refined']['min']:.3f}  max={summary['tau_refined']['max']:.3f}")
    print(f"E_cert:      mean={summary['exposed_count_cert']['mean']:.2f}/10")
    print(f"E_refined:   mean={summary['exposed_count_refined']['mean']:.2f}/10")
    print(f"Disagreement: mean={summary['classification_disagreement']['mean']:.2f}/10  "
          f"(total asset-cells: {summary['classification_disagreement']['total_asset_cells']})")


if __name__ == "__main__":
    main()
