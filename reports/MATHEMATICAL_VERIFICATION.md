# Mathematical Verification

Labels: **Established** = standard result, re-derived here and numerically checked. **Derived (this project)** = elementary consequence we proved, which needs checking against the literature before any claim of novelty. **Unresolved** = conjectured or not proved.

Setting (unless stated): f ~ GP(0, k) with fixed, known hyperparameters. Gaussian observations y = f(x) + ε, ε ~ N(0, σ_n²). U = clean index set and C = corrupted index set. The partition is **ORACLE**: known only to the harness.

---

## 1. Gaussian conditioning influence identity (Established; J1)

**Claim.** Let μ_U and Σ_U be the posterior given y_U. Define
- u(x) = Cov_U(f(x), y_C)
- S = Var_U(y_C) = K_{CC|U} + σ_n² I
- g = y_C − μ_U(X_C)

Then

  μ_{U∪C}(x) − μ_U(x) = u(x)ᵀ S⁻¹ g,  and  |Δμ(x)| ≤ 𝓘 · √(u(x)ᵀS⁻¹u(x)),  where 𝓘 = √(gᵀS⁻¹g).

**Proof.**
1. Condition sequentially, first on y_U and then on y_C. Under the U-posterior, (f(x), y_C) are jointly Gaussian with cross-covariance u(x) and covariance S. Gaussian conditioning therefore gives the first identity.
2. For the bound, use Cauchy–Schwarz in the S⁻¹ inner product: |uᵀS⁻¹g| ≤ ‖S^{-1/2}u‖·‖S^{-1/2}g‖. ∎

**Numerical check (J1).** 320 cases.
- Noise 1e-2: identity error ≤ 5.8e-12 and bound violation ≤ 4.1e-12.
- Near-noiseless cases: errors are at the forward-error level cond(K)·eps·|Δμ| (ratio ≤ 1.18), i.e. round-off.
- The bound is attained (tightness ≈ 1.0), so it cannot be tightened uniformly.

## 2. Leverage bound uᵀS⁻¹u ≤ σ_U²(x) (Derived, elementary)

**Claim.** u(x)ᵀS⁻¹u(x) = σ_U²(x) − σ_{U∪C}²(x) ≤ σ_U²(x). Hence |Δμ(x)| ≤ 𝓘 · σ_U(x).

**Proof.** The posterior variance update under the same conditioning is σ²_{U∪C}(x) = σ²_U(x) − uᵀS⁻¹u, and σ²_{U∪C}(x) ≥ 0. ∎

**Consequence.** A certificate built from the scalar 𝓘 alone scales with the *prior-to-U* uncertainty. It is uniformly loose wherever σ_U is large. J4-R confirms this: the scalar certificate has width 136, while the pointwise one has width 16.1 and trimming has width 0.60.

## 3. Exact LOO for GPs (Established; Rasmussen & Williams eq. 5.12)

μ_{−i} = y_i − α_i / [K⁻¹]_ii and σ²_{−i} = 1/[K⁻¹]_ii, with α = K⁻¹y and K including noise.

This is used for the LOO proxies (J3, J5) and for the trimming experts (M3). It was checked against brute-force refits in the unit tests of `core/gp.py`.

## 4. Pullback Fisher metric has rank ≤ 2 (Established construction; rank fact elementary; F1)

G(x) = ∇μ∇μᵀ/σ² + 2∇logσ∇logσᵀ, the Fisher information of N(μ(x), σ²(x)) pulled back to x.

This is identical to FITR's metric (Kiroriwal et al., Cor. D.2) under Σ = σ².

**Claim.** G is symmetric PSD and rank(G) ≤ 2 for every d.

**Proof.** G is the sum of two PSD rank-one matrices. ∎

**Consequences.**
- For d > 2, any trust region {Δᵀ(G + λI)Δ ≤ r²} is a λ-ball in at least d−2 directions.
- G ~ 1/σ² near data, so it diverges as σ_n → 0.

**Numerical check (F1).** 10,320 evaluations.
- Rank ≤ 2 at 100% of points.
- PSD to −4.5e-16 relative.
- Posterior mean and variance match BoTorch to 1e-11.
- Closed-form gradients agree with autodiff to 1e-10.

## 5. Adaptive-trajectory KL (Established; M1)

For an adaptive policy π with x_t = π_t(history) and Gaussian noise σ, the policy terms cancel in the chain rule. Therefore

  KL(P_j^π ‖ P_0^π) = E_j[ Σ_t (f_j(x_t) − f_0(x_t))² ] / (2σ²).

**Numerical check (M1).**
- Agrees with the Monte-Carlo log-likelihood ratio within ~2 SE for d ≤ 2.
- Matches the analytic non-adaptive value T·E[f_j²]/2σ² with ratio 0.74–1.15.

## 6. Fano bound over a bump packing (Established; M1)

f_j = Δψ((x − z_j)/h), where ψ is the C^∞ bump and centres are spaced ≥ 2h apart.

**Smoothness constants (computed numerically).**
- Lip ψ = 2.170 and sup‖∇²ψ‖ = 21.07.
- Hence Δ = Lh/2.170 for β = 1 and Δ = Lh²/21.07 for β = 2.
- All 18 families were checked empirically.

**Fano.** For any estimator ĵ,

  P(ĵ ≠ j) ≥ 1 − (avg_j KL(P_j‖P_0) + log 2)/log M.

Consistency check: 54/54 cells satisfy it (empirical error + 2.5 SE ≥ bound).

## 7. Replacement corruption removes information (Derived, elementary; M2)

If the adversary replaces the observation in round t by f_0(x_t) + ε_t, then round t has the same conditional law under P_j and P_0. It therefore contributes 0 to the chain-rule sum. So

  KL_corrupted = E_j[ Σ_{t uncorrupted} f_j(x_t)² ] / (2σ²) ≤ KL_clean-trajectory-of-the-corrupted-run.

**Unresolved.** E_j is taken under the *corrupted* trajectory law. For an adaptive policy, corruption changes where the policy queries afterwards.

M2 measured this amplification at 3.3 informative observations lost per corruption for GP-UCB in d = 2, versus exactly 1.0 for a non-adaptive policy. We have **no** bound on the amplification factor for general policies. A lower-bound theorem must hold for all policies, so it can only use the non-adaptive "1 per corruption" accounting, unless a policy-independent argument is found.

## 8. Counterexamples / refuted claims

| Claim | Status | Evidence |
|---|---|---|
| Scalar influence 𝓘 predicts posterior distortion better than the corrupted-point count | **Refuted** | J2/J2R: ρ(𝓘, distortion) ≈ −0.75 (−0.97 in d=1), anti-correlated. Only 𝓘·geometry (ρ ≈ 0.8) is predictive, as §2 explains. |
| A scalar-𝓘 certificate gives useful coverage | **Refuted (useless width)** | J4-R: width 136 vs 0.60 for trimming. |
| The pointwise certificate is competitive | **Refuted** | J4-R: coverage 0.998 but width 27× trimming. |
| The Fisher metric is stable under corruption (H-F3) | **Refuted** | F3/F3-R: trace ratio 1e-4 to 0.6 for both GP and RCGP metrics. |
| The true-parameter "oracle" expert is the regret-optimal expert at finite T | **Refuted** | M3: adapt_β beats the oracle in 4/6 cells, so G_T < 1 is possible. |
| Regret slope at critical scaling equals −β/(2β+d) | **Not supported** | M4: CI contains the reference in 2/8 cells. Slopes are steeper, and the slope partly restates the construction. |

## 9. Unresolved claims (not proved, no claim made)

1. A regret bound for JARBO-type influence-weighted acquisition (J6 was never reached, since J5 failed).
2. A regret bound or adaptation-cost theorem for expert aggregation with clipped log-score rewards under adaptive corruption (M3). The aggregation was used as a heuristic only.
3. A minimax lower bound for the joint unknown-smoothness × unknown-corruption-budget setting. M1/M2/M4 give only consistent diagnostics. Prior art covers the two separate pieces: Locatelli & Carpentier 2018 and Hadiji 2019 for smoothness adaptation, and Cai & Scarlett for corruption lower bounds.
4. Any convergence or regret statement for a Fisher-metric trust region (FITR has none either).
