# J2 — Influence Geometry vs Corruption Count (v1.0) + J2R confirmation

**Status: J2 FAIL (pre-registered rule) · J2R FAIL (narrowly) · Decision: REDESIGN the JARBO influence quantity.**

## Hypothesis (H-J2)
Equal corruption counts produce materially different posterior distortion, and the oracle influence 𝓘 = √(gᵀS⁻¹g) explains those differences.

## Setup
Fixed-hyperparameter exact GP (RBF, ℓ=0.25√d, σ²=1e-2), n=40, d∈{1,2,6}, k=3 corrupted points, magnitude 100 with random signs. Sets: high-leverage (largest diag of K(K+σ²I)⁻¹), low-leverage, correlated cluster, random. J2: seeds 0–19. J2R: fresh seeds 100–119 with a rule fixed before running. Distortion = RMS of μ_bad − μ_clean over 2,000 query points. 240 runs each, 0 failed.

## Results
| Metric | J2 | J2R (fresh seeds) |
|---|---|---|
| Median RMS-distortion ratio high/low leverage (bootstrap 95 % CI) | 2.30 [1.44, 3.12] | 1.77 [1.62, 2.77] |
| Paired Wilcoxon p (high vs low) | 0.011 | 0.10 |
| Spearman ρ(𝓘, distortion), pooled | **−0.76** | **−0.74** |
| ρ(𝓘, distortion) within d=1 / 2 / 6 | −0.97 / −0.88 / +0.86 | −0.96 / −0.83 / +0.85 |
| Spearman ρ(𝓘·mean geometric factor, distortion), pooled | 0.85 | 0.80 |
| ρ(𝓘·geo) within d=1 / 2 / 6 | 0.66 / 0.72 / 0.94 | 0.48 / 0.67 / 0.92 |
| Max posterior-variance distortion | 0 (fixed hyperparameters: variance is independent of y) | 0 |

## Interpretation
1. **Geometry matters (supported):** with identical count and magnitude, distortion varies by about 2× between high- and low-leverage sets (CI excludes 1 in both runs). Statistical strength is moderate (Wilcoxon p=0.011 then 0.10).
2. **The scalar 𝓘 is the wrong summary (negative result, replicated):** in d=1,2, 𝓘 is strongly *anti*-correlated with distortion. Corrupted points in dense regions are well predicted by clean neighbours (small S), which gives a huge standardized residual and large 𝓘. Yet their effect on μ is small because the geometric factor √(uᵀS⁻¹u) is small. Isolated (high-leverage) points behave the other way round. In d=6 every point is effectively isolated and the sign flips.
3. Only the pointwise product 𝓘·√(u(x)ᵀS⁻¹u(x)), which is the J1 bound itself, tracks distortion (ρ≈0.8). It still falls short of the pre-registered within-dimension threshold at d=1 in J2R.
4. **Derived in this project (elementary):** uᵀS⁻¹u = Var_U f(x) − Var_{U∪C} f(x) ≤ σ_U²(x), hence |Δμ(x)| ≤ 𝓘·σ_U(x). The J3/J4 candidate (√β + λ𝓘)σ̂(x) is therefore a valid-form relaxation *when 𝓘 is known*. By point 2, though, it is loosest exactly where corruption is least harmful (dense regions), so its sharpness is in doubt.

## Consequences for JARBO
- A global uncertainty multiplier driven by scalar 𝓘 is mis-specified. It would inflate exploration most when the corruption does the least damage.
- The redesign must keep the pointwise geometric factor, e.g. a width term ∝ 𝓘̂·√(û(x)ᵀŜ⁻¹û(x)), or must bound 𝓘·geo jointly.
- J4 in its original form (B=(√β+𝓘̂)σ̂) is **blocked**. A redesigned pointwise certificate (J4-R) is allowed only after J3 shows an observable proxy for the *pointwise* quantity.

## Limitations
Fixed hyperparameters (refitting would also distort the variance). Gaussian likelihood, not RCGP. A single magnitude (100). Leverage defined from the clean design.
