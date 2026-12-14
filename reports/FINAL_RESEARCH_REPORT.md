# Final Research Report: JARBO, FRG-BO, MABO

Scope: the three directions in the handoff spec (J0–J6, F1–F4, M1–M4), executed in Waves 0–3 with the spec's gates.

Every number below comes from `results/<TEST>/` artifacts. No test was rerun selectively, and negative results are kept. ORACLE quantities (true corruption partition, true parameters) are labelled.

## 1. Decision matrix

| Direction | Decision | Main reason |
|---|---|---|
| **JARBO** (influence-geometry robust BO) | **STOP** | The influence identity is exact (J1) and observable proxies track distortion (J3). But scalar influence is anti-correlated with damage (J2/J2R). Certificates are 27× wider than a trimming baseline (J4-R). No JARBO acquisition beats RCGP/A2RCGP and clean-data regret is 2.5–11× GP's (J5). J6 is blocked. |
| **FRG-BO** (Fisher–RKHS geometry BO) | **STOP** | The metric equals the FITR metric already published (NeurIPS 2026) and has rank ≤ 2 (F1). Our FITR re-implementation is indistinguishable from TuRBO/Euclidean TR (F2). The metric is not stable under corruption, for GP or RCGP (F3/F3-R). F4 is blocked. |
| **MABO** (minimax-adaptive BO) | **CONTINUE as a theory project, narrowed** | Valid packing and adaptive-KL machinery (M1). Corruption removes information with an empirically measured amplification for adaptive policies (M2). Expert aggregation identifies the corruption budget but not smoothness (M3, M3C). No theorem yet. |

## 2. Findings by test

### 2.1 JARBO
- **J0 (INCONCLUSIVE; baseline usable).**
  - The upstream Forrester script reproduces bitwise across 2 Kaggle sessions.
  - Cumulative regret: A2RCGP 273 < RCGP 338 < DiagnosticGP 437 < Student-t 727 ≈ GP 730.
  - The upstream test suite is broken at the pinned commit (27 failures from a missing module). This is documented and not patched.
- **J1 (PASS).** Δμ = uᵀS⁻¹g and |Δμ| ≤ 𝓘·√(uᵀS⁻¹u) hold to 5.8e-12. The bound is attained, so it cannot be tightened uniformly.
- **J2 / J2R (FAIL).**
  - The scalar 𝓘 is anti-correlated with posterior distortion: ρ ≈ −0.75, and −0.97 in d=1.
  - Reason: uᵀS⁻¹u ≤ σ_U²(x), so a large 𝓘 often sits where geometry damps it.
  - Only 𝓘 × geometry predicts damage (ρ ≈ 0.8).
- **J3 (PASS).**
  - Observable RCGP-based 𝓘̂·ĝeo tracks oracle distortion (ρ 0.81–0.98, 6/6 cells; 10/12 cells with magnitude held fixed). Count proxies give ≈0.
  - Side finding: upstream RCGP's Forrester configuration flags 46 % of clean points as outliers.
- **J4-R (FAIL).** At matched coverage, the pointwise certificate (0.998 coverage) is 16.1 wide. A trimmed GP reaches 0.957 coverage at width 0.60.
- **J5 (FAIL → STOP).**
  - No JARBO variant gives ≥10 % improvement in ≥2 settings with clean-data regret within 10 % of GP.
  - Clean-data regret / GP: LOO 2.5×, count 3.4×, pointwise 6.0×, reweighting 11.1×.
  - A simple trimmed UCB (not JARBO) wins one setting by 86 % but loses two others by >200 %.

### 2.2 FRG-BO
- **F1 (PASS, with a structural finding).** G = ∇μ∇μᵀ/σ² + 2∇logσ∇logσᵀ is PSD and matches BoTorch. rank(G) ≤ 2 always, so for d > 2 a metric trust region is a damping ball in d−2 directions. G ~ 1/σ² near data.
- **Prior art:** FITR (Kiroriwal, Pfrommer, Beyerer; arXiv:2609.31107, NeurIPS 2026) uses the identical metric in a TuRBO-style trust region. It gives no regret theory and no corruption analysis.
- **F2 (INCONCLUSIVE).** Our FITR re-implementation ≈ TuRBO ≈ Euclidean TR on Hartmann6, Ackley20 and AnisoQuad20. All paired CIs contain 0.
- **F3 / F3-R (FAIL → STOP).** Under corruption the metric collapses: trace ratio corrupt/clean 1e-4 to 0.6. This happens for both GP and RCGP posteriors and with robust output scaling (6/18 and 7/18 cells pass). RCGP's mean is 2–5× more accurate than GP's, but its metric is not more stable. H-F3 was the only remaining novelty route, so it is rejected.

### 2.3 MABO
- **M1 (PASS).** The C^∞ bump packing satisfies β∈{1,2} smoothness and separation. The adaptive chain-rule KL agrees with the Monte-Carlo LLR (d ≤ 2) and with the analytic non-adaptive value (ratio 0.74–1.15). Fano is consistent in 54/54 cells. d=4 is uninformative at T ≤ 256.
- **M2 (INCONCLUSIVE on the strict rule; H-M2 supported).**
  - KL is monotone in C in 61/72 cells and error in 57/72; pooled trends are significant.
  - In d=2, GP-UCB's KL falls 1.16 → 0.15 with C ≤ 4.7.
  - **Adaptive amplification:** each replacement corruption removes 3.3 informative observations from GP-UCB's trajectory, versus 1.0 for a non-adaptive policy.
- **M3 pilot (PASS, screening, 10 seeds).**
  - Six-expert (ν, C) aggregation with clipped log-score rewards gives median G_T = 1.08. It beats the non-robust fixed expert in 5/6 cells.
  - The corruption budget is identified; smoothness is not.
  - The true-parameter oracle is not the best expert at T=100.
- **M3C confirmation (W3-B; 30 fresh seeds, adaptive "hide" adversary, hindsight comparator):** **PASS.**
  - 1,260 runs, 0 failed.
  - Median G = 1.03; adapt_both beats fixed in 5/6 cells.
  - G's CI lies above 1 in 2/6 cells (+5 %, +12 %). The gap to the best single expert in hindsight is ≤ 13 % (cell level).
  - Ignoring the adaptive adversary costs 1.5–3.2×.
  - The corruption budget is identified: 63–93 % of the final weight sits on the right C. Smoothness is not.
  - The ORACLE is the best single expert in only 3/6 cells.
- **M4 (INCONCLUSIVE, diagnostic).** Regret slopes in T are steeper than −β/(2β+d); the CI contains the reference in 2/8 a=0 cells. The slope partly restates the construction (Δ_T is set at the critical rate). Identification error is flat in T at a=0, as critical scaling predicts. Corruption raises error in d=2.

## 3. Prior-art comparison (details: `reports/PRIOR_ART_NOTES.md`)
- **JARBO vs RCGP-UCB** (Ezzerg, Bogunovic, Knoblauch, ICML 2026): RCGP-UCB already gives sublinear regret under O(T^{1/4}) unbounded corruptions. Empirically it beats every JARBO variant here. The conditioning identity is textbook Gaussian algebra. The posterior influence function line (Altamirano et al.; Duran-Martin et al.) is close in spirit. **No remaining JARBO contribution.**
- **FRG-BO vs FITR:** the metric and trust-region use are already published. The only open angle, robustness under corruption, failed (F3/F3-R). **No remaining FRG-BO contribution.**
- **MABO vs prior work:**
  - Adaptation cost to unknown smoothness is known: Locatelli & Carpentier 2018; Hadiji 2019.
  - Corruption lower bounds for known smoothness are known: Cai & Scarlett; Bogunovic et al. 2020/2022.
  - The **joint** unknown-smoothness × unknown-budget setting with adaptive corruption, and the trajectory-amplification effect (M2), are not covered by the papers we read. They remain only leads: we did not do a full literature check of the 2025–2026 robust GP-bandit literature.

## 4. What is established, empirical, or open
- **Established / verified:** J1 identity and bound; F1 metric correctness; M1 adaptive KL and Fano.
- **Derived (elementary, ours):** uᵀS⁻¹u ≤ σ_U²; rank(G) ≤ 2 consequences; replacement corruption contributes 0 KL.
- **Empirical only:** J3 proxy quality; M2 amplification factor; M3/M3C adaptation gap and budget identification.
- **Open:** every regret theorem; the amplification bound; the joint minimax rate.

## 5. Final research decisions
1. Close JARBO and FRG-BO. Keep their negative results as appendix and workshop material (§ PAPER_RECOMMENDATION).
2. Pursue MABO as a theory-first project.
   - Target: a lower bound for joint (β, C)-adaptation under adaptive corruption, plus an upper bound for a budget-adaptive aggregation.
   - Smoothness adaptation should be treated as known-hard (prior art), not as a contribution.
3. No claim of outperforming existing BO methods is supported by these experiments.
