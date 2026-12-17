# QuantPlan — Decision Log

This document records the five foundational decisions that shape QuantPlan.
Each decision addresses a gap identified in the prior work (QuantGuard, ChronoCert)
or in the reviewed literature (ePrint 2026/2318, GridPQC-Graph, ETSI TR 104 016).

**Status:** Frozen (v0.1.0)
**Date:** 2026-12-05
**Author:** Samir Baladi

---

## Decision 1 — Unified Symbol Conventions

**Problem identified by Claude:**
In QuantGuard, `X` means *data confidentiality lifetime* and `Y` means *migration time*.
In ChronoCert, `X` means *migration time* and `Y_data` means *data lifetime*.
This reversal creates a real risk of inconsistent formulas across the series.

**Decision:**
QuantPlan adopts **one convention**, aligned with ChronoCert (the most recent paper):

| Symbol | Meaning | Unit |
|:---:|:---|:---:|
| `T_cert` | Certificate identity exposure (longest link in chain) | years |
| `Y_data` | Data confidentiality lifetime | years |
| `X` | Migration time (time needed to complete migration) | years |
| `Z` | CRQC horizon (time until a cryptographically relevant quantum computer) | years |

**Formulas:**
```

M_cert = Z - (T_cert + X)
M_data = Z - (Y_data + X)

```

**Migration from QuantGuard notation:**
- QuantGuard `X` → QuantPlan `Y_data`
- QuantGuard `Y` → QuantPlan `X`

This mapping will be documented explicitly in Section 3 of the paper.

---

## Decision 2 — Justification of the Identity Condition

**Problem identified by Claude:**
The condition `T_cert + X > Z` may overstate identity risk. Identity forgery depends
on whether the client still trusts the key *after* Z, not merely on whether the
certificate lifetime plus migration time exceeds Z.

**Decision:**
QuantPlan treats `M_cert = Z - (T_cert + X)` as a **sufficient but not necessary**
condition for identity exposure. The paper will:

1. Present the classical Mosca form as the baseline.
2. State explicitly that this form *overestimates* exposure when X is large.
3. Introduce a **refined condition** based on key continuity:
```

Identity exposure occurs iff the client trusts the key at time Z
and Z < (issuance_time + T_cert)

```
4. Use both forms in experiments to quantify the gap.

**Consequence:**
QuantPlan becomes the *first* paper in the series to question the Mosca form itself,
rather than just apply it. This is a novelty point.

---

## Decision 3 — Aleatory vs. Epistemic Uncertainty

**Problem identified by ChatGPT:**
The literature usually treats uncertainty as a single quantity (variance or range).
But two fundamentally different uncertainties affect migration decisions:

- **Aleatory uncertainty** — natural randomness (measurement noise, workload variance).
- **Epistemic uncertainty** — lack of knowledge (we do not know Q-Day, we do not know migration time).

**Decision:**
QuantPlan models the two separately:

| Type | Source | Modeling | Example |
|:---:|:---|:---|:---|
| Aleatory | Measurement / operational variance | Probability distributions (Normal, LogNormal) | CPU jitter, network noise |
| Epistemic | Missing knowledge | Ranges, scenarios, Bayesian priors | Z ∈ [5, 20], X ∈ [1, 10] |

**Implementation:**
- `src/quantplan/uncertainty.py` defines both classes.
- `experiments.py` runs them separately (Exp 2 = epistemic; Exp 3 = joint).
- The paper dedicates Section 4 to this distinction.

**Rationale:**
Collapsing the two into one "uncertainty" hides *what kind* of uncertainty dominates,
which is what actually determines whether more data collection is worth it.

---

## Decision 4 — The Six Stability Metrics

**Problem identified by ChatGPT:**
A migration decision (a ranking of assets by urgency) can be evaluated on its
*stability*: does it remain the same when inputs change? Or does it flip?

**Decision:**
QuantPlan adopts six metrics, each measuring a different aspect of stability:

| Metric | What it measures | Range |
|:---|:---|:---:|
| **Kendall's τ** | Rank correlation between nominal and perturbed ranking | [-1, 1] |
| **Top-k overlap** | Fraction of top-k assets that remain in top-k | [0, 1] |
| **Decision Flip Probability** | Probability that asset A overtakes asset B | [0, 1] |
| **Expected Regret** | Loss relative to the optimal decision under true scenario | [0, ∞) |
| **Sensitivity Threshold** | Value of a parameter at which the decision flips | parameter-specific |
| **Value of Information** | Expected gain from collecting more data | [0, ∞) |

**Implementation:**
All six are implemented in `src/quantplan/metrics.py`.
Each has a dedicated test in `tests/test_metrics.py`.

**Rationale:**
No single metric captures "stability". Kendall's τ tells you whether the ordering
changed at all; Top-k tells you whether the *urgent* part changed; Decision Flip
tells you the probability of a specific inversion; Expected Regret tells you the cost
of being wrong; Sensitivity Threshold tells you *where* the boundary is; Value of
Information tells you whether to keep gathering data.

---

## Decision 5 — The Four Experiments

**Problem identified by ChatGPT:**
Existing work (Q-Migrate, GridPQC-Graph) produces *one* migration plan. Nobody
tests whether that plan survives perturbation.

**Decision:**
QuantPlan runs four experiments, each answering a distinct question:

### Experiment 1 — Nominal Decision
**Question:** What is the baseline migration order?
**Input:** Mean values of T_cert, Y_data, X, Z from ChronoCert and QuantGuard.
**Output:** A ranked list of assets by urgency.
**Baseline for:** Experiments 2, 3, 4.

### Experiment 2 — Parameter Uncertainty (Epistemic)
**Question:** How sensitive is the ranking to *individual* parameters?
**Method:** Vary one parameter at a time (Z, X, T_cert) across a range.
**Output:** Sensitivity threshold per parameter + Kendall's τ curve.

### Experiment 3 — Joint Uncertainty (Aleatory + Epistemic)
**Question:** What happens when *all* parameters vary together, with correlation?
**Method:** Monte Carlo simulation (10,000 iterations) with correlated draws
(e.g., Z and X are correlated because longer Z gives more time for migration).
**Output:** Distribution of rankings + Decision Flip Probability.

### Experiment 4 — Decision Stability
**Question:** When does the nominal decision become invalid?
**Method:** Define a "validity condition" and identify the region in parameter space
where it fails.
**Output:** Stability map + Expected Regret curve + Value of Information.

**Implementation:**
Each experiment is a function in `src/quantplan/experiments.py`.
Each has a dedicated test in `tests/test_experiments.py`.
The paper dedicates Section 6 to all four.

---

## Summary Table

| # | Decision | Addresses | Consequence |
|:-:|:---|:---|:---|
| 1 | Unified symbols | Claude's critique | Consistency across the series |
| 2 | Identity condition refinement | Claude's critique | First paper to question Mosca |
| 3 | Aleatory vs. Epistemic | ChatGPT's analysis | Separate modeling in code |
| 4 | Six stability metrics | ChatGPT's proposal | Full toolkit for stability |
| 5 | Four experiments | ChatGPT's proposal | End-to-end evaluation |

**Status:** All five decisions are frozen. They will not change before v0.1.0 is published.

---

## Open Questions (Deferred to v0.2.0)

1. **Cascade effects** — What happens when a parent certificate fails?
   (Deferred to a possible CertCascade paper.)
2. **Economic impact** — What is the dollar cost of a wrong decision?
   (Deferred to a possible ChronoImpact paper.)
3. **Continuous verification** — How to monitor the decision over time?
   (Deferred to a possible TrustGuard paper.)

These are recorded here so that future work does not re-open decisions already made.

---

© 2026 Samir Baladi
