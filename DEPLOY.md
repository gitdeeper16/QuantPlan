# QuantPlan Deployment Guide

**Migration Decision Stability under Joint Temporal and Operational Uncertainty**

Version: 0.1.0
Repository: github.com/gitdeeper16/QuantPlan
DOI: 10.5281/zenodo.24856394

---

## Overview

QuantPlan is a **research framework**, not a production service. It does not
run a server, expose an API, or accept user traffic. It is a Python package
that computes Mosca-type margins, stability metrics, and Monte Carlo
simulations on synthetic assets, and that regenerates Figures 1-5 of the
paper from the artifacts in `results/`.

The deployment guide therefore describes how to install, run, and verify the
framework, not how to scale it.

---

## Requirements

| Component | Version |
|-----------|---------|
| Python    | 3.10+   |
| OS        | Linux, macOS, Windows (WSL2) |
| RAM       | 1 GB    |
| Storage   | 50 MB   |

Dependencies (from `requirements.txt`):

- numpy >= 1.26.0
- scipy >= 1.12.0
- pandas >= 2.2.0
- matplotlib >= 3.8.0
- pytest >= 8.0.0 (development)

---

## Local Installation

### From source (recommended for reproduction)

```bash
git clone https://github.com/gitdeeper16/QuantPlan.git
cd QuantPlan
pip install -e ".[dev]"
```

### Verification

```bash
python -c "import quantplan; print(chr(39)+chr(39))"
```

Expected output: `quantplan OK`.

### Run the test suite

```bash
pytest tests/ -v
```

Expected: **107 passed**.

---

## Reproducing the Experiments

All four experiments are deterministic and use `seed=20261205`.

```bash
PYTHONPATH=src python -c "from quantplan.experiments import run_all_experiments; run_all_experiments()"
```

Expected output:

```
Running 4 experiments on 10 assets...
  OK Exp 1 done: 8 exposed / 2 safe
  OK Exp 2 done: 3 parameter sweeps
  OK Exp 3 done: mean tau = 0.751
  OK Exp 4 done: 400 threshold points
```

This writes structured results to `results/exp1/` through `results/exp4/`.

---

## Regenerating the Figures

The five figures of the paper are generated from the artifacts in `results/`.

### Figures 1-4

```bash
PYTHONPATH=src python scripts/plot_all_figures.py
```

Writes:

- `results/figures/Figure_01_QuantPlan_Nominal_Decision.png`
- `results/figures/Figure_02_QuantPlan_Parameter_Sensitivity.png`
- `results/figures/Figure_03_QuantPlan_Joint_Distribution.png`
- `results/figures/Figure_04_QuantPlan_Decision_Flip_Probability.png`

### Figure 5 (Comparative Stability Map)

```bash
PYTHONPATH=src python scripts/plot_figure_5.py
```

Writes:

- `results/figures/Figure_05_QuantPlan_Stability_Threshold.png`

### Sensitivity boundaries (Figure 5b)

```bash
PYTHONPATH=src python scripts/analyze_sensitivity.py
PYTHONPATH=src python scripts/plot_sensitivity_boundaries.py
```

Writes:

- `results/exp4/asset_sensitivity.json`
- `results/exp4/boundary_summary.json`
- `figures/Figure_05b_Sensitivity_Boundaries_Per_Asset.png`

---

## Repository Layout

```
QuantPlan/
|-- src/quantplan/          Python package (7 modules)
|-- tests/                  107 automated tests
|-- scripts/                Figure and analysis scripts
|-- results/                Experiment outputs and figures
|-- data/artifacts/         Data files used by figures
|-- docs/decisions/         Decision log (5 decisions)
|-- docs/manuscript/        Paper (PDF + LaTeX source)
|-- figures/                Conceptual figures
`-- README.md, CITATION.cff, LICENSE, NOTICE
```

---

## Reproducibility Checklist

- [x] Python 3.10+
- [x] All dependencies pinned in `requirements.txt`
- [x] All experiments use `seed=20261205`
- [x] All tests passing (107/107)
- [x] Figure scripts deterministic
- [x] Paper PDF generated from LaTeX source

---

(c) 2026 Samir Baladi - Ronin Institute / Rite of Renaissance
