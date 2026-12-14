# M3 — Oracle Adaptation Gap, Six-Expert Bank (v1.0, pilot 10 seeds)

**Status: PASS (pre-registered screening rule). The adaptation gap is small (median G≈1.08) and is significant in only 1/6 cells. Aggregation identifies the corruption budget but not the smoothness.**

## Setup
- **Environment:** d=2, T=100. f is a Matérn-ν GP sample path (random Fourier features) with ν∈{1.5, 2.5}, standing in for β∈{1, 2}, and ℓ=0.2. Noise std 0.1.
- **Corruption:** oblivious random sparse, C_true∈{0, 1, 3} (=⌊T^0⌋·0, ⌊T^{1/7}⌋, ⌊T^{1/4}⌋), ±10.
- **Experts:** (ν, C), using a Matérn-ν kernel and trimming of the C largest exact-LOO residuals, then UCB.
- **Aggregation heuristic:** w ← w·exp(η·clip(r,−5,5)), with r = log predictive density (a REWARD) and η=0.5. The query comes from an expert sampled ∝ w.
- **Strategies:** oracle (the true expert), adapt_β, adapt_C, adapt_both, fixed (ν=2.5, C=0).
- 10 paired seeds; 300 runs, 0 failed.

## Results: median cumulative regret and G_T = R/R_oracle (paired; bootstrap 95 % CI for adapt_both)
| true ν, C | oracle | adapt_β | adapt_C | adapt_both | fixed | G_both [CI] | G_fixed | win-rate both vs fixed |
|---|---|---|---|---|---|---|---|---|
| 1.5, 0 | 54.5 | 42.7 | 50.9 | 59.1 | 45.2 | 1.12 [0.77, 1.30] | 0.90 | 0.4 |
| 1.5, 1 | 48.6 | 62.1 | 43.2 | 54.3 | 90.7 | 1.05 [0.81, 1.33] | 1.41 | 0.8 |
| 1.5, 3 | 56.4 | 52.5 | 69.2 | 75.4 | 100.2 | 1.15 [0.80, 1.55] | 1.73 | 0.8 |
| 2.5, 0 | 39.0 | 32.2 | 43.8 | 34.1 | 39.0 | 0.99 [0.91, 1.11] | 1.00 | 0.5 |
| 2.5, 1 | 43.8 | 31.1 | 45.4 | 38.5 | 69.4 | 1.02 [0.74, 1.25] | 1.67 | 1.0 |
| 2.5, 3 | 46.7 | 46.2 | 52.5 | 49.2 | 116.5 | **1.18 [1.02, 1.28]** | 2.88 | 1.0 |

Pre-registered rule:
- Median G_both over cells = 1.08 ≤ 1.25 ✓
- adapt_both beats fixed in 5/6 cells ✓. The 6th is the cell where fixed *is* the oracle.

Mean final aggregation weights for adapt_both (experts in the order (1.5,0),(1.5,1),(1.5,3),(2.5,0),(2.5,1),(2.5,3)):
- C_true=3: ≈100 % of weight on the C=3 experts. C_true=1: ≈100 % on C≥1. C_true=0: mass is spread.
- Between ν=1.5 and ν=2.5 the weights split roughly 0.4–0.65 / 0.35–0.6 regardless of the truth. When ν=2.5, the ν=1.5 experts even receive more weight.

## Interpretation
1. **The corruption budget is learnable** from clipped predictive scores: corrupted observations make the non-robust experts' log scores collapse. Ignoring corruption (fixed) costs 1.4–2.9× regret.
2. **Smoothness is not identified** at T=100 by predictive scores. This is consistent with the prior-art lead that adapting to smoothness is hard (Locatelli & Carpentier 2018; PRIOR_ART_NOTES.md). The "oracle" ν is not even the best expert at finite T: adapt_β beats oracle in 4/6 cells. So R_oracle is not a lower envelope, and G<1 is possible.
3. The measured adaptation cost is small, ≤ ~18 % and significant only at (2.5, 3). With 10 seeds the CIs are wide.
4. Nothing here is a regret theorem. The aggregation's interaction with adaptive data and corrupted scores is not analysed.

## Limitations
- 10 seeds; d=2 only; oblivious corruption only; one η, B.
- The "β" proxy through Matérn ν is not a Hölder class.
- The oracle is defined by the true (ν, C), not the best expert.

## Decision
PASS (screening). M3 confirmation (W3-B) is scheduled after M4 and needs 30 seeds, adaptive corruption, and a "best fixed expert in hindsight" comparator in addition to the true-parameter oracle.
