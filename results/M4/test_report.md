# M4 — Regret Scaling in the Bump Construction (v1.0, diagnostic)

**Status: INCONCLUSIVE (diagnostic only). The a=0 bootstrap CI contains the reference exponent −β/(2β+d) in only 2/8 cells.**

## Setup
- Construction: the M1/M2 bump families with the query_value_adaptive adversary.
- Grid:
  - d ∈ {1,2}
  - β ∈ {1,2}
  - T ∈ {64,128,256}
  - C = ⌊T^a⌋ with a ∈ {0,1/7,1/4,1/3}
  - Policies: random and GP-UCB
- Seeds 100–119 (fresh, disjoint from M1–M2).
- 10,240 runs, 0 failed.
- Primary metric: the log-log slope of mean simple regret against T. CIs come from a per-T bootstrap (1000 resamples).

## Results (slopes; full table in `aggregate_results.json`)
| d | β | ref −β/(2β+d) | GP-UCB a=0 slope [CI] | random a=0 slope [CI] |
|---|---|---|---|---|
| 1 | 1 | −0.33 | −0.99 [−1.74, −0.28] ✓ | −1.73 [−2.06, −1.36] ✗ |
| 1 | 2 | −0.40 | −0.67 [−1.35, −0.08] ✓ | −1.61 [−2.04, −1.19] ✗ |
| 2 | 1 | −0.25 | −0.64 [−0.83, −0.46] ✗ | −0.65 [−0.83, −0.47] ✗ |
| 2 | 2 | −0.33 | −0.65 [−0.84, −0.46] ✗ | −1.11 [−1.26, −0.94] ✗ |

- **Slopes are steeper than the reference in every cell.** The two "consistent" cells only have wide CIs in d=1 with GP-UCB.
- **Identification error is roughly flat in T at a=0.** It is ≈0.4–0.5 in d=1 and ≈0.7–0.8 in d=2. This is the expected signature of critical scaling Δ_T ∝ T^{−β/(2β+d)}: the problem stays equally hard as T grows.
- **Corruption (d=2):**
  - Error rises from ≈0.77 to 0.9+.
  - KL collapses to ≈0.05–0.15 at a=1/3, the same as in M2.
  - Slopes change little, because regret is still driven by Δ_T.

## Interpretation and caveats
- The bump height is set to Δ_T ∝ T^{−β/(2β+d)} by design. The regret slope therefore partly restates the construction, so it is not an independent test of a rate.
- Steeper slopes appear because mean regret mixes Δ_T with the success probability, and the constants change across T. Only 3 T values are used, so the slope estimates are coarse.
- No lower-bound theorem is claimed. M4 only confirms that the construction behaves consistently (critical regime at a=0, corruption degrades identification). It does not confirm a minimax rate.

## Negative results preserved
- 6/8 a=0 cells do not contain the reference exponent.
- In d=1 the random policy reaches slope ≈ −1.6 to −1.7.
