# F1 — Fisher Metric Mathematical Verification (v1.0)

**Status: PASS (implementation correct) — with a structural finding that constrains FRG-BO.** Maturity: *Established* construction.

## Hypothesis (H-F1)
G(x)=∇μ∇μᵀ/σ² + 2∇logσ∇logσᵀ is symmetric PSD, derivatives are correct, behaviour is understood as observation noise shrinks.

## Setup
Fixed-hyperparameter exact GP (RBF and Matérn-5/2, lengthscale 0.3√d), n=25, d∈{1,2,6,10}, noise variance ∈{1e-2,1e-4,1e-6}, 10 seeds, 40 random + 3 near-data query points → 10,320 metric evaluations. σ = latent posterior std. Posterior cross-checked against BoTorch `SingleTaskGP` with identical fixed hyperparameters.

## Results
| Check | Result |
|---|---|
| Failed evaluations | 0 / 10,320 |
| Max asymmetry |G−Gᵀ| | 0.0 |
| Min eigenvalue (absolute / relative to λ_max) | −1.1e-9 / −4.5e-16 (PSD within 1e-8) |
| Posterior vs BoTorch: max |Δmean|, |Δvar| | 1.3e-11, 1.4e-13 |
| Autodiff vs closed-form (RBF): ∇μ, ∇logσ, G rel. error | 5.2e-11, 1.3e-5, 1.9e-10 |
| Autodiff vs central FD (h=1e-6): ∇μ max rel. err | 1.8e-5 |
| Autodiff vs central FD: ∇logσ max rel. err | 1.5e-2 (only where σ≲0.05; FD round-off from var = k − kᵀK⁻¹k cancellation) |
| **rank(G) (tol 1e-10·λ_max)** | **≤ 2 in 100 % of points** (rank 1: 25 %, rank 2: 75 %) |
| Median trace(G) by noise 1e-2/1e-4/1e-6 | 122 / 316 / 367 |
| Max trace(G) near data by noise 1e-2/1e-4/1e-6 | 4.6e4 / 3.1e6 / 2.4e8 |

## Interpretation
1. The implementation is correct: symmetric, PSD to round-off, autodiff agrees with BoTorch and closed-form gradients. The FD discrepancy in ∇logσ is FD round-off at small σ (it vanishes for σ≳0.05 and the closed-form check agrees to 1e-5).
2. **Structural fact (Established, elementary):** G is a sum of two rank-one terms, so rank(G) ≤ 2 for every d. For d>2 the ellipsoid {Δᵀ(G+λI)Δ ≤ r²} is controlled purely by the damping λ in at least d−2 directions. Any FRG-BO trust region therefore behaves like a Euclidean (λ-scaled) ball in d−2 directions unless the metric is aggregated (e.g. averaged over points/posterior samples) — this is exactly the failure mode "apparent stability caused by damping dominating the metric" and must be controlled in F3/F4.
3. Near observed points G scales like 1/σ² and diverges as noise → 0 (trace up to 2.4e8 at σ²=1e-6). Metric-based radii must be robust to this (damping or a bounded transform).

## Limitations
Fixed hyperparameters; exact GP only (RCGP metric not yet tested — F3); latent σ (observation-σ variant not tested).

## Decision
PASS → F3 allowed once F2 audit yields a distinct question. FRG-BO design must address rank ≤ 2 explicitly.
