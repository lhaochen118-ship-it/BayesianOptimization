# FRPE-RCGP — prior-art matrix and mandatory questions (spec `handoff_v3/08`)

Date: 2026-12-15.

**Reading status.** The table below records how each source was actually read. Nothing here is a novelty claim.
Per spec 08, no "first" claim is made, because papers 5–9 were not read and no exhaustive follow-up search was done.

| # | Paper | How read |
|---|---|---|
| 1 | Ezzerg–Bogunovic–Knoblauch, arXiv 2511.15315v2 (RCGP-UCB) | Sub-agent. Chars 0–40k and 140k–end verbatim; the middle as a model summary; the end of Appendix D, the conclusion and the bibliography were truncated |
| 2 | Bogunovic–Li–Krause–Scarlett 2022 (RGP-PE), arXiv 2202.01850 | Sub-agent, arXiv HTML. Algorithm, Lemma 2, Theorem 3 and practical defaults read |
| 3 | Bogunovic–Krause–Scarlett 2020 (Fast-Slow GP-UCB) | Only via the Cai–Scarlett summary (their Theorem 9) and the spec. **Not read directly** |
| 4 | Cai–Scarlett 2021, arXiv 2008.08757 | Sub-agent. §2.2, §3.2, Theorem 3, §4.6 verbatim; Appendix B as a summary |
| 5–9 | Xu et al. 2026; Sinaga et al. 2025; Saday et al. 2025; Ziomek et al. 2024; Sandberg et al. 2026 | **Not read.** Spec summary only |
| — | Web search (2023–2026) for a "Cγ_T" corrupted GP-bandit result | Nothing found. This is not an exhaustive search |

**Details** (practical defaults, extra rates, side observations, the 14 papers citing RGP-PE, and verified titles): `reports/PRIOR_ART_READING_NOTES_DETAIL.md`.

## Matrix

| Paper | Objective | Function class | Kernel | Corruption model | Adversary information | Budget known? | Magnitude bounded? | Algorithm | Regret rate | Repeats? | Phases? | Exact gap vs FRPE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RCGP-UCB (FC / A2), 2511.15315 | cumulative regret | RKHS ‖f‖_k ≤ B | general (RBF, Matérn) | FREQ: count T_c of rounds with c_t ≠ 0; c_t ∈ ℝ∪{∞} | sees x_t (ε_t not specified) | yes (T_c is an input) | **no** | sequential UCB on the RCGP (P-IMQ) posterior, with a Ψ(T_c)-inflated width | FC Õ(Ψ(T_c)(1+√T_c)√(βT(γ+T_c))); A2 Õ((1+T_cΨ²)√(βT(γ+T_c))); tolerates T_c = T^α, α < 1/4 (FC) or < 1/7 (A2) | no | no | multiplicative ≈ T_c²√T penalty; in-plateau corruption not treated; no repeats, aggregation or lower bound. FRPE: additive Z·C_cap·γ·H |
| RGP-PE, 2202.01850 | cumulative regret | RKHS | general | ADD: Σ\|c_t\| ≤ C (bounded total magnitude) | adaptive | yes (C known) | yes (via the total) | rare-switching design, repeats n ≥ ⌈lψ⌉, phased elimination, unweighted per-point average → KRR | O*(β√(Tγ) + Cγ^{3/2}) | **yes** | **yes** | no robust weighting: an unbounded single corruption breaks it. Its per-point Cauchy–Schwarz gives γ^{3/2}; our P3 grouping gives γ·H (R1, unaudited) |
| Fast-Slow GP-UCB, AISTATS 2020 | cumulative regret | RKHS | general | ADD: Σ max_x\|c_t(x)\| ≤ C | adaptive | **no** | yes | randomised fast/slow GP-UCB layers | O((B+C+√ln(1/δ))√(γT) + γ√T) (per the Cai–Scarlett summary) | no | no | multiplicative C·R⁽⁰⁾; bounded magnitude |
| Cai–Scarlett 2021 | lower bounds | RKHS | SE, Matérn | ADD: Σ max_x\|c_t(x)\| ≤ C, \|c_t\| ≤ B0 | knows the player's distribution Φ_t | yes (the bound holds even if C is known) | yes | — (lower bound; deterministic algorithms, noiseless) | SE Ω(C(log T)^{d/2}); Matérn Ω(C^{ν/(d+ν)}T^{d/(d+ν)}) (+ standard lower bounds) | — | — | **does not transfer to count-FREQ** (corrected 2026-12-16: neither model contains the other). R1 (an ADD statement) is consistent with it; for FREQ see the D5 bound in FRPE_D2_D5_THEORY |
| Xu–Wang–Singh 2026 (not read) | regret | MAB / linear | — | total-magnitude poisoning | — | known; conservative variant for unknown | yes | robust TS | — | — | — | not nonparametric GP, not FREQ |
| Sinaga et al. 2025 RCaGP (not read) | regression / BO | GP | — | outliers | — | — | — | robust plus computation-aware GP | — | — | — | approximation boundary only |
| Saday et al. 2025 (not read) | robust satisficing | GP | — | different adversary | — | — | — | — | — | — | — | different objective |
| Ziomek et al. 2024; Sandberg et al. 2026 (not read) | hyperparameter / prior selection | GP | — | none | — | — | — | — | — | — | — | not the corruption problem |
| **FRPE-RCGP (this repo)** | cumulative regret | RKHS, finite arms | general (κ ≤ 1 scaled) | FREQ count C, unbounded magnitude, **including in-plateau** | query-adaptive (sees x_t, not ε_t); predeclared-order design | yes (C_cap); budget-free variant T2 | **no** | epochal rare switching + repeats + fixed-centre P-IMQ + precision aggregation + elimination with β_h + Δ_h | Õ(β√(γT) + Z_rep·C_cap·γ·H) (T1, SELF_AUDITED_ONLY); vacuous constants for T ≲ 10⁸ | yes | yes | — |

## Mandatory questions (spec 08)

1. **Does any RCGP work already combine P-IMQ with rare switching?**
   - Not in RCGP-UCB, whose algorithms are plain sequential UCB, as read.
   - Not in RGP-PE, which uses unweighted averages.
   - Answer: **not found** in the papers read. Papers 5–9 and a full citation sweep were not checked.

2. **Does the RGP-PE proof allow heteroscedastic, response-dependent pseudo-variances?**
   - **No.** RGP-PE feeds an unweighted per-point average into homoscedastic KRR.
   - Our P2 needed a new ingredient for this: a clean-only martingale with a predictable clean indicator, plus A ⪰ V.
   - The reason is that the P-IMQ pseudo-variance v_i depends on y_i, and therefore on the noise.

3. **Is Replication-Dilution a direct corollary of robust mean estimation, or a new kernelized leverage
   statement?**
   - **Partly classical.** The per-arm form (P1) has bounded-influence weights, C of n samples contaminated, and
     bias ≤ Z·C/√n in units of the standard deviation. That is a standard contamination argument for a
     one-step weighted mean with a fixed centre.
   - What is not classical, as far as we found, is the kernel step P3. The corruption term enters as
     σ_h(x)·√(Σ_a C²_{h,a}/n_{h,a}), using the operator-norm bound Φ̃ᵀ(I+Φ̃Φ̃ᵀ)⁻¹Φ̃ ⪯ I.
   - Our honest claim is only this: "P1 is classical-style; P3 is the new part relative to RGP-PE's Lemma 2."

4. **Is there existing robust GP regression for weighted repeated samples under adversarial contamination?**
   - Not found. RCGP (Altamirano et al. 2024) weights observations but does not repeat queries. RGP-PE repeats
     queries but does not weight them.
   - The search was not exhaustive, and RCaGP (2025) was not read.

5. **Does a lower bound cover FREQ count corruption with unbounded magnitude and the same adversary timing?**
   - Cai–Scarlett cover ADD with bounded magnitude. **Corrected 2026-12-16:** their bound does **not** transfer
     to count-FREQ, because neither model contains the other.
   - New (D5, SELF_AUDITED_ONLY): R_T ≥ (C/8) sup_ε ε M(ε). This is Ω(K·C·B) for K independent arms and
     Ω(B C^{ν/d} T^{1−ν/d}) for Matérn with d > ν.
   - A lower bound specific to **in-plateau** FREQ corruption, at our timing, is given only by our own T3:
     two-point, Ω(C·B). A γ-dependent version is **open**.

6. **Can Cγ_T be derived from the RGP-PE proof, or does the sum remain Cγ_T^{3/2}?**
   - Our analysis (Remark R1) says the γ^{1/2} loss comes from RGP-PE's per-point Cauchy–Schwarz,
     C√u_h/(λ·u_min).
   - Grouping corrupted mass per epoch with the operator-norm bound gives C·γ·log T.
   - This is consistent with the Cai–Scarlett lower bounds (checked), but it is **SELF_AUDITED_ONLY**.
   - If it holds, it would improve on all prior corrupted-sample upper bounds in Cai–Scarlett's Table 1, which
     have the form C·R⁽⁰⁾. That is precisely why it needs an independent audit before any claim.

## Conclusion for gate G1 (prior art)

- **PASS (bounded)**: the matrix and all 6 answers are filled.
- Novelty is restricted to: "in the papers read, no algorithm combines P-IMQ weighting, repeats, precision
  aggregation and phased elimination for FREQ corruption with in-plateau handling."
- No "first" claim is made.
