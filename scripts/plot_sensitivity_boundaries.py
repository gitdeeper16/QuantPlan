#!/usr/bin/env python3
"""
EXP4-SB-02 — Visual analysis of sensitivity boundaries.

Plots, per asset:
- Classical boundary:  Z*_cert(X) = T_cert + X   (diagonal line in (Z, X))
- Refined boundary:    Z*_refined = min(trust, T_cert)  (horizontal line)

Two panels:
- Left panel:  classical (diagonal boundaries + grid region)
- Right panel: refined   (horizontal boundaries)

The grid region is [5, 20] × [1, 10].

Output:
    figures/Figure_05b_Sensitivity_Boundaries_Per_Asset.png
    results/exp4/boundary_summary.json
"""

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from quantplan.monte_carlo import make_default_assets


# ─── Config (must match Exp 4) ───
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


def main():
    assets = make_default_assets(n=N_ASSETS, seed=SEED)

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(18, 8), sharey=False)

    Z_dense = np.linspace(Z_RANGE[0], Z_RANGE[1], 200)

    # ─────────────────────────────
    # Left panel: classical boundaries
    # ─────────────────────────────
    colors = [CYAN, MINT, AMBER, CORAL,
              "#ff9aa2", "#ffb7b2", "#a8e6cf", "#dcedc1",
              "#ffd3b6", "#b5ead7"]

    for i, a in enumerate(assets):
        color = colors[i % len(colors)]

        # Z*_cert(X) = T_cert + X  =>  X = Z - T_cert
        # Inverting: for each X, Z* = T_cert + X.  Plot as X vs Z on axes.
        # We plot X on horizontal axis, Z on vertical axis.
        # Z*_cert(X) = T_cert + X, so as line in (X, Z) space it's diagonal.
        X_line = np.linspace(X_RANGE[0], X_RANGE[1], 200)
        Z_line = a.T_cert + X_line

        # Clip to grid
        mask = (Z_line >= Z_RANGE[0]) & (Z_line <= Z_RANGE[1])
        if mask.any():
            ax_l.plot(
                X_line[mask], Z_line[mask],
                color=color, linewidth=2.0, alpha=0.85,
                label=f"{a.name} (T={a.T_cert:.1f})",
            )

        # Mark the (X*, Z*) crossing point at nominal X
        # (optional small dot)
        # Not plotted here to keep the figure clean.

    # Grid rectangle
    ax_l.add_patch(plt.Rectangle(
        (X_RANGE[0], Z_RANGE[0]),
        X_RANGE[1] - X_RANGE[0],
        Z_RANGE[1] - Z_RANGE[0],
        fill=False, edgecolor=WHITE, linestyle="--", linewidth=1.5, alpha=0.6,
    ))
    ax_l.set_xlim(X_RANGE[0], X_RANGE[1])
    ax_l.set_ylim(Z_RANGE[0], Z_RANGE[1])
    ax_l.set_xlabel("X (migration time, years)", fontsize=12)
    ax_l.set_ylabel("Z (CRQC horizon, years)", fontsize=12)
    ax_l.set_title(
        "Classical: Z*_cert(X) = T_cert + X",
        fontsize=14, color=WHITE, pad=12,
    )
    ax_l.grid(True, color=GRID, alpha=0.4, linewidth=0.6)
    ax_l.legend(
        loc="lower right", fontsize=9,
        facecolor=BG, edgecolor=GRID, framealpha=0.85,
    )

    # ─────────────────────────────
    # Right panel: refined boundaries
    # ─────────────────────────────
    for i, a in enumerate(assets):
        color = colors[i % len(colors)]
        trust = (
            a.client_trust_horizon
            if a.client_trust_horizon is not None
            else a.T_cert
        )
        Z_ref = min(trust, a.T_cert)

        if Z_RANGE[0] <= Z_ref <= Z_RANGE[1]:
            style = "-"
            alpha = 0.85
        else:
            style = ":"
            alpha = 0.5

        ax_r.axhline(
            Z_ref, color=color, linewidth=2.0,
            linestyle=style, alpha=alpha,
            label=f"{a.name} (Z*={Z_ref:.1f})",
        )

    ax_r.add_patch(plt.Rectangle(
        (X_RANGE[0], Z_RANGE[0]),
        X_RANGE[1] - X_RANGE[0],
        Z_RANGE[1] - Z_RANGE[0],
        fill=False, edgecolor=WHITE, linestyle="--", linewidth=1.5, alpha=0.6,
    ))
    ax_r.set_xlim(X_RANGE[0], X_RANGE[1])
    ax_r.set_ylim(Z_RANGE[0], Z_RANGE[1])
    ax_r.set_xlabel("X (migration time, years)  — X-independent", fontsize=12)
    ax_r.set_ylabel("Z (CRQC horizon, years)", fontsize=12)
    ax_r.set_title(
        "Refined: Z*_refined = min(trust, T_cert)",
        fontsize=14, color=WHITE, pad=12,
    )
    ax_r.grid(True, color=GRID, alpha=0.4, linewidth=0.6)
    ax_r.legend(
        loc="lower right", fontsize=9,
        facecolor=BG, edgecolor=GRID, framealpha=0.85,
    )

    # Watermark
    fig.text(
        0.99, 0.01, "QuantPlan · v0.1.0 · EXP4-SB-02",
        ha="right", va="bottom", color=CYAN, fontsize=8, alpha=0.7,
    )

    fig.suptitle(
        "Sensitivity Boundaries — Classical vs Refined",
        fontsize=16, color=WHITE, y=0.98,
    )

    plt.tight_layout(rect=[0, 0, 1, 0.96])

    out_dir = Path("figures")
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / "Figure_05b_Sensitivity_Boundaries_Per_Asset.png"
    plt.savefig(out_path, facecolor=BG, bbox_inches="tight")
    plt.close()
    print(f"✅ Saved: {out_path}")

    # ─────────────────────────────
    # Save numerical summary
    # ─────────────────────────────
    summary = []
    for a in assets:
        trust = (
            a.client_trust_horizon
            if a.client_trust_horizon is not None
            else a.T_cert
        )
        summary.append({
            "name": a.name,
            "T_cert": float(a.T_cert),
            "trust": float(trust),
            "Z_cert_range": [
                float(a.T_cert + X_RANGE[0]),
                float(a.T_cert + X_RANGE[1]),
            ],
            "Z_refined": float(min(trust, a.T_cert)),
            "Z_refined_inside_grid": bool(
                Z_RANGE[0] <= min(trust, a.T_cert) <= Z_RANGE[1]
            ),
        })

    out_json = Path("results/exp4/boundary_summary.json")
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(summary, indent=2))
    print(f"✅ Saved: {out_json}")


if __name__ == "__main__":
    main()
