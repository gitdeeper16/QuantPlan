#!/usr/bin/env python3
"""
QuantPlan — Figures 1-4 generator.

Reads existing results (no re-computation of experiments).

Figures:
    1. Nominal margins (Classical vs Refined), sorted by min_margin.
    2. Sensitivity of Kendall's τ across Z, X, T_cert.
    3. Pairwise Ranking Probability Matrix M_ij = P(A_i precedes A_j).
    4. Pairwise Ranking Instability F_ij = min(P_ij, P_ji).

Figure 6 (Value of Information) is NOT produced here — pending definition.

Author: Samir Baladi
Version: 0.1.0
"""

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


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


# ─────────────────────────────────────────────
# Loaders
# ─────────────────────────────────────────────


def load_exp1():
    margins = json.loads(Path("results/exp1/margins.json").read_text())
    ranking = json.loads(Path("results/exp1/ranking.json").read_text())
    return margins, ranking


def load_exp2():
    out = {}
    for param in ("Z", "X", "T_cert"):
        out[param] = json.loads(Path(f"results/exp2/{param}.json").read_text())
    summary = json.loads(Path("results/exp2/summary.json").read_text())
    return out, summary


def load_exp3():
    flip = json.loads(Path("results/exp3/flip_matrix.json").read_text())
    summary = json.loads(Path("results/exp3/summary.json").read_text())
    return flip, summary


# ─────────────────────────────────────────────
# Validations
# ─────────────────────────────────────────────


def validate_flip_matrix(flip_records, expected_assets):
    """
    Verify structural integrity of the flip probability records.

    Rules:
        - Exactly n*(n-1)/2 unique pairs.
        - Each pair appears once (with either orientation).
        - All assets are known.
        - 0 <= p <= 1.
    """
    if not isinstance(flip_records, list):
        raise ValueError("flip_matrix must be a list")
    n = len(expected_assets)
    expected = n * (n - 1) // 2
    if len(flip_records) != expected:
        raise ValueError(
            f"expected {expected} unique pairs, got {len(flip_records)}"
        )

    seen_pairs = set()
    for rec in flip_records:
        a, b, p = rec["a"], rec["b"], rec["p"]
        if a not in expected_assets:
            raise ValueError(f"unknown asset: {a}")
        if b not in expected_assets:
            raise ValueError(f"unknown asset: {b}")
        if a == b:
            raise ValueError(f"self-pair not allowed: {a}")
        key = frozenset({a, b})
        if key in seen_pairs:
            raise ValueError(f"duplicate pair: {a},{b}")
        seen_pairs.add(key)
        if not (0.0 <= p <= 1.0):
            raise ValueError(f"p out of [0,1]: {a},{b}={p}")
    return True


# ─────────────────────────────────────────────
# Figure 1 — Nominal margins
# ─────────────────────────────────────────────


def plot_figure_1():
    margins, nominal_ranking = load_exp1()

    # Sort assets by min_margin (most negative first = most urgent)
    sorted_assets = sorted(
        margins.keys(), key=lambda a: margins[a]["min_margin"]
    )

    m_cert = [margins[a]["M_cert"] for a in sorted_assets]
    m_ref = [margins[a]["M_refined"] for a in sorted_assets]
    m_min = [margins[a]["min_margin"] for a in sorted_assets]

    fig, ax = plt.subplots(figsize=(14, 7))
    x = np.arange(len(sorted_assets))
    width = 0.38

    ax.bar(x - width / 2, m_cert, width, color=CYAN, alpha=0.9,
           label="M_cert (classical)")
    ax.bar(x + width / 2, m_ref, width, color=AMBER, alpha=0.9,
           label="M_refined (refined)")

    # Overlay min_margin as black dots.
    ax.scatter(x, m_min, color=WHITE, s=60, zorder=5,
               edgecolors="black", linewidths=1.2,
               label="min_margin (used for ranking)")

    ax.axhline(0, color=CORAL, linewidth=1.2, linestyle="--",
               label="M = 0 (exposure boundary)")

    ax.set_xticks(x)
    ax.set_xticklabels(sorted_assets, rotation=0)
    ax.set_xlabel("Asset (sorted by min_margin, most urgent first)", fontsize=12)
    ax.set_ylabel("Mosca margin (years)", fontsize=12)
    ax.set_title(
        "Figure 1. Nominal Margin Comparison — Classical vs Refined "
        "(sorted by min_margin)",
        fontsize=13, pad=14,
    )
    ax.legend(loc="upper right", fontsize=10, facecolor=BG,
              edgecolor=GRID, framealpha=0.9)
    ax.grid(True, axis="y", color=GRID, alpha=0.4, linewidth=0.6)

    fig.text(0.99, 0.01, "QuantPlan · v0.1.0 · Exp 1",
             ha="right", va="bottom", color=CYAN, fontsize=8, alpha=0.7)

    out = Path("results/figures/Figure_01_QuantPlan_Nominal_Decision.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, facecolor=BG, bbox_inches="tight")
    plt.close()
    print(f"✅ {out}")


# ─────────────────────────────────────────────
# Figure 2 — Sensitivity of Kendall's τ
# ─────────────────────────────────────────────


def plot_figure_2():
    data, summary = load_exp2()

    fig, axes = plt.subplots(1, 3, figsize=(18, 6), sharey=True)

    for ax, param in zip(axes, ("Z", "X", "T_cert")):
        d = data[param]
        vals = np.array(d["param_values"])
        taus = np.array(d["taus"])

        ax.plot(vals, taus, color=CYAN, linewidth=2.2)

        # Threshold line
        ax.axhline(0.8, color=MINT, linewidth=1.2, linestyle="--",
                   alpha=0.8, label="τ = 0.8 (stability)")

        # Highlight threshold crossing if any.
        threshold = summary[param]["threshold"]
        if threshold is not None:
            ax.axvline(threshold, color=CORAL, linewidth=1.2,
                       linestyle=":", alpha=0.9,
                       label=f"threshold = {threshold:.2f}")

        ax.set_title(f"{param} ∈ [{vals.min():.1f}, {vals.max():.1f}]",
                     fontsize=13, pad=12)
        ax.set_xlabel(f"{param} (years)", fontsize=11)
        ax.set_ylim(-0.05, 1.05)
        ax.grid(True, color=GRID, alpha=0.4, linewidth=0.6)
        ax.legend(loc="lower right", fontsize=9, facecolor=BG,
                  edgecolor=GRID, framealpha=0.9)

    axes[0].set_ylabel("Kendall's τ vs nominal", fontsize=12)

    fig.suptitle(
        "Figure 2. Sensitivity of Kendall's τ — Z and X produced no variation; "
        "T_cert varied.",
        fontsize=13, y=1.02,
    )
    fig.text(0.99, 0.01, "QuantPlan · v0.1.0 · Exp 2",
             ha="right", va="bottom", color=CYAN, fontsize=8, alpha=0.7)

    plt.tight_layout()
    out = Path("results/figures/Figure_02_QuantPlan_Parameter_Sensitivity.png")
    plt.savefig(out, facecolor=BG, bbox_inches="tight")
    plt.close()
    print(f"✅ {out}")


# ─────────────────────────────────────────────
# Figure 3 — Pairwise Ranking Probability Matrix
# ─────────────────────────────────────────────


def plot_figure_3():
    flip_records, summary = load_exp3()
    nominal_ranking = summary["nominal_ranking"]

    validate_flip_matrix(flip_records, set(nominal_ranking))

    # Build M_ij = P(A_i precedes A_j)
    n = len(nominal_ranking)
    M = np.full((n, n), 0.5, dtype=float)
    idx = {a: i for i, a in enumerate(nominal_ranking)}

    for rec in flip_records:
        i = idx[rec["a"]]
        j = idx[rec["b"]]
        p = float(rec["p"])
        M[i, j] = p
        M[j, i] = 1.0 - p

    # Verify
    for i in range(n):
        assert M[i, i] == 0.5
        for j in range(n):
            if i != j:
                assert abs(M[i, j] + M[j, i] - 1.0) < 1e-9

    fig, ax = plt.subplots(figsize=(10, 9))
    im = ax.imshow(M, cmap="RdBu_r", vmin=0, vmax=1, aspect="equal")
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels(nominal_ranking, rotation=45, ha="right")
    ax.set_yticklabels(nominal_ranking)
    ax.set_xlabel("Asset j (column)", fontsize=12)
    ax.set_ylabel("Asset i (row)", fontsize=12)
    ax.set_title(
        "Figure 3. Pairwise Ranking Probability Matrix M_ij = P(A_i precedes A_j)\n"
        "(blue = row precedes column; red = column precedes row; white = 0.5)",
        fontsize=12, pad=14,
    )

    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cb.set_label("P(A_i precedes A_j)", color=WHITE)
    cb.ax.tick_params(colors=WHITE)

    fig.text(0.99, 0.01, "QuantPlan · v0.1.0 · Exp 3",
             ha="right", va="bottom", color=CYAN, fontsize=8, alpha=0.7)

    plt.tight_layout()
    out = Path("results/figures/Figure_03_QuantPlan_Joint_Distribution.png")
    plt.savefig(out, facecolor=BG, bbox_inches="tight")
    plt.close()
    print(f"✅ {out}")


# ─────────────────────────────────────────────
# Figure 4 — Pairwise Ranking Instability
# ─────────────────────────────────────────────


def plot_figure_4():
    flip_records, summary = load_exp3()
    nominal_ranking = summary["nominal_ranking"]

    validate_flip_matrix(flip_records, set(nominal_ranking))

    n = len(nominal_ranking)
    # Build P_ij, then F_ij = min(P_ij, P_ji)
    P = np.full((n, n), 0.5, dtype=float)
    idx = {a: i for i, a in enumerate(nominal_ranking)}

    for rec in flip_records:
        i = idx[rec["a"]]
        j = idx[rec["b"]]
        p = float(rec["p"])
        P[i, j] = p
        P[j, i] = 1.0 - p

    F = np.minimum(P, P.T)
    np.fill_diagonal(F, 0.0)

    # Verify
    assert np.allclose(F, F.T), "F must be symmetric"
    assert np.allclose(np.diag(F), 0.0), "F diagonal must be 0"
    assert F.min() >= 0.0 and F.max() <= 0.5, "F must be in [0, 0.5]"

    fig, ax = plt.subplots(figsize=(10, 9))
    im = ax.imshow(F, cmap="viridis", vmin=0, vmax=0.5, aspect="equal")
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels(nominal_ranking, rotation=45, ha="right")
    ax.set_yticklabels(nominal_ranking)
    ax.set_xlabel("Asset j", fontsize=12)
    ax.set_ylabel("Asset i", fontsize=12)
    ax.set_title(
        "Figure 4. Pairwise Ranking Instability F_ij = min(P_ij, P_ji)\n"
        "(dark = stable preference; yellow = maximum pairwise uncertainty)",
        fontsize=12, pad=14,
    )

    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cb.set_label("Flip probability", color=WHITE)
    cb.ax.tick_params(colors=WHITE)

    # Annotate max value.
    ax.text(0.02, 0.98, f"max = {F.max():.3f}",
            transform=ax.transAxes, fontsize=10, color=WHITE,
            va="top", ha="left")

    fig.text(0.99, 0.01, "QuantPlan · v0.1.0 · Exp 3",
             ha="right", va="bottom", color=CYAN, fontsize=8, alpha=0.7)

    plt.tight_layout()
    out = Path("results/figures/Figure_04_QuantPlan_Decision_Flip_Probability.png")
    plt.savefig(out, facecolor=BG, bbox_inches="tight")
    plt.close()
    print(f"✅ {out}")


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────


def main():
    Path("results/figures").mkdir(parents=True, exist_ok=True)

    print("Generating Figures 1-4...")
    plot_figure_1()
    plot_figure_2()
    plot_figure_3()
    plot_figure_4()
    print()
    print("✅ All four figures generated.")
    print("   Figure 6 (Value of Information) — deferred.")
    print("   See results/figures/ for the PNGs.")


if __name__ == "__main__":
    main()
