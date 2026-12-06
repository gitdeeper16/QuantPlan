#!/usr/bin/env python3
"""
EXP4-SB-01 — Per-Asset Sensitivity Boundary Analysis.

Independent analysis that reads assets, recomputes threshold boundaries
under both classical and refined models, and saves them to
results/exp4/asset_sensitivity.json.

Conventions:
    M < 0   -> Exposed
    M >= 0  -> Safe
    At the threshold itself, the state is Safe.

Boundaries:
    Classical:  M_cert = Z - (T_cert + X) = 0
                Z*_cert(X) = T_cert + X
                X*_cert(Z) = Z - T_cert

    Refined:    M_refined = min(trust, T_cert) - Z = 0
                Z*_refined = min(trust, T_cert)      (X-independent)
                X*_refined = Not Applicable

Usage:
    PYTHONPATH=src python scripts/analyze_sensitivity.py
"""

import json
import sys
from pathlib import Path

import numpy as np

# Add src/ to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from quantplan.monte_carlo import make_default_assets
from quantplan.mosca_stability import mosca_margin, mosca_margin_refined


# ─────────────────────────────────────────────────────
# Configuration (must match run_all_experiments defaults)
# ─────────────────────────────────────────────────────

SEED = 20261205
N_ASSETS = 10
RESOLUTION = 20
Z_RANGE = (5.0, 20.0)
X_RANGE = (1.0, 10.0)
OUTPUT_DIR = Path("results/exp4")


def analyze_asset(asset, Z_vals, X_vals, nominal_z, nominal_x):
    """
    Compute sensitivity boundaries for a single asset.

    Returns a dict with all measurements for classical and refined models.
    """
    # Nominal state (at the common reference point)
    cert_nominal = mosca_margin(asset.T_cert, nominal_x, nominal_z)
    refined_nominal = mosca_margin_refined(
        asset.T_cert, nominal_x, nominal_z,
        client_trust_horizon=asset.client_trust_horizon,
    )
    cert_base_state = "exposed" if cert_nominal < 0 else "safe"
    refined_base_state = "exposed" if refined_nominal < 0 else "safe"

    # ─────────────────────────────────────────
    # Classical boundaries
    # ─────────────────────────────────────────
    # Z*_cert(X) = T_cert + X, for each X in grid
    cert_z_thresholds = asset.T_cert + X_vals  # shape (20,)
    # X*_cert(Z) = Z - T_cert, for each Z in grid
    cert_x_thresholds = Z_vals - asset.T_cert  # shape (20,)

    # Which thresholds fall inside the grid?
    cert_z_inside = [
        (i, float(x), float(z))
        for i, (x, z) in enumerate(zip(X_vals, cert_z_thresholds))
        if Z_RANGE[0] <= z <= Z_RANGE[1]
    ]
    cert_x_inside = [
        (j, float(z), float(x))
        for j, (z, x) in enumerate(zip(Z_vals, cert_x_thresholds))
        if X_RANGE[0] <= x <= X_RANGE[1]
    ]

    # Count grid cells on each side of the threshold
    # (using the original M_cert < 0 convention)
    cert_grid_margin = Z_vals[np.newaxis, :] - (asset.T_cert + X_vals[:, np.newaxis])
    # cert_grid_margin has shape (n_X, n_Z) matching Z_grid, X_grid
    cert_exposed_count = int(np.sum(cert_grid_margin < 0))
    cert_safe_count = int(np.sum(cert_grid_margin >= 0))

    # ─────────────────────────────────────────
    # Refined boundaries
    # ─────────────────────────────────────────
    trust_or_cert = (
        min(asset.client_trust_horizon, asset.T_cert)
        if asset.client_trust_horizon is not None
        else asset.T_cert
    )
    refined_z_threshold = float(trust_or_cert)  # constant, X-independent
    refined_z_inside = Z_RANGE[0] <= refined_z_threshold <= Z_RANGE[1]

    refined_grid_margin = refined_z_threshold - Z_vals[np.newaxis, :]
    refined_exposed_count = int(np.sum(refined_grid_margin < 0))
    refined_safe_count = int(np.sum(refined_grid_margin >= 0))

    return {
        "name": asset.name,
        "T_cert": float(asset.T_cert),
        "Y_data": float(asset.Y_data),
        "client_trust_horizon": (
            float(asset.client_trust_horizon)
            if asset.client_trust_horizon is not None
            else None
        ),
        "min_trust_or_cert": float(trust_or_cert),

        "nominal": {
            "Z": float(nominal_z),
            "X": float(nominal_x),
            "M_cert": float(cert_nominal),
            "M_refined": float(refined_nominal),
            "cert_state": cert_base_state,
            "refined_state": refined_base_state,
        },

        "classical": {
            "cert_z_threshold_range": {
                "min": float(cert_z_thresholds.min()),
                "max": float(cert_z_thresholds.max()),
                "values_per_X": [float(v) for v in cert_z_thresholds],
            },
            "cert_x_threshold_range": {
                "min": float(cert_x_thresholds.min()),
                "max": float(cert_x_thresholds.max()),
                "values_per_Z": [float(v) for v in cert_x_thresholds],
            },
            "z_thresholds_inside_grid": [
                {"x_index": i, "X": x, "Z_threshold": z}
                for i, x, z in cert_z_inside
            ],
            "x_thresholds_inside_grid": [
                {"z_index": j, "Z": z, "X_threshold": x}
                for j, z, x in cert_x_inside
            ],
            "n_cells_exposed": cert_exposed_count,
            "n_cells_safe": cert_safe_count,
            "n_cells_total": cert_exposed_count + cert_safe_count,
        },

        "refined": {
            "refined_z_threshold": refined_z_threshold,
            "refined_z_inside_grid": refined_z_inside,
            "refined_x_dependency": False,
            "refined_x_note": "Not Applicable — X does not enter M_refined",
            "n_cells_exposed": refined_exposed_count,
            "n_cells_safe": refined_safe_count,
            "n_cells_total": refined_exposed_count + refined_safe_count,
        },
    }


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    assets = make_default_assets(n=N_ASSETS, seed=SEED)
    Z_vals = np.linspace(Z_RANGE[0], Z_RANGE[1], RESOLUTION)
    X_vals = np.linspace(X_RANGE[0], X_RANGE[1], RESOLUTION)

    nominal_z = float(np.mean([a.Z for a in assets]))
    nominal_x = float(np.mean([a.X for a in assets]))

    results = []
    for a in assets:
        results.append(analyze_asset(a, Z_vals, X_vals, nominal_z, nominal_x))

    output = {
        "metadata": {
            "experiment": "EXP4-SB-01",
            "description": "Per-asset sensitivity boundary analysis",
            "seed": SEED,
            "n_assets": N_ASSETS,
            "resolution": RESOLUTION,
            "Z_range": list(Z_RANGE),
            "X_range": list(X_RANGE),
            "nominal_Z": nominal_z,
            "nominal_X": nominal_x,
            "convention": "M < 0 -> Exposed, M >= 0 -> Safe",
            "note": "At the threshold itself, state is Safe.",
        },
        "assets": results,
    }

    out_path = OUTPUT_DIR / "asset_sensitivity.json"
    out_path.write_text(json.dumps(output, indent=2))
    print(f"✅ Saved: {out_path}")

    # ─────────────────────────────────────────
    # Print summary table
    # ─────────────────────────────────────────
    print()
    print("=" * 110)
    print("EXP4-SB-01 — PER-ASSET SENSITIVITY BOUNDARIES")
    print("=" * 110)
    print(f"Nominal Z={nominal_z:.4f} | Nominal X={nominal_x:.4f}")
    print(f"Grid: {RESOLUTION}×{RESOLUTION} = {RESOLUTION*RESOLUTION} cells")
    print(f"Z range: {Z_RANGE} | X range: {X_RANGE}")
    print()

    header = (
        f"{'ASSET':<6}"
        f"{'T_cert':<9}"
        f"{'trust':<9}"
        f"{'min':<9}"
        f"{'Z*_ref':<10}"
        f"{'in_grid':<9}"
        f"{'CERT_E':<9}"
        f"{'CERT_S':<9}"
        f"{'REF_E':<9}"
        f"{'REF_S':<9}"
    )
    print(header)
    print("-" * len(header))

    for r in results:
        c = r["classical"]
        ref = r["refined"]
        print(
            f"{r['name']:<6}"
            f"{r['T_cert']:<9.2f}"
            f"{(r['client_trust_horizon'] or 0):<9.2f}"
            f"{r['min_trust_or_cert']:<9.2f}"
            f"{ref['refined_z_threshold']:<10.2f}"
            f"{str(ref['refined_z_inside_grid']):<9}"
            f"{c['n_cells_exposed']:<9}"
            f"{c['n_cells_safe']:<9}"
            f"{ref['n_cells_exposed']:<9}"
            f"{ref['n_cells_safe']:<9}"
        )

    print()
    print("=" * 110)
    print("CLASSICAL Z*_cert(X) = T_cert + X  — Ranges")
    print("=" * 110)
    for r in results:
        zr = r["classical"]["cert_z_threshold_range"]
        xr = r["classical"]["cert_x_threshold_range"]
        print(
            f"  {r['name']:<6}  "
            f"Z*_cert ∈ [{zr['min']:.2f}, {zr['max']:.2f}]  |  "
            f"X*_cert ∈ [{xr['min']:.2f}, {xr['max']:.2f}]"
        )

    print()
    print("=" * 110)
    print("REFINED Z*_refined = min(trust, T_cert) — Constant")
    print("=" * 110)
    for r in results:
        ref = r["refined"]
        inside = "✅ inside grid" if ref["refined_z_inside_grid"] else "❌ outside grid"
        print(
            f"  {r['name']:<6}  "
            f"Z*_refined = {ref['refined_z_threshold']:.4f}  {inside}"
        )

    print()
    print("=" * 110)
    print("VERIFICATION: Compare with Exp4 classification_flips")
    print("=" * 110)
    print("For each asset, cells where state != nominal state = classification flips")
    print("Expected totals: CERT 889, REFINED 1000")
    print()

    # Per-asset flip counts
    # For CERT: flip when cell is exposed but nominal is safe, or vice versa.
    print(f"{'ASSET':<6}{'CERT_FLIPS':<12}{'REF_FLIPS':<12}")
    print("-" * 30)

    total_cert_flips = 0
    total_ref_flips = 0

    for r, asset in zip(results, assets):
        cert_base = r["nominal"]["cert_state"] == "exposed"
        cert_grid = (
            Z_vals[np.newaxis, :] - (asset.T_cert + X_vals[:, np.newaxis]) < 0
        )
        if cert_base:
            cert_flips = int(np.sum(~cert_grid))
        else:
            cert_flips = int(np.sum(cert_grid))

        ref_base = r["nominal"]["refined_state"] == "exposed"
        ref_threshold = r["refined"]["refined_z_threshold"]
        # Z_grid has shape (n_X, n_Z) = (20, 20)
        Z_grid_local, _ = np.meshgrid(Z_vals, X_vals)
        ref_grid = (ref_threshold - Z_grid_local) < 0
        if ref_base:
            ref_flips = int(np.sum(~ref_grid))
        else:
            ref_flips = int(np.sum(ref_grid))

        total_cert_flips += cert_flips
        total_ref_flips += ref_flips

        print(f"{r['name']:<6}{cert_flips:<12}{ref_flips:<12}")

    print("-" * 30)
    print(f"{'TOTAL':<6}{total_cert_flips:<12}{total_ref_flips:<12}")
    print()
    print(f"Expected: CERT=889, REFINED=1000")
    print(
        f"Match:    CERT={'✅' if total_cert_flips == 889 else '❌'}  "
        f"REFINED={'✅' if total_ref_flips == 1000 else '❌'}"
    )


if __name__ == "__main__":
    main()
