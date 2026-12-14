# Paper Recommendation

This document keeps four questions separate: mathematical novelty, empirical value, engineering maturity, and submission readiness. No acceptance outcome is predicted or implied.

## 1. Recommendation in one line
**No main-track paper is ready.** The only direction worth continuing is MABO, as a theory paper. It is at least one theorem away from submission. JARBO and FRG-BO should be closed. Their negative results could become a short workshop or negative-results note.

## 2. Candidate A: MABO — "Adaptive corruption and adaptive policies: information loss in robust BO" (CONTINUE)

**Actual contribution so far (empirical and diagnostic).**
1. A validated lower-bound harness: a C^∞ bump packing with verified constants, the chain-rule adaptive KL checked against the LLR, and Fano consistency (M1).
2. An empirical finding. Under replacement corruption, an adaptive policy (GP-UCB) loses about 3.3 informative observations per corruption, versus exactly 1 for a non-adaptive policy (M2, d=2). A value-aware adversary achieves the same suppression with fewer than half the corruptions.
3. Expert aggregation over (smoothness, budget) identifies the corruption budget from clipped predictive log-scores, but not smoothness (M3; M3C: with 30 fresh seeds and a value-adaptive adversary, median G = 1.03, a hindsight gap ≤ 13 %, and an ignore-corruption cost of 1.5–3.2×).

**Closest prior work.**
- Locatelli & Carpentier (COLT 2018) and Hadiji (NeurIPS 2019): the cost of adapting to smoothness.
- Cai & Scarlett: lower bounds for standard and robust GP bandits.
- Bogunovic, Krause, Scarlett (AISTATS 2020) and Bogunovic et al. (2022): corruption-tolerant GP bandits.
- Ezzerg, Bogunovic, Knoblauch (ICML 2026): RCGP-UCB with unbounded corruptions.

**Central theorem needed (not proved).** One of:
- (a) A minimax lower bound for simple or cumulative regret over (β, C) unknown jointly, under a query- or value-adaptive adversary. It must show a term that is not the sum of the smoothness-adaptation cost and the known-β corruption cost.
- (b) A policy-dependent amplification bound: KL loss ≤ κ(π)·C, with κ characterised for UCB-type policies. M2 measured κ ≈ 3.3, but a minimax bound must cover all policies.
- (c) An upper bound for budget-adaptive aggregation that matches the known-C rate up to log factors.

**Experimental evidence available:** M1, M2, M3, M3C and M4 (`reports/EXPERIMENTAL_SUMMARY.md`).

**Limitations.**
- d ≤ 2 only.
- Matérn ν is used as a proxy for β.
- Only two policies were studied for amplification.
- The M4 slopes partly restate the construction.
- The literature check for 2025–2026 robust GP-bandit lower bounds is incomplete (several items are leads only).

**Readiness.**
- Mathematical novelty: *unproven* (no theorem).
- Empirical value: *moderate, as supporting evidence*.
- Engineering maturity: *research code, reproducible*.
- Submission readiness: **not ready**. Next step: prove (a) or (b) in the d=1 bump model, then re-run M2/M4 as illustrations.

## 3. Candidate B: negative-results note — "Influence geometry and Fisher trust regions do not buy robustness in BO" (OPTIONAL, workshop)

**Content.**
- The scalar influence 𝓘 is anti-correlated with posterior damage; the leverage bound uᵀS⁻¹u ≤ σ_U² explains why (J2/J2R).
- Observable proxies work for *diagnosis* (J3) but not for *certificates*: 27× wider than trimming (J4-R).
- Influence-weighted acquisitions lose to RCGP/A2RCGP and degrade clean regret 2.5–11× (J5).
- The Fisher pullback metric has rank ≤ 2. A FITR re-implementation ≈ TuRBO. The metric collapses under corruption even with robust posteriors (F1–F3-R).
- Upstream RCGP's default configuration flags 46 % of clean points (J3). This deserves a note to the RCGP authors before any public statement.

**Closest prior work.** RCGP / RCGP-UCB; posterior influence functions (Altamirano et al.; Duran-Martin et al.); FITR (arXiv:2609.31107).

**Readiness.**
- Mathematical novelty: *low* (elementary facts).
- Empirical value: *moderate* (careful paired negative results).
- Engineering maturity: *reproducible*.
- Submission readiness: a 4-page workshop note is feasible after adding figures for J2/J5/F3. Not a main-track paper.

## 4. Not recommended
- **A JARBO method paper.** It fails the pre-registered performance rule (J5) and has no certificate advantage (J4-R).
- **An FRG-BO method paper.** The metric is already published (FITR), there is no empirical gain (F2), and the robustness angle was refuted (F3/F3-R).
- Any claim that a proposed method is guaranteed to outperform existing BO algorithms.
