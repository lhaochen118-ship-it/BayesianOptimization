# J3 — Observable Influence Estimation (v1.0)

**Status: PASS (pre-registered rule: 6/6 cells). Holds in 10/12 cells when magnitude is held fixed. Caveat: upstream RCGP config has a high false-positive rate on clean data.**

## Hypothesis (H-J3)
A proxy built only from (X, y) tracks oracle influence or distortion better than a corruption-count-only proxy. Following J2, the primary target is the **pointwise** quantity 𝓘̂·ĝeo, not the scalar 𝓘.

## Setup
- **Data:** synthetic GP prior samples, n=40, d∈{1,2,6}, noise std 0.1. Corruption C∈{0,2,4}, ±A with A∈{10,100}. Regimes: random sparse, and leverage-targeted (diagnostic). 20 seeds, giving 540 runs, 0 failed.
- **Estimators** (labels hidden):
  - exact closed-form LOO z-scores from a full-data MLL GP, flagging z>3 (`loo`) or z>τ_n=√(2 log(2n/δ)) (`threshold`);
  - points outside the RCGP plateau, using the upstream config (`robust_weights`).
- Each estimator then refits a GP on the estimated-clean set and computes Ŝ, ĝ, 𝓘̂ and ĝeo(x).
- **Oracle:** GP fitted on the true clean set.
- **Count-only proxies:** RCGP-estimated count, and the true count (oracle).

## Results
Spearman correlation with oracle RMS distortion, pooled over C and A within each (d, regime) cell:

| cell | count proxy | true count | LOO 𝓘̂·ĝeo | threshold | RCGP 𝓘̂·ĝeo |
|---|---|---|---|---|---|
| d1 leverage | −0.02 | 0.10 | 0.82 | 0.81 | 0.81 |
| d1 random | 0.11 | 0.30 | 0.73 | 0.84 | 0.89 |
| d2 leverage | 0.07 | 0.30 | 0.94 | 0.94 | 0.94 |
| d2 random | 0.02 | 0.21 | 0.87 | 0.87 | 0.92 |
| d6 leverage | 0.02 | 0.32 | 0.85 | 0.93 | 0.96 |
| d6 random | 0.06 | 0.34 | 0.91 | 0.92 | 0.98 |

All three estimators beat both count proxies in 6/6 cells.

**Sensitivity analysis: magnitude held fixed** (pooling over A lets magnitude dominate), RCGP estimator:
- 𝓘̂·ĝeo beats the true count in 10/12 (d, regime, A) cells. It fails in d1-random A=10 (0.47 vs 0.56) and is a tie in d1-leverage A=10 (0.21 vs 0.20).
- Scalar 𝓘̂ alone is again *negative* in d=1 (−0.15 to −0.31), which replicates J2.
- Ratio of bound summary to actual RMS distortion: median 0.86–1.62.

Other metrics (RCGP / LOO / threshold):

| Metric | RCGP | LOO | threshold |
|---|---|---|---|
| Underestimation frequency 𝓘̂<𝓘 | 3–15 % | 38–59 % | 33–65 % |
| F1 of outlier detection | 0.94–0.97 | 0.27–0.43 | 0.30–0.46 |
| Pointwise coverage of |Δμ(x)| by 𝓘̂·ĝeo(x), median | ≈1.0 in all cells | ≈1.0 | ≈1.0 |
| Clean data (C=0): false-positive rate per point | **0.46** | 0.001 | 0.000 |
| Clean data: fraction of runs with ≥1 flag | **100 %** | 3 % | 0 % |

## Interpretation
- **Positive:** observable pointwise influence, built from RCGP-detected support, tracks the oracle distortion far better than any count-based proxy. It rarely underestimates 𝓘 (3–15 %). The improvement is largely explained by near-perfect detection at these magnitudes (F1≈0.95), so it is close to the oracle whenever detection succeeds.
- **Negative:** LOO from a full-data GP is a poor detector (the corrupted points inflate the fitted noise), and it underestimates 𝓘 about half the time.
- **Caveat:** with the upstream config (plateau 0.75, c = empirical std, standardisation), RCGP flags about 46 % of points on *clean* data. A JARBO policy using it must handle clean-data false positives: a spurious 𝓘̂>0 means needless widening.
- Underestimation of 3–15 % means 𝓘̂ is **not** an upper certificate. No one-sided guarantee is claimed.

## Limitations
- Large magnitudes (10, 100) make detection easy. Small-magnitude or adaptive corruption was not tested here.
- Fixed design, not sequential.
- Hyperparameters are refitted on estimated sets, so the identity is exact only conditionally on them.

## Decision
PASS → **J4-R (pointwise certificate coverage and sharpness) and J5 (pilot) are allowed.** J4 in its original scalar form stays blocked (J2).
