# 7. Experimental Results

This section reports the results of the four experiments defined in
Section 6. All numbers are computed from the executed runs (107 automated
tests passing), and all figures are generated from the artifacts in
`results/exp1/` through `results/exp4/`.

Two distinct notions of stability are measured and reported separately:

- **Ranking stability** — Kendall's τ between a ranking and a reference
  ranking, capturing whether the *order* of assets changes.
- **Classification stability** — whether an asset crosses the exposure
  boundary (M < 0), capturing whether the *label* of an asset changes.

These two notions are not equivalent. Section 7.5 makes the distinction
explicit.

---

## 7.1 Nominal Migration Assessment (Exp 1)

**Purpose.** Establish the baseline migration order under the nominal
parameter set, and quantify the margin distributions that determine it.

**Setup.** Ten assets (A1–A10) were generated with `make_default_assets`,
using `T_cert ∈ [1, 25]`, `Y_data ∈ [2, 25]`, `X ∈ [1, 10]`, and
`Z ∈ [5, 20]`; each asset has a `client_trust_horizon` sampled uniformly
in [0.6, 0.8] × T_cert. Each asset's `min_margin` is the minimum of its
classical margin `M_cert = Z − (T_cert + X)`, its data margin
`M_data = Z − (Y_data + X)`, and its refined margin
`M_refined = min(client_trust_horizon, T_cert) − Z`.

**Result.** Eight of ten assets are classified as exposed
(`min_margin < 0`) under the nominal set, and two are classified as safe.
The ordering produced by `min_margin` places **A10 first** (most urgent)
and **A2 last** (least urgent). The margins are shown in Figure 1.

> **Figure 1.** Nominal margin comparison. Each asset displays its classical
> margin `M_cert` and refined margin `M_refined`. The white marker represents
> the minimum across all three margins, including the data-confidentiality
> margin `M_data`, and is the metric used for ranking. The horizontal dashed
> line is the exposure boundary `M = 0`. The ordering is A10, A4, A7, A9, A1,
> A3, A5, A8, A6, A2.

**Observation.** A10 is the most urgent asset in the nominal ordering not
because its refined margin is extreme (it is moderately negative), but
because its classical margin is large and negative. A2 is the least urgent
because both of its margins remain closer to the exposure boundary than
those of the other assets. This shows that classical and refined margins
identify different assets as the most urgent in a single summary statistic
when combined with `min_margin`.

---

## 7.2 Parameter Sensitivity (Exp 2)

**Purpose.** Determine how sensitive Kendall's τ is to each of the three
main parameters (`Z`, `X`, `T_cert`), one at a time.

**Setup.** Each asset's parameter under study is swept across its range
while the others are held at their nominal values. The resulting ranking
is compared to the nominal ranking by Kendall's τ. Three sweeps are
performed:

- `Z ∈ [5, 20]` (30 values)
- `X ∈ [1, 10]` (30 values)
- `T_cert ∈ [1, 30]` (30 values)

**Result.** The three sweeps behave very differently (Figure 2):

- **Z** produced no variation in τ: τ remained at **0.822** throughout the
  tested range.
- **X** produced no variation in τ: τ remained at **0.867** throughout the
  tested range.
- **T_cert** produced a variation in τ from **0.689** to **0.822**, with
  a stability threshold crossed at `T_cert = 1.0` in the executed run.

> **Figure 2.** Sensitivity of Kendall's τ to Z (left), X (middle), and
> T_cert (right). The dashed green line marks τ = 0.8, our chosen
> stability threshold. Z and X produced no variation in τ within the
> tested ranges; T_cert did vary τ and crossed the threshold at
> T_cert = 1.0.

**Interpretation.** Two points must be distinguished carefully:

1. **Within the tested ranges**, Z and X did not change the ranking of
   assets under Kendall's τ. This is not an absolute claim that Z and X
   can never affect ranking; it is a claim about the ranges and the
   nominal configurations used in Exp 2.
2. `T_cert` did affect ranking stability. This is consistent with the
   observation in Section 7.5 that ranking is invariant under the joint
   Z–X grid but not under changes in T_cert.

The non-effect of Z and X on τ, but their effect on classification, will
be made explicit in Section 7.5.

---

## 7.3 Monte Carlo Ranking Stability (Exp 3)

**Purpose.** Measure how stable the ranking is under joint uncertainty
across all parameters, using correlated draws.

**Setup.** Ten thousand simulations were drawn. Each parameter of each
asset was sampled from an epistemic range anchored at the nominal value
(±5 years for Z, ±50% for X, ±30% for T_cert, ±30% for Y_data). The
sampled parameter vectors were ranked, and the resulting ranking was
compared to the nominal ranking by Kendall's τ.

**Result.** Across 10,000 simulations:

- **Mean Kendall's τ = 0.751**.
- **Mean top-k overlap** (k = 3): 0.759.
- **Probability that the ranking was unchanged**: 0.0023.

> **Table 3.** Monte Carlo ranking stability (Exp 3, n = 10,000).
>
> | Metric | Value |
> |---|---|
> | Mean Kendall's τ | 0.751 |
> | Mean top-3 overlap | 0.759 |
> | P(ranking unchanged) | 0.0023 |

**Interpretation.** Under joint uncertainty, the ranking is only
moderately stable (τ ≈ 0.75). The nominal ranking is preserved exactly
in only 0.23% of the sampled simulations, indicating that exact ranking
preservation is rare under the joint uncertainty model. This is
consistent with the observation that pairwise comparisons between
assets are not uniformly stable (Figure 4).

Note that Exp 3 and Exp 4 measure different things:

- Exp 3 measures ranking stability under Monte Carlo draws from the
  epistemic ranges.
- Exp 4 measures ranking stability across a grid of shared (Z, X) values.

The two are complementary: Exp 3 gives a *distribution-based* view of
stability, while Exp 4 gives a *grid-based* view.

---

## 7.4 Pairwise Ranking Instability (Exp 3, derived)

**Purpose.** Identify which pairs of assets are most likely to swap
order across the Monte Carlo simulations.

**Setup.** For every unordered pair (i, j), record the empirical
probability `P_ij = P(A_i precedes A_j)` across the 10,000 simulations.
Define the instability of the pair as:

> F_ij = min(P_ij, P_ji)

so that F_ij ∈ [0, 0.5]. The value F_ij = 0 corresponds to a perfectly
stable pairwise preference; F_ij = 0.5 corresponds to maximum pairwise
uncertainty.

**Result.** Two figures are produced:

- **Figure 3** — the full 10×10 matrix `P_ij = P(A_i precedes A_j)`.
  Blue indicates that the row asset precedes the column asset; red
  indicates that the column asset precedes the row asset; white
  corresponds to 0.5.
- **Figure 4** — the symmetric 10×10 matrix `F_ij = min(P_ij, P_ji)`.
  Dark indicates stable preferences; yellow indicates maximum pairwise
  uncertainty.

> **Figure 3.** Pairwise ranking probability matrix `P_ij = P(A_i precedes A_j)`
> across 10,000 Monte Carlo simulations. The diagonal is 0.5 by
> convention. Off-diagonal cells satisfy `P_ij + P_ji = 1`.

> **Figure 4.** Pairwise ranking instability `F_ij = min(P_ij, P_ji)`
> across the same simulations. The maximum value is 0.454 (between A7
> and A9). The pairs (A2, A10) and their neighbors exhibit instability
> close to 0, indicating near-certain pairwise preference in the sampled
> simulations.

**Observation.** The most unstable pair is **(A7, A9)**, with `F = 0.454`.
The pair **(A2, A10)** exhibits near-zero pairwise instability,
indicating a near-certain ordering in the sampled simulations.
Across all pairs, the maximum `F` is **0.454**, which is below 0.5.
This means no pair reaches maximum pairwise uncertainty in the sampled
distribution, but several pairs (A7, A9, A5, and their neighbors) come
close.

**Notation note.** A value near 1 (for example, `P(A10 precedes A2) ≈ 1`)
means "near-certain in the sampled simulations", not "certain in all
possible scenarios". The word "always" is reserved for values that are
exactly 1 in the executed run.

---

## 7.5 Joint Temporal–Operational Comparative Stability (Exp 4)

**Purpose.** Measure whether the *ranking* and the *classification* of
assets are stable across a joint grid of (Z, X), and whether the classical
and refined formulations agree on these two notions.

**Setup.** The grid is [5, 20] × [1, 10] (20 × 20 = 400 cells), with the
same ten assets. For each cell, both the classical and the refined
rankings are computed, along with the exposed/safe classification of
each asset. Two stability notions are recorded separately:

- **Ranking stability** — Kendall's τ between the cell ranking and the
  nominal ranking, per model.
- **Classification stability** — whether an asset's state (exposed vs
  safe) changes relative to its nominal state, per model.

Additionally, the **disagreement** between the two models is measured as
the number of assets whose classification differs between classical and
refined within the same cell.

**Result.** Figure 5 summarizes all four measurements.

> **Figure 5.** Joint temporal–operational stability map.
>
> - **Panel A** — Classical Kendall's τ across the (Z, X) grid. The value
>   is **1.000** in every cell.
> - **Panel B** — Refined Kendall's τ across the same grid. The value is
>   **1.000** in every cell.
> - **Panel C1** — Exposed count per cell under the classical model.
>   The exposed count varies with both Z and X (mean 7.56 of 10).
> - **Panel C2** — Exposed count per cell under the refined model. The
>   exposed count varies only with Z (mean 7.60 of 10), consistent with
>   the fact that `M_refined` does not depend on X.
> - **Panel D** — Classification disagreement per cell. The disagreement
>   reaches a mean of **4.84** assets (of 10) per cell; across all cells
>   and all assets, the disagreement rate is **48.4%** (1,937 of 4,000
>   asset-cells).

**Five observations, stated precisely:**

1. **Ranking is invariant within each model.** Across 400 cells, neither
   `M_cert` nor `M_refined` produces a ranking different from its own
   nominal ranking (τ = 1.000 in all cells, std = 0). Under the tested
   formulation, shared changes in Z and X preserve the within-model
   ordering because these parameters shift the corresponding margins
   uniformly across assets.
2. **The two models produce different rankings.** Across the same 400
   cells, the classical ranking and the refined ranking differ in
   **400 of 400 cells** (100%). The disagreement is not about individual
   assets, but about the entire ordering — although the position of some
   assets is preserved.
3. **Classification is not invariant within either model.**
   In the classical model, **889 of 4,000 asset-cells** change state
   relative to the nominal state (22.2%). In the refined model, the
   corresponding number is **1,000 of 4,000** (25.0%).
4. **Classification disagreement between models is large.**
   Across the same 400 cells, the average number of assets classified
   differently by the two models is **4.84 of 10** per cell; across all
   cells and assets, **48.4%** of asset-cell pairs are classified
   differently.
5. **The direction of classification change depends on the model.**
   In the classical model, the flips are dominated by Exposed → Safe
   transitions (533 cases) over Safe → Exposed transitions (356 cases).
   In the refined model, the proportions are reversed: Exposed → Safe
   accounts for 780 cases, Safe → Exposed for 220 cases.

**Interpretation.**

The three measurements — ranking stability, classification stability,
and model disagreement — must not be conflated:

- **Ranking stability (τ = 1.0)** is a statement about the *order* of
  assets. It is a mathematical property of the two margins, not an
  empirical observation about the safety of a migration program.
- **Classification stability (22%–25% flips)** is a statement about
  which assets cross the exposure boundary. It is a statement about
  the *magnitude* of the margin, not about its ordering.
- **Model disagreement (48.4%)** is a statement about the two margins
  assigning different labels to the same asset in the same cell. It is
  not a statement about which margin is correct.

Therefore:

> An asset whose rank is stable is not necessarily an asset whose
> exposure status is stable, and two models can agree on the rank
> while disagreeing on the label.

This is the central empirical result of QuantPlan: **stability in one
dimension does not imply stability in another**, and the choice of margin
formulation matters for the second dimension even when it does not matter
for the first.

---

## 7.6 Summary of Results

| Result | Value | Source |
|---|---|---|
| Ranking invariance (classical) | τ = 1.000 (all cells) | Exp 4, Panel A |
| Ranking invariance (refined) | τ = 1.000 (all cells) | Exp 4, Panel B |
| Monte Carlo ranking stability | τ ≈ 0.751 | Exp 3 |
| Classical classification flips | 889 / 4,000 (22.2%) | Exp 4, Panel C1 |
| Refined classification flips | 1,000 / 4,000 (25.0%) | Exp 4, Panel C2 |
| Classification disagreement | 1,937 / 4,000 (48.4%) | Exp 4, Panel D |
| Max pairwise instability | 0.454 (A7–A9) | Exp 3, Figure 4 |
| Z sensitivity of τ | None in [5, 20] | Exp 2, Figure 2 |
| X sensitivity of τ | None in [1, 10] | Exp 2, Figure 2 |
| T_cert sensitivity of τ | 0.689 → 0.822 | Exp 2, Figure 2 |

These results support the central empirical claim of QuantPlan:

> Migration decisions are stable in one dimension (ranking) and unstable
> in another (classification), and the choice of margin formulation
> changes the classification of nearly half of asset-cell pairs while
> leaving the ranking invariant.

The next section discusses what these results imply for migration
practitioners, and what they do not imply.
