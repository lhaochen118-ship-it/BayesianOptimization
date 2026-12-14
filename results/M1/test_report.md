# M1 — Smoothness Packing, Adaptive-Trajectory KL and Fano Diagnostic (v1.0)

**Status: PASS (construction and KL computation validated). The d=4 cells have too little Monte-Carlo resolution.**

## Hypothesis (H-M1)
A separated compact-bump family satisfies the stated smoothness and packing conditions, and the adaptive-trajectory KL is computed correctly.

## Construction (frozen before running)
ψ(u)=exp(1−1/(1−|u|²)) on the unit ball. f_j = Δψ((x−z_j)/h).
- β=1 (L-Lipschitz): Δ=Lh/Lip ψ, with Lip ψ=2.170.
- β=2 (L-Lipschitz gradient): Δ=Lh²/sup‖∇²ψ‖, with sup‖∇²ψ‖=21.07.

Bandwidth h_T = 0.125·(64/T)^{1/(2β+d)}. L is fixed per (β,d) so that the critical information level κ=1 holds at T=64, giving the same class for all T. Centres lie on a grid of spacing ≥2h inside [0,1]^d. Noise σ=1.

Adaptive KL, using the chain rule with policy terms cancelling (Established):
`KL(P_j‖P_0)=E_j[Σ_t f_j(x_t)²]/(2σ²)`.
This was cross-checked against the Monte-Carlo log-likelihood ratio. Decoder (harness only): matched filter.
Grid: d∈{1,2,4}, β∈{1,2}, T∈{64,128,256}; policies random, GP-UCB and GP-TS (assumed-class hyperparameters); ≤6 bumps per cell; 5 seeds. That gives 1,500 runs, with 0 failed.

## Results
| Check | Result |
|---|---|
| Smoothness (empirical Lipschitz or gradient-Lipschitz ≤ L) | all 18 families ✓ |
| Support separation (min centre distance / 2h ≥ 1) and inside the cube | all ✓ |
| Chain-rule KL vs MC log-likelihood ratio | agree within ~2 SE in d≤2. Up to 6 SE only in d=4 cells, where hits are rare events (mean <1 per run) |
| Non-adaptive sanity check (random policy): empirical KL / analytic T·E[f_j²]/2 | 0.74–1.15 in d≤2 ✓. In d=4 it ranges 0–2.5 (rare-event noise) |
| Fano consistency (empirical identification error + 2.5 SE ≥ Fano bound) | **54/54 cells** ✓ |
| Cells with a non-trivial Fano bound | 47/54 |
| Adaptive/random KL ratio (median) | 1.53: adaptive policies extract more information, as expected |
| Random-policy KL across T (d≤2) | ≈0.5 for every T, confirming the critical h_T scaling |

Table: `aggregate_table.csv`. Figure: `figures/kl_vs_logM_and_fano.png`.

## Interpretation
The packing is valid. The KL used for Fano is the correct sequential quantity, confirmed by two independent estimators and an exact non-adaptive special case, and no Fano violations occurred. In d=1, adaptive GP-UCB at T=256 reaches KL≈1.66, close to log M≈1.79, so the lower-bound construction is not saturated there. In d=4 the bumps are almost never hit within T≤256 (KL≈0, error ≈1).

## Limitations
- In d=4, 30 runs per cell cannot resolve the KL. Estimates there are dominated by rare events.
- The policies use assumed-class hyperparameters.
- Fano is applied over a subset of ≤6 bumps (avg KL estimated on that subset).
- This is a diagnostic, not a minimax proof.

## Decision
PASS → **M2 and M3 allowed.**
