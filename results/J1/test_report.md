# J1 — Exact Influence Decomposition Verification (v1.0)

**Status: PASS (with one documented definitional deviation)** · Maturity: *Established* (Gaussian block conditioning) — numerically verified.

## 1. Hypothesis (H-J1)
With a fixed kernel, fixed hyperparameters, fixed mean and Gaussian noise, for clean set U and corrupted set C,
`μ_{U∪C}(x) − μ_U(x) = u(x)ᵀ S⁻¹ g` and `|Δμ(x)| ≤ √(gᵀS⁻¹g) · √(u(x)ᵀS⁻¹u(x))`.

## 2. Mathematical assumptions
Same RBF kernel (outputscale 1, isotropic lengthscale 0.25·√d), zero mean, same noise variance in both posteriors; no hyperparameter refitting; partition known to the harness only (ORACLE).
Proof sketch (Established): Schur-complement / sequential conditioning gives μ_{U∪C} = μ_U + Cov_U(f(x), y_C) Var_U(y_C)⁻¹ (y_C − μ_U(X_C)) with Var_U(y_C) = K_CC|U + σ²I = S; the bound is Cauchy–Schwarz in the S⁻¹ inner product.

## 3. Data / corruption
Synthetic GP prior samples, n=30 uniform points, d∈{1,2,6,10} with |C|∈{1,2,3,4}; additive ±A, A∈{10,100}; noise variance 1e-2 ("well") and 1e-8 ("ill"); 1000 query points; 20 seeds → 320 cases.

## 4. Results
| Quantity | Value |
|---|---|
| Runs / failed | 320 / 0 |
| Max identity error, noise 1e-2 regime (all 160) | **5.8e-12** |
| Max bound violation, noise 1e-2 regime | **4.1e-12** |
| Max identity error, cond(K)<1e8 (266 cases) | 2.3e-6 |
| Cases with cond(K)<1e8 and error >1e-7 | 7 (all noise 1e-8, all d=2) |
| Max error / (cond(K)·eps·max|Δμ|) | 1.18 |
| Max relative identity error (all) | 1.6e-7 |
| Max Cauchy–Schwarz tightness max_x |Δμ|/bound | 1.0013 (>1 only by round-off in ill regime) |

Figure: `figures/identity_error_vs_cond.png`.

## 5. Numerical deviations
The frozen config contained two notions of "well-conditioned": the noise regime (σ²=1e-2) and cond(K)<1e8. Under the noise-regime definition the gate passes by 5 orders of magnitude. Under the cond(K)<1e8 definition, 7/266 near-noiseless cases exceed the absolute 1e-7 tolerance; their errors sit exactly at the forward-error level cond·eps·|Δμ| (ratio ≤1.18) with |Δμ| up to ~8e3, i.e. they are float64 round-off, not a defect of the identity. This is reported, not removed.

## 6. Interpretation
The identity and bound hold to machine precision. The bound is attained (tightness ≈1) at some query points, so it cannot be uniformly tightened in this geometry. This confirms only the *oracle* decomposition; it says nothing yet about observable estimation of 𝓘 (J3).

## 7. Limitations
Fixed, known hyperparameters; Gaussian likelihood only; does not transfer automatically to RCGP (weighted) posteriors; partition is oracle.

## 8. Decision
PASS → **J2 allowed**; J3 allowed once J0 passes.
