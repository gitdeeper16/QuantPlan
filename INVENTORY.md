# QuantPlan — Project Inventory

**Migration Decision Stability under Joint Temporal and Operational Uncertainty**

Complete inventory of all files, artifacts, and published resources for QuantPlan v0.1.0.

**Version:** 0.1.0
**Date:** 2026-12-06
**Author:** Samir Baladi
**ORCID:** [0009-0003-8903-0029](https://orcid.org/0009-0003-8903-0029)

---

## Published Identifiers

| Resource | Identifier | URL |
|----------|-----------|-----|
| **Zenodo DOI** | `10.5281/zenodo.24856394` | https://doi.org/10.5281/zenodo.24856394 |
| **Figshare DOI** | `10.6084/m9.figshare.35233930` | https://doi.org/10.6084/m9.figshare.35233930 |
| **OSF Preregistration** | `10.17605/OSF.IO/NMFH3` | https://doi.org/10.17605/OSF.IO/NMFH3 |
| **AsPredicted** | `#329,686` | https://aspredicted.org/sq459m.pdf |
| **PyPI** | `quantplan` | https://pypi.org/project/quantplan/ |
| **Website** | — | https://quantplan.netlify.app/ |

### Repository Mirrors

| Platform | URL |
|----------|-----|
| GitHub | https://github.com/gitdeeper16/QuantPlan |
| GitLab | https://gitlab.com/gitdeeper16/QuantPlan |
| Gitea | https://gitea.com/gitdeeper16/QuantPlan |
| Codeberg | https://codeberg.org/gitdeeper16/QuantPlan |
| Bitbucket | https://bitbucket.org/gitdeeper16/QuantPlan |

---

## Repository Structure

```

QuantPlan/
├── README.md                          # Project overview (528 lines)
├── CHANGELOG.md                       # Version history
├── CITATION.cff                       # Citation metadata
├── LICENSE                            # MIT (code) + CC BY 4.0 (docs)
├── AUTHORS.md                         # Author information
├── CONTRIBUTING.md                    # Contribution guidelines
├── INSTALL.md                         # Installation instructions
├── SECURITY.md                        # Security policy
├── DEPLOY.md                          # Deployment guide
├── NOTICE                             # Copyright notice
├── INVENTORY.md                       # This file
├── pyproject.toml                     # Package configuration
├── requirements.txt                   # Python dependencies
├── Dockerfile                         # Container definition
├── docker-compose.yml                 # Docker Compose setup
├── .gitlab-ci.yml                     # GitLab CI pipeline
├── .readthedocs.yaml                  # Read the Docs configuration
├── .pre-commit-config.yaml            # Pre-commit hooks
├── .gitignore                         # Git ignore rules
├── .dockerignore                      # Docker ignore rules
├── conftest.py                        # Pytest configuration
├── upload_quantplan.py                # PyPI upload script
├── OSF_REGISTRATION.md                # OSF preregistration (514 lines)
└── _archive/                          # Archived files (legacy)

```

### Source Code (`src/quantplan/`)

| File | Lines | Purpose |
|------|-------|---------|
| `__init__.py` | 65 | Public API (lazy imports) |
| `cli.py` | 110 | CLI entry point |
| `uncertainty.py` | 280+ | Aleatory vs epistemic |
| `metrics.py` | 250+ | Six stability metrics |
| `mosca_stability.py` | 200+ | M_cert, M_refined, ranking |
| `monte_carlo.py` | 250+ | Monte Carlo engine |
| `experiments.py` | 300+ | Exp 1-4 |
| `py.typed` | 0 | PEP 561 marker |

### Tests (`tests/`)

| File | Tests | Purpose |
|------|-------|---------|
| `test_uncertainty.py` | 26 | Uncertainty models |
| `test_metrics.py` | 29 | Stability metrics |
| `test_mosca_stability.py` | 23 | Margins & ranking |
| `test_monte_carlo.py` | 16 | Monte Carlo engine |
| `test_experiments.py` | 13 | Experiments 1-4 |
| **Total** | **107** | **All passing** |

### Scripts (`scripts/`)

| File | Purpose |
|------|---------|
| `plot_all_figures.py` | Generates Figures 1-4 |
| `plot_figure_5.py` | Generates Figure 5 (5 panels) |
| `analyze_sensitivity.py` | Per-asset sensitivity (EXP4-SB-01) |
| `plot_sensitivity_boundaries.py` | Generates Figure 5b |
| `generate_figures.py` | Helper |
| `digitize.py` | Data extraction from images |
| `figs_qp.py` | Figure generation (legacy) |

### Documentation (`docs/`)

| File | Lines | Purpose |
|------|-------|---------|
| `decisions/log.md` | 199 | 5 foundational decisions |
| `manuscript/QuantPlan_Research_Paper_v0.1.0.pdf` | 16 pages | Full research paper |
| `manuscript/section_7_results.md` | 260 | Section 7 (results) |
| `manuscript/tex/main.tex` | — | LaTeX source |
| `manuscript/tex/abstract.tex` | — | Abstract |
| `manuscript/tex/s1.tex … s10.tex` | 10 files | Paper sections |
| `manuscript/tex/apps.tex` | — | Appendices |
| `manuscript/tex/refs.tex` | — | References |

### Results (`results/`)

| Folder | Files | Contents |
|--------|-------|----------|
| `exp1/` | 3 | Nominal (`margins.json`, `ranking.json`, `summary.json`) |
| `exp2/` | 4 | Sensitivity (`Z.json`, `X.json`, `T_cert.json`, `summary.json`) |
| `exp3/` | 4 | Monte Carlo (`flip_matrix.json`, `summary.json`, `taus.npy`, `top_k.npy`) |
| `exp4/` | 7+ | Comparative grid (`Z_grid.npy`, `X_grid.npy`, `tau_cert_grid.npy`, `tau_refined_grid.npy`, `summary.json`, `asset_sensitivity.json`, `boundary_summary.json`) |
| `figures/` | 5 | Figures 1-5 (PNG) |

### Figures (`figures/`)

| File | Status |
|------|--------|
| `Figure_01_QuantPlan_Nominal_Decision.png` | ✅ Generated |
| `Figure_02_QuantPlan_Parameter_Sensitivity.png` | ✅ Generated |
| `Figure_03_QuantPlan_Joint_Distribution.png` | ✅ Generated |
| `Figure_04_QuantPlan_Decision_Flip_Probability.png` | ✅ Generated |
| `Figure_05_QuantPlan_Stability_Threshold.png` | ✅ Generated |
| `Figure_05b_Sensitivity_Boundaries_Per_Asset.png` | ✅ Generated |
| `Figure_06_QuantPlan_Value_of_Information.png` | ⏳ Deferred (v0.2.0) |
| `Figure_07_QuantPlan_Real_World_Validation.png` | ⏳ Deferred (v0.2.0) |

### Data (`data/`)

| File | Shape | Contents |
|------|-------|----------|
| `artifacts/P.npy` | (10, 10) | Pairwise ranking probability |
| `artifacts/F.npy` | (10, 10) | Pairwise instability |
| `artifacts/C1.npy` | (20, 20) | Exposed count (classical) |
| `artifacts/C2.npy` | (20, 20) | Exposed count (refined) |
| `artifacts/D.npy` | (20, 20) | Classification disagreement |

### Netlify (`netlify/public/`)

| File | Size | Contents |
|------|------|----------|
| `index.html` | 34 KB | Homepage |
| `documentation.html` | 17.5 KB | Technical documentation |
| `dashboard.html` | 19.6 KB | Interactive dashboard |
| `reports.html` | 18.7 KB | Technical report |
| `project.json` | 3.5 KB | Project metadata |
| `robots.txt` | 532 B | SEO configuration |
| `sitemap.xml` | 1.8 KB | Sitemap |
| `assets/` | 5 PNG | Figures 1-5 |

---

## Key Findings (v0.1.0)

| Metric | Value |
|--------|-------|
| **Nominal ordering** | A10, A4, A7, A9, A1, A3, A5, A8, A6, A2 |
| **Assets exposed at nominal point** | 8 of 10 |
| **Z sensitivity of τ** | No variation in [5, 20] (τ = 0.822) |
| **X sensitivity of τ** | No variation in [1, 10] (τ = 0.867) |
| **T_cert sensitivity of τ** | 0.689 → 0.822 (threshold at T_cert = 1.0) |
| **Monte Carlo mean τ** | 0.751 |
| **Monte Carlo mean top-3 overlap** | 0.759 |
| **P(ranking unchanged)** | 0.0023 (0.23%) |
| **Max pairwise instability** | 0.454 (A7 vs A9) |
| **Ranking invariance within each model** | τ = 1.000 (all 400 grid cells) |
| **Model disagreement on ranking** | 400 of 400 cells |
| **Classification flips (classical)** | 889 / 4,000 (22.2%) |
| **Classification flips (refined)** | 1,000 / 4,000 (25.0%) |
| **Model disagreement on classification** | 1,937 / 4,000 (48.4%) |

---

## Research Series

| Position | Paper | Focus | Version | DOI |
|:---:|-------|-------|:---:|-----|
| 1 | **QuantGuard** | Cost of migration | 0.2.0 | 10.5281/zenodo.24766430 |
| 2 | **ChronoCert** | Timing of migration | 0.1.0 | 10.5281/zenodo.24852108 |
| 3 | **QuantPlan** | Decision stability | 0.1.0 | 10.5281/zenodo.24856394 |

The three papers are independent, not layered: each stands on its own, cross-referenced by DOI only.

---

## Verification Status

| Item | Status |
|------|--------|
| Automated tests | ✅ 107 / 107 passed |
| Reproducibility | ✅ Deterministic (seed 20261205) |
| Figures | ✅ 5 generated (1-5) + 1 sensitivity (5b) |
| Paper PDF | ✅ 16 pages |
| LaTeX source | ✅ 15 files |
| PyPI package | ✅ `quantplan` v0.1.0 |
| Netlify site | ✅ Live |
| OSF registration | ✅ Retrospective (NMFH3) |
| AsPredicted | ✅ #329,686 |

---

## Deferred to v0.2.0

- Real-world validation on live TLS certificates
- Figure 6 — Value of Information
- Figure 7 — Tranco Top 200 validation
- Network-level measurement
- ML-DSA authentication (sizes only in v0.1.0)

---

## License

- **Code:** MIT (see [LICENSE](LICENSE))
- **Documentation and paper:** CC BY 4.0

---

## Citation

Baladi, S. (2026). *QuantPlan: Migration Decision Stability under Joint Temporal and Operational Uncertainty* (Version 0.1.0). Zenodo. https://doi.org/10.5281/zenodo.24856394

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance

DOI: 10.5281/zenodo.24856394 · ORCID: 0009-0003-8903-0029
