QuantPlan Installation

Migration Decision Stability under Joint Temporal and Operational Uncertainty

Version: 0.1.0
Repository: github.com/gitdeeper16/QuantPlan

---

System Requirements

· Python: 3.10 or newer
· OS: Linux, macOS, or Windows (WSL2)
· RAM: 1 GB
· Storage: 50 MB

---

Installation

From source (development)

```bash
git clone https://github.com/gitdeeper16/QuantPlan.git
cd QuantPlan
pip install -e ".[dev]"
```

Dependencies

The core dependencies are:

· numpy>=1.26.0
· scipy>=1.12.0
· pandas>=2.2.0
· matplotlib>=3.8.0
· pytest>=8.0.0 (for tests)

---

Verification

```bash
# Verify import
python -c "import quantplan; print('quantplan OK')"

# Run all tests
pytest tests/ -v
# Expected: 107 passed
```

---

Quick Check

```bash
# Run all four experiments (produces results/)
PYTHONPATH=src python -c "from quantplan.experiments import run_all_experiments; run_all_experiments()"

# Regenerate Figures 1-5
PYTHONPATH=src python scripts/plot_all_figures.py
PYTHONPATH=src python scripts/plot_figure_5.py

# Sensitivity boundaries
PYTHONPATH=src python scripts/analyze_sensitivity.py
PYTHONPATH=src python scripts/plot_sensitivity_boundaries.py
```

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
