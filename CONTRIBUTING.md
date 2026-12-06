# Contributing to QuantPlan

**Migration Decision Stability under Joint Temporal and Operational Uncertainty**

---

## Code of Conduct

By participating, you agree to abide by our [Code of Conduct](CODE_OF_CONDUCT.md).

---

## Getting Started

1. Fork the repository.
2. Clone your fork:
   ```bash
   git clone https://github.com/gitdeeper16/QuantPlan.git
   cd QuantPlan
   ```

3. Install in editable mode:
   ```bash
   pip install -e ".[dev]"
   ```

4. Run the tests:
   ```bash
   pytest tests/ -v
   ```

---

## Development Workflow

- Branch from main for every change.
- Tests must pass before opening a PR.
- Commits should be atomic and well-described.
- PRs should reference an issue when possible.

---

## Contributing to the Analysis

The four experiments (Exp 1-4) are reproducible from the code:

- Exp 1 (Nominal): run_experiment_1 in src/quantplan/experiments.py.
- Exp 2 (Parameter Sensitivity): run_experiment_2.
- Exp 3 (Monte Carlo): run_experiment_3.
- Exp 4 (Comparative Grid): run_experiment_4.

All experiments use make_default_assets(n=10, seed=20261205) - deterministic.

---

(c) 2026 Samir Baladi - Ronin Institute / Rite of Renaissance
