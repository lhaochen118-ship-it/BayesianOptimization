# M2 — Adversarial Corruption in the Bump Construction (v1.0)

**Status: INCONCLUSIVE on the strict pre-registered rule. H-M2 is supported by pooled trends. Positive finding: adaptive amplification.**

## Hypothesis (H-M2)
Limited adaptive corruption reduces the information available to identify the maximiser.

## Setup
Same families, decoder and bump subsets as M1. Policies: random (non-adaptive) and GP-UCB (adaptive). Budgets C=⌊T^a⌋ with a∈{0,1/7,1/4,1/3}. Corruption is replacement by f_0(x)+ε, so a corrupted round has the same law under P_j and P_0 and contributes 0 to the KL.

Adversaries (information sets declared):
- *query_adaptive*: knows j and x, corrupts every in-support query while budget lasts.
- *query_value_adaptive*: also sees f_j(x), corrupts only if f_j(x) ≥ Δ/2.

5 seeds, 7,000 runs, 0 failed.

## Results (means over bumps × seeds × β × T)
| d | policy | adversary | C≈1.7 → 3 → 4.7: KL (no corruption → …) | identification error |
|---|---|---|---|---|
| 1 | GP-UCB | query | 1.10 → 1.08 → 1.05 → 0.84 | 0.43 → 0.49 → 0.44 → 0.55 |
| 1 | random | query | 0.49 → 0.46 → 0.44 → 0.41 | 0.55 → 0.57 → 0.60 → 0.61 |
| 2 | GP-UCB | query | 1.16 → 0.73 → 0.42 → **0.15** | 0.76 → 0.79 → 0.85 → 0.89 |
| 2 | GP-UCB | value | 1.16 → 0.41 → 0.28 → 0.17 (using only 1.0–1.5 corruptions) | 0.76 → 0.84 → 0.87 → 0.88 |
| 2 | random | query | 0.39 → 0.25 → 0.16 → 0.07 | 0.78 → 0.84 → 0.88 → 0.93 |
| 4 | all | all | ≈0 (bumps almost never hit, as in M1) | ≈1 |

Formal checks (`monotonicity_checks.csv`, 72 cells): mean KL is monotone non-increasing in C in 61/72 cells (median KL in 64/72), and error is monotone non-decreasing in 57/72 cells. The strict rule therefore fails. The violations are within Monte-Carlo noise (≈30–40 runs per cell, SE of error ≈0.07). Pooled Spearman trends of error vs C are positive and significant in every d (p = 2e-4, 8e-9, 4e-3).

**Adaptive amplification (new, empirical):** in d=2, each corruption spent removes on average **3.3 informative observations** from GP-UCB's trajectory, compared with exactly 1.0 for the non-adaptive random policy. The corrupted feedback steers the adaptive policy away from the hidden bump: the would-be KL of GP-UCB's uncorrupted trajectory falls to 49 % of its corruption-free value. The value-adaptive adversary achieves the same suppression with fewer than half the corruptions.

## Interpretation
- Corruption reduces information sharply when informative samples are scarce (d=2: about 9 in-support samples, and C≈T^{1/3} removes most of them). The effect is weak when they are plentiful (d=1: about 50 in-support samples).
- Information-set details matter: a value-adaptive adversary is about twice as budget-efficient.
- The amplification is a *vulnerability of a specific adaptive policy*, not a lower bound. A lower bound must hold for every policy, and for the minimax argument the relevant quantity is the KL that the *best* policy can secure. Turning it into a theorem requires bounding Σ_t E_j[f_j²·1{uncorrupted}] uniformly over policies (Conjectured, not proved).

## Limitations
- 5 seeds is not enough for strict per-cell monotonicity.
- d=4 is uninformative at T≤256.
- Only two policies were tested; replacement corruption only.

## Decision
H-M2 is supported in d≤2. M4 is allowed with more seeds and d∈{1,2} as the primary cells; d=4 needs a larger T or a different construction.
