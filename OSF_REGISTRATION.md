# QuantPlan: Migration Decision Stability under Joint Temporal and Operational Uncertainty

---

**Registration DOI:** [10.17605/OSF.IO/NMFH3](https://doi.org/10.17605/OSF.IO/NMFH3)
**Registration Type:** OSF Preregistration (retrospective)
**Registry:** OSF Registries
**Date Created:** Dec 6, 2026, 7:41 AM
**Date Registered:** Dec 6, 2026, 7:41 AM
**License:** CC-By Attribution 4.0 International
**Contributor:** Samir Baladi

---

## Data / Analytic Code / Materials / Papers / Supplements

The following files were attached to this registration:

- `QuantPlan_Research_Paper_v0.1.0.pdf`
- `README.md`
- `CHANGELOG.md`
- `CITATION.cff`
- `LICENSE`

---

## Overview

### Research questions or hypotheses

**RQ1** — To what extent does the migration order remain valid and stable when the underlying assumptions (X, Z, cost) change?

**RQ2** — Do the classical Mosca margin (M_cert) and the refined margin (M_refined) produce the same ranking, or do they disagree on the ordering?

**RQ3** — Which is more stable under joint uncertainty: the ranking of assets by urgency, or the classification of assets as exposed/safe?

**Hypothesis H1** — The ranking of assets by urgency is invariant within each model across the (Z, X) grid (Kendall's τ = 1.000), but the two models disagree on the ranking in every cell (400/400).

**Hypothesis H2** — Classification is not invariant within either model: at least 20% of asset-cells change class across the (Z, X) grid.

**Hypothesis H3** — The two models classify differently in at least 40% of asset-cells, even though they agree on the ranking.

**Hypothesis H4** — Under Monte Carlo sampling, ranking stability is moderate (mean Kendall's τ between 0.7 and 0.8), and the probability of an unchanged ranking is below 1%.

### Foreknowledge of data or evidence

**Analyses in this plan have been conducted already.** At least some of the analyses described in this analysis plan have been conducted by the authors making this a retrospective registration.

### Explanation of foreknowledge and managing unintended influences

This is a retrospective registration. The framework and the empirical analyses reported in the paper (QuantPlan v0.1.0) were completed before this registration. The purpose of this registration is to document the research design, the data collection protocol, and the analysis plan in a public, time-stamped form, so that future replications and extensions can be compared against a stable reference.

The data used in the paper comes from two sources: (1) synthetic assets generated from a fixed seed (20261205), and (2) 10,000 Monte Carlo simulations with correlated draws (Gaussian copula). No private or restricted data was used.

To reduce the risk of unintended influences, the framework was frozen (version 0.1.0) before the analysis. All code, figures, and tests are publicly available at the DOI 10.5281/zenodo.24856394.

---

## Research Design

### Study type

**Simulation study:** Using existing or synthetic data to assess performance of a model, mimic operation of an existing or proposed system, or predict possible outcomes in a controlled context. This may include demonstration of methods, many varieties of modeling, prediction of policy impacts, simulating behavior or outcomes in a population, and other designs.

### Intention for causal interpretation

**No causal relationship inferred:** This study is not intended to inform a causal relationship.

### Blinding of experimental treatments

**No blinding is involved.**

### Additional blinding during research or analysis

No blinding is involved. The framework is deterministic: given the inputs (T_cert, Y_data, X, Z), the outputs (M_cert, M_data, risk class) are computed exactly. There are no subjects, no treatments, and no coders who could be influenced by knowledge of the design.

### Study design

The study has four components, corresponding to the four experiments.

**Component 1 — Nominal (Exp 1).**
The baseline migration order under the nominal parameter set. Each of the 10 assets has a distinct T_cert, Y_data, X, and Z, sampled from `make_default_assets(n=10, seed=20261205)`. The ranking is by `min_margin = min(M_cert, M_data, M_refined)`.

**Component 2 — Parameter Sensitivity (Exp 2).**
Each parameter (Z, X, T_cert) is swept individually across its range (30 values each), and the resulting ranking is compared to the nominal ranking by Kendall's τ.

**Component 3 — Joint Uncertainty (Exp 3).**
10,000 Monte Carlo simulations, each drawing all parameters (Z, X, T_cert, Y_data) from epistemic ranges anchored at the nominal values. Correlated draws are applied via a Gaussian copula. The resulting rankings are compared to the nominal ranking.

**Component 4 — Comparative Grid (Exp 4).**
A 20×20 grid over Z ∈ [5, 20] and X ∈ [1, 10], with 10 synthetic assets. For each cell, both the classical and refined rankings are computed, and the state (exposed/safe) of each asset is recorded. The measurements are:
- Kendall's τ per model vs nominal
- Classification flips per model
- Classification disagreement between models
- Ranking disagreement between models

**Design parameters:**
- No between-subject or within-subject conditions (no human subjects).
- No randomization (deterministic pipeline).
- No counterbalancing.
- The parameter Z is swept from 5 to 20 years in steps of 1 year.
- The parameter X is swept from 1 to 10 years in steps of 1 year.
- The seed is fixed (20261205) for reproducibility.

The framework is implemented in Python 3.10+, with 107 automated tests passing. The code and the paper are available at the DOI 10.5281/zenodo.24856394.

### Randomization

No randomization is used. The framework is deterministic: given the inputs, the outputs are computed exactly. The Monte Carlo simulations use a fixed seed (20261205) for reproducibility, but this is not treatment randomization.

---

## Sampling

### Data collection procedures

The study has two data sources.

**Source 1 — Synthetic assets (n=10).**
- Population: synthetic assets generated to span the range of certificate lifetimes and data lifetimes.
- Sampling frame: `make_default_assets(n=10, seed=20261205)` in `src/quantplan/monte_carlo.py`.
- Recruiting method: no recruitment; the assets are generated deterministically.
- Inclusion criteria: none (synthetic).
- Exclusion criteria: none (synthetic).
- Source or location: generated in-memory from a fixed seed.
- Collection procedure: T_cert ~ Uniform[1, 25], Y_data ~ Uniform[2, 25], X ~ Uniform[1, 10], Z ~ Uniform[5, 20], client_trust_horizon ~ Uniform[0.6, 0.8] × T_cert.
- Expected duration: under one second.

**Source 2 — Monte Carlo simulations (n=10,000).**
- Population: joint draws of (Z, X, T_cert, Y_data) per asset.
- Sampling frame: epistemic ranges anchored at the nominal values.
- Recruiting method: no recruitment; the draws are generated deterministically from the seed.
- Inclusion criteria: none (synthetic).
- Exclusion criteria: none (synthetic).
- Source or location: generated in-memory from a fixed seed (20261205).
- Collection procedure: each parameter is drawn from a uniform distribution over its epistemic range. Correlated draws are applied via a Gaussian copula (optional).
- Expected duration: under 30 seconds.

No human subjects are involved. No personal data is collected. No network-level measurement is performed.

### Sample size

- Synthetic assets: n = 10 (A1–A10).
- Parameter sweeps (Exp 2): n = 30 values per parameter.
- Monte Carlo simulations (Exp 3): n = 10,000.
- Comparative grid (Exp 4): n = 400 cells (20 × 20).

No nesting or multilevel structure. Each component is analyzed independently.

### Sample size rationale

The sample sizes are chosen for demonstration and illustration.

- **n = 10** assets is sufficient to illustrate the framework. Each asset has a distinct combination of parameters, spanning the range of values that matter for the framework.
- **n = 30** values per parameter is sufficient to identify the sensitivity threshold (if any) within the tested range.
- **n = 10,000** Monte Carlo simulations is sufficient to estimate the mean Kendall's τ with a bootstrap CI narrower than 0.01.
- **n = 400** grid cells is sufficient to cover the (Z, X) plane at a resolution of 1 year × 0.5 year.

No power analysis is conducted, because the framework does not test statistical hypotheses.

### Starting and stopping rules

**Starting rules.**
- **Exp 1:** data collection starts when the assets are generated (seed 20261205).
- **Exp 2:** data collection starts when the parameter ranges are fixed.
- **Exp 3:** data collection starts when the epistemic ranges are fixed and the seed is set.
- **Exp 4:** data collection starts when the grid resolution is fixed.

**Stopping rules.**
- **Exp 1:** stops when all 10 assets are processed.
- **Exp 2:** stops when all 30 values per parameter are processed.
- **Exp 3:** stops when 10,000 simulations are drawn.
- **Exp 4:** stops when all 400 cells are processed.

No adaptive or responsive design. The study is deterministic from start to finish. No stopping rule depends on the observed data.

---

## Variables

### Manipulated variables

None.

QuantPlan is an observational and computational framework. No variables are manipulated. No treatment arms are assigned. No randomization is used.

The parameters Z and X are swept over their ranges for sensitivity analysis. This is an analytical exercise, not a manipulation of a real system.

### Measured variables

QuantPlan measures or computes the following variables.

**Primary inputs (measured or assumed):**

| Variable | Unit | Source | Role |
|----------|------|--------|------|
| T_cert | years | Synthetic assets (n=10) | Certificate identity exposure |
| Y_data | years | Synthetic assets (n=10) | Data confidentiality lifetime |
| X | years | Synthetic assets (n=10); swept parameter | Migration time |
| Z | years | Synthetic assets (n=10); swept parameter | CRQC horizon |
| client_trust_horizon | years | Synthetic assets (n=10) | Key-continuity horizon |

**Derived variables (computed from the inputs):**

| Variable | Unit | Formula | Role |
|----------|------|---------|------|
| M_cert | years | Z − (T_cert + X) | Classical identity margin |
| M_refined | years | min(client_trust_horizon, T_cert) − Z | Refined identity margin |
| Ranking | list | Sorted by min_margin | Migration order |
| Kendall's τ | dimensionless | Rank correlation | Stability metric |
| Top-k overlap | dimensionless | Fraction of top-k preserved | Stability metric |
| Classification flip | boolean | State != nominal state | Classification stability |
| Classification disagreement | boolean | Cert state != Refined state | Model disagreement |

**Outcome variables:**

- **Kendall's τ** (continuous, [−1, 1]): the main stability metric.
- **Classification flips** (count): the main classification metric.
- **Classification disagreement** (count): the main model-disagreement metric.

**Covariates:** none.

### Indices

QuantPlan computes several derived variables.

**1. Classical Mosca margin M_cert.**

M_cert = Z − (T_cert + X)

**2. Refined Mosca margin M_refined.**

M_refined = min(client_trust_horizon, T_cert) − Z

**3. Kendall's τ.**

τ = (concordant − discordant) / (concordant + discordant)

**4. Top-k overlap.**

overlap(k) = |top-k(A) ∩ top-k(B)| / k

**5. Classification flip.**

flip(asset, cell) = 1 if state(asset, cell) != state(asset, nominal) else 0

**6. Classification disagreement.**

disagree(asset, cell) = 1 if state_cert(asset, cell) != state_refined(asset, cell) else 0

**7. Aggregates.**

- τ_cert_grid, τ_refined_grid: Kendall's τ at each grid cell.
- classification_flips_cert, classification_flips_refined: total flips per model.
- classification_disagreement: total asset-cells with different states.
- ranking_changed_cert, ranking_changed_refined: total cells where ranking differs from nominal.
- ranking_differs: total cells where the two models' rankings differ.

No composite index is used. Each metric is reported separately.

---

## Analysis Plan

### Statistical models

QuantPlan does not use inferential statistical models. The framework is deterministic: given the inputs, the outputs are computed exactly. No hypothesis tests are performed.

However, the framework includes four analytical components.

**Component 1 — Deterministic margin computation.**
For each asset and each parameter set, the margins M_cert and M_refined are computed exactly. The ranking is by min_margin.

**Component 2 — Sensitivity sweep.**
Each parameter is swept across its range. Kendall's τ at each value is recorded. A threshold (τ < 0.8) is reported if crossed.

**Component 3 — Monte Carlo.**
10,000 simulations are drawn. Mean Kendall's τ, mean top-3 overlap, and probability of unchanged ranking are reported.

**Component 4 — Comparative grid.**
For each of the 400 cells, the classical and refined rankings are computed. The following are recorded:
- τ_cert_grid, τ_refined_grid
- classification_flips_cert, classification_flips_refined
- classification_disagreement
- ranking_differs

**Controls and assumption checks.**

No positive or negative controls are used (deterministic framework). No convergence criteria (no iterative fitting). No model assumption tests (no statistical model).

The framework is tested with 107 automated unit tests that verify the correctness of the margins, the ranking, the metrics, and the experiments.

### Transformations

No transformations are applied. The margins are computed in years. Kendall's τ is computed on the raw rankings. Classification flips and disagreements are boolean counts.

Categorical variables (asset ID, model name) are kept as strings. No dummy coding is used.

### Inference criteria

QuantPlan does not use inferential statistics. No p-values, Bayes factors, or confidence intervals are reported as evidence for a hypothesis.

The claims of the framework are:
1. Definitions (margins, rankings, classifications).
2. Qualitative observations (e.g., the weakest link in a chain).
3. Descriptive statistics (mean Kendall's τ, mean top-3 overlap, classification flip rates).
4. Direct comparisons (e.g., model disagreement in 400/400 cells).

No one-tailed or two-tailed tests are used. No multiple-comparison correction is applied.

### Data inclusion and exclusion

No data are excluded. All 10 assets are used in every experiment. All 400 grid cells are used. All 10,000 Monte Carlo simulations are used.

No outliers are removed. The synthetic distributions include long-tailed values by design (e.g., root CAs with 25-year lifetimes), and these are part of the analysis.

### Missing data

No missing data. All assets, all grid cells, and all Monte Carlo simulations are complete.

If a live test were to fail, it would be reported as a failed measurement and excluded from the analysis. No imputation is used.

### Other planned analysis

Two additional analyses are planned.

**1. Sensitivity boundaries per asset.**
For each asset, the Z and X values at which the classical margin crosses zero are computed. The refined threshold is `min(client_trust_horizon, T_cert)`. These are reported in `results/exp4/asset_sensitivity.json`.

**2. Bootstrap stability.**
The mean Kendall's τ and the classification flip rates are reported with bootstrap confidence intervals (1,000 resamples, percentile method).

Both analyses are reported in the paper (QuantPlan v0.1.0). The paper is available at the DOI 10.5281/zenodo.24856394.

---

## Other

### Context and additional information

**Position in the research series.**

QuantPlan is the third paper in an independent research series:

1. **QuantGuard** (v0.2.0, DOI 10.5281/zenodo.24766430) — cost of migration.
2. **ChronoCert** (v0.1.0, DOI 10.5281/zenodo.24852108) — timing of migration.
3. **QuantPlan** (v0.1.0, DOI 10.5281/zenodo.24856394) — stability of migration decisions.

The three papers are independent. Each stands on its own, cross-referenced by DOI only.

**What QuantPlan does not claim.**

- It does not propose a new scheduling algorithm.
- It does not perform real-world validation on live TLS certificates (deferred to v0.2.0).
- It does not measure network latency.
- It does not forecast a CRQC date.
- It is not a general-purpose PQC library.

**Reproducibility.**

- The framework is implemented in Python 3.10+.
- 107 automated tests pass.
- The code, the figures, and the paper are available at the DOI 10.5281/zenodo.24856394.
- The code is also available on GitHub, GitLab, Gitea, Codeberg, and Bitbucket.

**Threats to validity.**

- T1 — Synthetic assets (n=10), not real certificates.
- T2 — Fixed seed (20261205); different seeds may shift metrics marginally.
- T3 — Single-machine execution; no replication on other hardware.
- T4 — No network-level measurement.
- T5 — Author-on-author reasoning (single author).
- T6 — Ranking invariance is a mathematical property of the tested formulation, not a universal empirical fact.
- T7 — Real-world validation, Figure 6 (Value of Information), Figure 7 (Tranco Top 200) are deferred to v0.2.0.

**Related identifiers.**

- Zenodo: 10.5281/zenodo.24856394
- Figshare: 10.6084/m9.figshare.35233930
- OSF: 10.17605/OSF.IO/NMFH3
- QuantGuard: 10.5281/zenodo.24766430
- ChronoCert: 10.5281/zenodo.24852108
- ORCID: 0009-0003-8903-0029
- Website: https://quantplan.netlify.app/

**Why preregister now?**

This is a retrospective registration. The paper and the code were published before this registration. The purpose is to document the research design, the data collection protocol, and the analysis plan in a public, time-stamped form.

**Acknowledgments.**

The author thanks the open-source community for the libraries used (Python, NumPy, SciPy, Matplotlib). No external funding was received.

---

## Metadata

### Contributors

Samir Baladi

### Resource type

No resource type

### Description

QuantPlan is a formal framework for measuring the stability of post-quantum migration decisions under joint temporal and operational uncertainty. It is the third paper in an independent research series, after QuantGuard (cost of migration) and ChronoCert (timing of migration). The framework does not propose a new scheduling algorithm. It asks a different question: does a migration order remain optimal when the underlying assumptions change, and when does it become invalid?

The framework introduces two margin formulations: the classical Mosca margin M_cert = Z − (T_cert + X) and a refined margin M_refined = min(client_trust_horizon, T_cert) − Z. It distinguishes aleatory uncertainty (natural randomness) from epistemic uncertainty (lack of knowledge), and adopts six stability metrics: Kendall's τ, Top-k overlap, Decision Flip Probability, Expected Regret, Sensitivity Threshold, and Value of Information. Four experiments are conducted on ten synthetic assets: Nominal, Parameter Sensitivity, Monte Carlo (10,000 simulations), and a 20×20 comparative grid over Z ∈ [5, 20] and X ∈ [1, 10].

The central empirical finding is a separation of two properties that migration programs often conflate. Across 400 grid cells, the ranking is invariant within each model (Kendall's τ = 1.000 in all cells), yet the two models disagree on the ranking in 400 of 400 cells. Classification is not invariant: 22.2% of asset-cells flip under the classical margin and 25.0% under the refined margin. Across all cells and assets, the two models classify differently in 48.4% of asset-cells (1,937 of 4,000). Under Monte Carlo sampling, the mean Kendall's τ is 0.751, the probability of an unchanged ranking is 0.0023, and the largest pairwise instability is 0.454 (between A7 and A9).

These results show that ranking stability and classification stability are distinct diagnostics, and that the choice of margin formulation matters for classification even when it does not matter for ranking. The paper documents the framework, the five foundational decisions, the six stability metrics, the four experiments, and five publication figures. 107 automated tests pass. The version is 0.1.0, released under MIT (code) and CC BY 4.0 (documentation and paper).

### Registration Type

OSF Preregistration

### Registry

OSF Registries

### Date Created

Dec 6, 2026, 7:41 AM

### Date registered

Dec 6, 2026, 7:41 AM

### Subjects

- Applied Statistics
- Computer Sciences
- Information Security
- Applied Mathematics
- Physical Sciences and Mathematics
- Statistics and Probability
- Numerical Analysis and Computation

### Tags

- Aleatory uncertainty
- Cryptographic migration
- Decision stability
- Epistemic uncertainty
- Kendall's tau
- Migration decisions
- Monte Carlo simulation
- Mosca margin
- Post-quantum cryptography
- Public Key Infrastructure
- Ranking stability
- Sensitivity analysis
- Uncertainty quantification
- Value of information

### Affiliated Institutions

No affiliated institutions

### Funder Names

No information

### Language

No language

### License

CC-By Attribution 4.0 International

### Registration DOI

10.17605/OSF.IO/NMFH3

---

## Citations

### APA

Baladi, S. (2026, December 6). QuantPlan: Migration Decision Stability under Joint Temporal and Operational Uncertainty. OSF. https://doi.org/10.17605/OSF.IO/NMFH3

### MLA

Baladi, Samir. "QuantPlan: Migration Decision Stability under Joint Temporal and Operational Uncertainty." OSF, 6 Dec. 2026. Web.

### Chicago

Baladi, Samir. 2026. "QuantPlan: Migration Decision Stability under Joint Temporal and Operational Uncertainty." OSF. December 6. doi:10.17605/OSF.IO/NMFH3.

### BibTeX

```bibtex
@misc{baladi2026quantplan_osf,
  author       = {Baladi, Samir},
  title        = {{QuantPlan: Migration Decision Stability under Joint Temporal and Operational Uncertainty}},
  year         = {2026},
  month        = dec,
  day          = {6},
  publisher    = {OSF},
  doi          = {10.17605/OSF.IO/NMFH3},
  url          = {https://doi.org/10.17605/OSF.IO/NMFH3},
  note         = {OSF Preregistration (retrospective)}
}
```

---

Source: Center for Open Science · OSF Registries
Retrieved: 2026-12-06
