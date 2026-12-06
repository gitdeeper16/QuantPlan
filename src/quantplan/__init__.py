"""QuantPlan: Migration Decision Stability under Joint Temporal and Operational Uncertainty.

A formal framework for measuring the stability of post-quantum migration
decisions under joint temporal and operational uncertainty.

Public API:
    mosca_margin           — Classical Mosca margin
    mosca_margin_refined   — Refined Mosca margin (with key continuity)
    AssetRisk              — Asset with risk inputs
    rank_assets            — Rank assets by urgency
    kendall_tau            — Rank correlation
    top_k_overlap          — Top-k stability
    decision_flip_probability — Pairwise flip probability
    run_all_experiments    — Run all four experiments

Version: 0.1.0
DOI: 10.5281/zenodo.24856394
OSF: 10.17605/OSF.IO/NMFH3
PyPI: https://pypi.org/project/quantplan/
License: MIT (code) + CC BY 4.0 (docs)
"""

__version__ = "0.1.0"
__author__ = "Samir Baladi"
__email__ = "gitdeeper@gmail.com"
__orcid__ = "0009-0003-8903-0029"
__doi__ = "10.5281/zenodo.24856394"
__figshare__ = "10.6084/m9.figshare.35233930"
__osf__ = "10.17605/OSF.IO/NMFH3"

# Lazy imports to keep startup fast.
__all__ = [
    "mosca_margin",
    "mosca_margin_refined",
    "identity_exposed",
    "rank_assets",
    "AssetRisk",
    "stability_of_ranking",
    "kendall_tau",
    "top_k_overlap",
    "decision_flip_probability",
    "pairwise_flip_matrix",
    "expected_regret",
    "sensitivity_threshold",
    "value_of_information",
    "run_all_experiments",
]


def __getattr__(name):
    """Lazy import of public API."""
    if name in ("mosca_margin", "mosca_margin_refined", "identity_exposed",
                "rank_assets", "AssetRisk", "stability_of_ranking"):
        from quantplan import mosca_stability
        return getattr(mosca_stability, name)
    if name in ("kendall_tau", "top_k_overlap", "decision_flip_probability",
                "pairwise_flip_matrix", "expected_regret",
                "sensitivity_threshold", "value_of_information"):
        from quantplan import metrics
        return getattr(metrics, name)
    if name == "run_all_experiments":
        from quantplan.experiments import run_all_experiments
        return run_all_experiments
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
