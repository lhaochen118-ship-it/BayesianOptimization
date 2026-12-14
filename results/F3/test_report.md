# F3 — Fisher Geometry Under Corruption (v1.0)

**Status: FAIL (6/18 cells pass, threshold 9). H-F3 is rejected: the predictive Fisher geometry is destroyed by corruption under both GP and RCGP. The 6 passing cells are substantively negligible.**

## Hypothesis (H-F3)
Corruption changes standard-GP Fisher geometry more than RCGP Fisher geometry.

## Setup
- **Benchmarks:** Branin (d=2), Hartmann6, anisotropic quadratic d=10. n=10d+10 Sobol points, noise 0.05·sd(f).
- **Corruption:** C∈{2,4,8} random points, ±A·sd(f), A∈{10,100}. 10 seeds; 180 runs, 0 failed.
- **Models:** BoTorch MLL GP and upstream RCGP (Forrester config), each fitted on clean and on corrupted data.
- **Metric comparison:** G evaluated at 48 Sobol points + incumbent.
- **Distortion measures:** D_G = ‖G_c−G_0‖_F/‖G_0‖_F, eigen-distortion, principal angle, FITR box-weight change, and trace ratio tr(G_corrupt)/tr(G_clean).

## Results (medians)
| Quantity | GP | RCGP |
|---|---|---|
| D_G (clean → corrupt, same model class) | 0.995–1.14 | 0.95–1.00 |
| Trace ratio tr(G_corrupt)/tr(G_clean) | 0.0015–0.99 | **0.0002–0.59** |
| Posterior-mean relative RMSE, corrupted (clean ≈0.04–0.72) | 1.1–24.3 | **0.25–10.5** |

- D_G is ≈1 in every cell for **both** models. A relative distortion of 1 means the corrupted metric is ≈0 relative to the clean one: the trace ratios show the metric collapsing by 1–3 orders of magnitude.
- RCGP collapses as much as, or more than, GP. On Branin, RCGP's trace ratio is about 0.001–0.003 against GP's 0.01–0.03.
- The 6 "passing" cells (anisoquad A=10; Hartmann6 C≥4) differ by 0.003–0.13 in D_G, with both values ≈1.
- Principal angles are ≈equal for the two models. In d=2 the angle is 0, because rank(G)≤2 spans the whole space.

## Interpretation
1. **RCGP preserves the mean, not the geometry.** Its posterior mean is 2–5× more accurate under corruption, but G ∝ ∇μ∇μᵀ/Σ + … collapses because the predictive variance inflates. The inflation comes through outcome standardisation by outlier-inflated statistics and through the fitted noise and c parameters. A Fisher-weighted trust region built on RCGP would therefore inherit an almost isotropic, damping-dominated geometry under corruption (compare F1: rank ≤ 2).
2. The F3 hypothesis is rejected for the upstream RCGP configuration.
3. One cheap, pre-declared redesign is being tested: **F3-R**, robust median/MAD outcome scaling before RCGP. A smoke test already suggests it does not rescue the geometry on Branin.

## Limitations
- Upstream RCGP configuration only.
- Latent-variance Fisher metric.
- 10 seeds.
- Random corruption only.

## Decision
FAIL → F4 (robust Fisher TR pilot) is **blocked** unless F3-R reverses the result.
