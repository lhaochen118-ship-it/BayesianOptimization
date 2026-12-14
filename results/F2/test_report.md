# F2 — FITR Re-implementation and Prior-Art Audit (v1.0)

**Status: INCONCLUSIVE as a reproduction. No official code exists, the paper's benchmarks were not run, and on synthetic benchmarks FITR ≈ TuRBO ≈ Euclidean TR. A distinct research question for FRG-BO remains → F3 allowed.**

## Prior-art audit (verified from arXiv:2609.31107v3; see reports/PRIOR_ART_NOTES.md)
- **Metric:** FITR's pullback Fisher metric G = ∇μ∇μᵀ/Σ + ∇Σ∇Σᵀ/(2Σ²) is *identical* to the FRG-BO metric. The metric is prior art.
- **Implemented FITR:** uses the diagonal of G with damping ε = mean diag(G) and volume-normalised box weights, inside unchanged TuRBO control logic.
- **Theory:** only an acquisition-gradient bound; no regret or convergence theorem; no corruption or robustness analysis.
- **Code:** no public code was found, so the method was re-implemented from the text.
- **Paper results:** mixed. FITR is better than TuRBO-REI on 6/9 benchmarks and worse on 3/9; the paper reports no significance tests.

## Re-implementation setup
- **Methods:** Euclidean TR, lengthscale TR (TuRBO), and FITR, all sharing the same TuRBO-style control logic (success tolerance 10, failure tolerance min(max(4,d),20), length 0.8 in [0.5⁷, 1.6]), LogEI, and an `optimize_acqf` budget of 5 restarts / 256 raw samples.
- **Benchmarks:** Hartmann6, Ackley20 and an anisotropic quadratic in d=20. T=200, noiseless, 10 paired seeds; 90/90 runs, 0 failed.
- **Deviations from the paper:**
  - synthetic benchmarks instead of the paper's Mujoco/MOPTA/Rover/etc.;
  - exact autodiff Fisher diagonal instead of the MC score estimate;
  - protocol n_init instead of 30;
  - TR re-initialised at the incumbent instead of a full restart.

## Results (simple regret at T=200, median over 10 seeds)
| Benchmark | Euclidean | Lengthscale (TuRBO) | FITR | FITR − TuRBO, paired median [95 % CI] | FITR win-rate |
|---|---|---|---|---|---|
| Hartmann6 | 0.0008 | 0.0011 | 0.0011 | 0.0000 [−0.0017, 0.0004] | 0.5 |
| Ackley20 | 7.654 | 7.686 | 7.672 | 0.49 [−1.25, 1.29] | 0.4 |
| AnisoQuad20 | 0.0088 | 0.0077 | 0.0081 | −0.0002 [−0.0043, 0.0057] | 0.5 |

Wall-clock: FITR's median time is comparable to Euclidean TR and about 1.6× TuRBO's. The FITR runs all landed in one shard on a different Kaggle session, so timing is only roughly comparable.

Figure: `figures/simple_regret.png`.

## Interpretation
- No difference between the three box geometries is detectable on these benchmarks (all CIs contain 0).
- This does not contradict the paper, whose gains appear on specific high-dimensional real-world problems that were not run here. It does mean we have **no evidence of an advantage of the FITR geometry** to build on.
- Reproducing the published numbers would need the paper's benchmarks (Mujoco, etc.) and its code, which is not public.

## Decision
- Treat FITR as a *baseline re-implementation*, not a validated reproduction.
- The only remaining novelty question is **robustness under adversarial corruption**, which FITR does not address. Its success rule and TR centre use raw observed values.
- **F3 (geometry under corruption) is allowed.** No novelty claim may rest on the metric itself.
