"""QuantPlan CLI.

Command-line interface for the QuantPlan framework.

Usage:
    quantplan --version
    quantplan --info
    quantplan run
    quantplan figures
    quantplan sensitivity
"""

import argparse
import sys

__version__ = "0.1.0"
__doi__ = "10.5281/zenodo.24856394"
__osf__ = "10.17605/OSF.IO/NMFH3"
__figshare__ = "10.6084/m9.figshare.35233930"
__pypi__ = "https://pypi.org/project/quantplan/"


def _info() -> int:
    """Print project information."""
    print(f"QuantPlan v{__version__}")
    print("Migration Decision Stability under Joint Temporal and Operational Uncertainty")
    print()
    print(f"DOI:      {__doi__}")
    print(f"OSF:      {__osf__}")
    print(f"Figshare: {__figshare__}")
    print(f"PyPI:     {__pypi__}")
    print()
    print("Usage:")
    print("  quantplan --version")
    print("  quantplan --info")
    print("  quantplan run          # Run all four experiments")
    print("  quantplan figures      # Regenerate Figures 1-5")
    print("  quantplan sensitivity  # Run sensitivity boundary analysis")
    return 0


def _run() -> int:
    """Run all four experiments."""
    from quantplan.experiments import run_all_experiments
    print("Running all four experiments...")
    run_all_experiments()
    print("Done. Results written to results/.")
    return 0


def _figures() -> int:
    """Print instructions for regenerating figures."""
    print("To regenerate Figures 1-5, run:")
    print()
    print("  PYTHONPATH=src python scripts/plot_all_figures.py")
    print("  PYTHONPATH=src python scripts/plot_figure_5.py")
    print()
    print("Figures are written to results/figures/.")
    return 0


def _sensitivity() -> int:
    """Print instructions for sensitivity boundary analysis."""
    print("To run the sensitivity boundary analysis, run:")
    print()
    print("  PYTHONPATH=src python scripts/analyze_sensitivity.py")
    print("  PYTHONPATH=src python scripts/plot_sensitivity_boundaries.py")
    print()
    print("Results are written to results/exp4/.")
    return 0


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        prog="quantplan",
        description=(
            "QuantPlan: Migration Decision Stability under Joint Temporal "
            "and Operational Uncertainty."
        ),
    )
    parser.add_argument(
        "--version", action="version", version=f"quantplan {__version__}"
    )
    parser.add_argument(
        "--info", action="store_true", help="Show project information and DOIs"
    )
    parser.add_argument(
        "command",
        nargs="?",
        choices=["run", "figures", "sensitivity"],
        help="Command to run (run, figures, sensitivity)",
    )

    args = parser.parse_args()

    if args.info:
        return _info()
    if args.command == "run":
        return _run()
    if args.command == "figures":
        return _figures()
    if args.command == "sensitivity":
        return _sensitivity()

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
