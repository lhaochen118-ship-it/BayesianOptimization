# A — Wave 0: prior art, exact constants, proof feasibility, counterexample search

**Verdict: INCONCLUSIVE.** The proof route closes only with a polynomial clean-regime penalty of order Θ̃(T^{3/4}) and an extra √T_c factor (§6). It does not give a polylogarithmic transfer.

At the horizons tested (T ≤ 512), the exact-constant configuration has confidence widths 10²–10⁴ × σ^R (§3), so MS-FRCGP cannot eliminate any arm. Its regret is then effectively linear (§7).

Independent review: none. Only a self-audit was done, because no independent reviewer was available in this session.

Gate decision: Wave 0 did not PASS. Every Wave 1–3 run on branch A was made because the owner explicitly asked to "run all test cases". Each is labelled **EXPLORATORY (gate not passed; run at owner's request)**.

Papers read in full (local copies, text extracted):
- Fast-Slow GP-UCB (PMLR v108).
- RCGP-UCB (arXiv 2511.15315, including App. D–I).
- RGP-PE (arXiv 2202.01850).
- PE/HP-GP-TS (arXiv 2502.01226).

Pinned upstream code: EZZERG/RCGP@68bd978. We read `rcgp/models/{robust_gp,a2rcgp}.py`, `rcgp/weighting/plateau_imq.py`, `rcgp/algorithms/rgp_pe.py`, `bo_framework/base/schedulers.py` and `experiments/synthetic/forrester_adversarial.py`.

A web search on 14 Dec 2026 found no paper on unknown frequency-constrained corruption counts for GP bandits beyond those listed below. The citation search was **not exhaustive** (no citation index was available), so no "first" claim is made.

## 1. Prior-art table

| paper | assumption | adversary | known / unknown | algorithm | theorem | not covered | exact difference of this project |
|---|---|---|---|---|---|---|---|
| Fast-Slow GP-UCB (Bogunovic, Krause, Scarlett 2020) | f ∈ H_k, ‖f‖_k ≤ B, \|f\| ≤ B0, \|c_t(x)\| ≤ B0 | knows f, history and π_t; **not** the realised x_t | C = Σ_t max_x\|c_t(x)\| known (Alg. 1, 2) or unknown (Alg. 3) | enlarged-β UCB; Fast/Slow random instances; log₂T layers, nested M^(ℓ) | Thm 9/10: R_T = O((1+C) ln T · ((B + B0 ln(log T/δ) + √(ln(log T/δ)))√(γ_T T) + γ_T√T)) | unbounded magnitudes (B0 enters β); x_t-aware adversaries | frequency count instead of cumulative magnitude; RCGP posterior instead of GP |
| RCGP-UCB (Ezzerg, Bogunovic, Knoblauch 2026) | Case 1: f ~ GP on finite X; Case 3: RKHS; P-IMQ with plateau L | sees x_t (Def. 1), \|c_t\| arbitrary, count T_c | T_c **known** in β_t and Ψ(T_c) | FC-RCGP-UCB, A2-RCGP-UCB | Thm 1: zero cost at T_c = 0. Thm 2: Õ(Ψ(T_c)(1+√T_c)√(β'T(γ+T_c))), sublinear if T_c < T^{1/4}. Thm 3 (A2): T^{1/7} regime | unknown T_c (the experiments use a plateau count, or T_c = 0, with no theorem) | budget-free confidence schedule |
| RGP-PE (Bogunovic, Li, Krause, Scarlett 2022) | RKHS, ADD | sees x_t | C known | phased elimination, rare switching, per-action averaging | R = Õ(√(γT) + C·γ) type; additive C term | unbounded magnitude; unknown C | baseline only |
| Lykouris, Mirrokni, Paes Leme 2018 (finite MAB; cited by FS) | K arms | oblivious to the realisation | unknown C | multi-layer active-arm elimination | O(KC + log) type | GP / correlated rewards | template of FS Alg. 3 |
| PE/HP-GP-TS (Sandberg, Haghir Chehreghani 2026) | clean Gaussian | none | — | — | — | corruption | not related to A |

**Practical prior art that changes the baseline (upstream code):** in `experiments/synthetic/forrester_adversarial.py` the official experiments use `RCGP_SCHEDULER_TYPE = "theory"`. That schedule is β_t = max(1.7·√(2 log(t+1)), 1), used as μ + β_t σ, with **no T_c term**. The code comment reads: "'theory' works better than 'rcgp-theory' the sqrt{t_c} term is too pessimistic".

The reproduced baselines are therefore:
1. the theory configuration (exact constants);
2. the upstream practical schedule, written `{u}` in the result tables.

The natural budget-free competitor is FC-RCGP-UCB with T_c := 0. It needs no budget and is what the authors recommend in practice (App. I).

## 2. Model and information set used for Theorem A1

- FREQ with the primary adversary: c_t may depend on f, the past, x_t and the adversary's own randomness, but **not** on ε_t. The count is |{t : c_t ≠ 0}| ≤ T_c and the magnitude is arbitrary.
- The value-adaptive adversary, which also sees ε_t, is a separate stress test (A6).

## 3. Exact constants (finite domain, Case 1; `budget_free/rcgp_theory_config.py`)

Each of the three events gets confidence δ/3.

| quantity | definition (source) | value for K=64, κ=1, σ=0.25, T=128, δ=0.1 |
|---|---|---|
| N_T(δ/3) | σ√(2 log(3T/δ)) (App. D.2, Case 1) | 1.016 |
| B (E_f) | √(2κ log(3K/δ)), from a union bound with P(\|Z\|>u) ≤ e^{-u²/2} (Assumption 3 left open in the paper) | 3.888 |
| β'_t(δ/3) | 2 log(3K t²π²/(6δ)) (App. D.2) | β'_T = 35.52 |
| L_T | B + N_T (Alg. 1, line 3) | 4.904 |
| centre deviation D | √(κβ'_T) + B (Lemma 1 proof, line 1168) | 9.849 |
| c | argmin of exact C_1 over a log grid (theory leaves c free) | 0.353 |
| C_1 | exact sup of w\|y − m_w − μ_uc\| (App. G definition); Lemma 14 upper bound = 2.634 | 2.611 |
| C_w | √2·C_1/σ² (Lemma 3) | **59.08** |
| √β_T·Ψ(T_c) | (√β'_T + C_w√T_c)·Ψ(T_c), with Ψ(T_c) = √(1 + (T_cκ/σ²)(1 + T_cκ/σ²)) | T_c = 0: **5.96**; 1: **1075**; 2: 2910; 4: 8006 |

For A2 at T_c = 4: L_R = 8007, C_w,R = 3.25·10⁴. For T_c = 0: L_R = 6.98 and C_w,R = 28.0, but C_w,R is multiplied by √T_c = 0 there.

**Verification against the upstream implementation.**
- Our exact RCGP posterior was compared with upstream `RobustConjugateGP._compute_robust_posterior` (fixed hyperparameters, no outcome transform), using `experiments/checks/upstream_rcgp_crosscheck.py`.
- Over 5 seeds with 4–11 points outside the plateau, the maximum |Δmean| was 3.8·10⁻⁹. This comes from the upstream 1e-8 ε in `gradient_log_weight`.
- The maximum |Δvar| was 3·10⁻¹⁴, after removing the upstream 1e-6 jitter.

A note on N_T: we first suspected that σ√(2 log(T/δ')) needed log(2T/δ') for a two-sided union bound. That was wrong. The bound P(|Z| > u) ≤ e^{-u²/2} holds for all u ≥ 0, so the paper's constant is valid. This is recorded so the question is not reopened.

## 4. Proposed theorem (Theorem A1 target) and its status

**Target (spec §A.3).** MS-FRCGP runs without T_c. Its regret should be (i) sublinear wherever known-T_c FC is sublinear, (ii) at most a polylog factor above known-T_c FC, and (iii) close to GP-UCB when T_c = 0.

**What can be proved (statement A1′, proof route of §6):**
- Setting: Case 3, f ∈ H_k with ‖f‖_k ≤ B, Gaussian noise, the primary FREQ adversary, FS Alg. 3 skeleton with `set_update = "intersect"`, layers m_ℓ = 2^ℓ, and δ_ℓ = δ/⌈log₂T⌉.
- With probability at least 1 − 2δ:

  R_T ≤ Õ( W(2T_c)·√(T·T_c·γ_T) ) + Σ_{ℓ=1}^{⌈log₂T⌉} min{ 2B·n_ℓ , c·W(m_ℓ)·√(n_ℓ γ_T) },

  where W(m) = (√β'_T + C_w√m)·Ψ(m) and n_ℓ ≈ T·2^{-ℓ}.
- When T_c = 0 the first term vanishes, but the second does not. Because Ψ(m) ≍ mκ/σ², W(m) ≍ m^{3/2}. Each summand is therefore ≍ min(T 2^{-ℓ}, m^{3/2}·√(T 2^{-ℓ}γ)), and the sum is Θ̃(T^{3/4}).
- **This gives polynomial (T^{3/4}) clean-regime overhead, not polylog.** Condition (ii) also fails, by a factor √T_c relative to known-T_c FC.
- Condition (i) holds: T_c²√(Tγ) + T^{3/4} is sublinear iff T_c < T^{1/4}, which is the same regime as known-T_c FC.
- Without Ψ, i.e. if the bound could be written in terms of σ^R alone, the overhead would be O(C_w√(Tγ)·log T), a polylog factor. **The polynomial penalty comes entirely from the variance-proxy factor Ψ(m_ℓ).**

## 5. Line-by-line mapping: Fast-Slow Algorithm 3 → MS-FRCGP (`budget_free/layered.py`)

| Alg. 3 line | MS-FRCGP / FS code |
|---|---|
| M_1^(ℓ) = D for all ℓ | `self.M = ones((L, K))` |
| sample ℓ w.p. 2^{-ℓ}; remainder to ℓ = 1 | `_sample_layer`: one U(0,1) draw per round from the policy stream; `p[0] += 1 − Σp` |
| if M_t^(ℓ) ≠ ∅: x_t = argmax_{x∈M^(ℓ)} ucb̄^(ℓ)(x; α) | `_choose`, with `ucb_a` = running min of μ + α·w·σ (α = 2) |
| update μ̃^(ℓ), σ^(ℓ) with (x_t, ỹ_t); t_ℓ ← t_ℓ + 1 | `models[l].observe` (FC-RCGP for MS-FRCGP; GP with λ = 1 for FS) |
| M^(ℓ)_{t+1} = {x : ucb̄(x;1) ≥ max_{x'} lcb̄(x';1)} | default `intersect`: M^(ℓ) ∩ {…}; `literal`: {…} over D (ablation) |
| M^(i)_{t+1} = M^(ℓ)_{t+1} ∩ M^(i)_t for i < ℓ | `self.M[:l] &= self.M[l]` |
| M^(i) unchanged for i > ℓ | (no-op) |
| else: ℓ' = min{i > ℓ : M^(i) ≠ ∅}; play argmax_{M^(ℓ')} ucb̄^(ℓ')(·; α); **no** update | `_choose` returns `update = False`; `observe` returns immediately |
| (not in paper) every layer ≥ ℓ empty | logged **policy failure**; plays argmax of the top layer's ucb̄ over D |
| width: FS β^(ℓ)_{t_ℓ} (Thm 10, Eq. 35) | `fast_slow.fs_alg3.width_fn`, with γ from the greedy upper bound |
| width: MS-FRCGP | (√β'_{t_ℓ+1}(δ_ℓ/3) + C_w√m_ℓ)·Ψ(m_ℓ) |

**Ambiguity in Alg. 3 (documented).**
- Read literally, x ranges over all of D in the self-update. That lets a layer's own update undo an elimination it inherited from a higher layer.
- This contradicts the paper's stated invariant: "once a point is eliminated at some layer ℓ, it is also eliminated from all M^(1..ℓ−1) … it remains eliminated for all subsequent time steps".
- We implement the intersected update (default) and keep the literal one as an ablation.

**Lemma N (nesting), proved by induction.** Under `intersect`, M^(1)_t ⊆ M^(2)_t ⊆ … ⊆ M^(L)_t and M^(ℓ)_{t+1} ⊆ M^(ℓ)_t for all t and ℓ.

*Proof.* The claim holds at t = 1. Suppose layer ℓ updates.
- Layer ℓ's new set is M^(ℓ)_new = M^(ℓ) ∩ S ⊆ M^(ℓ) ⊆ M^(j) for j > ℓ.
- For i < ℓ, M^(i)_new = M^(i) ∩ M^(ℓ)_new ⊆ M^(ℓ)_new.
- For i < i' < ℓ, M^(i)_new = M^(i) ∩ M^(ℓ)_new ⊆ M^(i') ∩ M^(ℓ)_new = M^(i')_new.
- Sets never grow. Fallback rounds change nothing. ∎

The unit test `test_layer_nesting_and_monotonicity` checks this at every round. A4 checks it in every run.

## 6. Lemmas A1-L1 … L7: status

- **A1-L1 (robust-layer confidence on an adaptive subsequence).**
  - *Case 3 (RKHS, frequentist).* Layer ℓ sees round t iff the policy-stream draw selects ℓ, which is independent of everything else. Whether round t is corrupted is decided before ε_t is drawn. So the indicator 1{t ∈ uncorrupted ∩ layer ℓ} is F_{t−1} ∨ σ(x_t, adversary coin)-measurable, and ε_t is conditionally N(0, σ²) given it.
  - The self-normalised bound (Abbasi-Yadkori 2013; Chowdhury & Gopalan 2017) applies to a GP posterior built from any predictable subsequence. Hence E_conf holds for μ_uc^(ℓ) with the Case-3 β'. The RCGP Lemma 3 deviation |μ^R − μ_uc| ≤ C_w√(#corrupted in ℓ)·σ_uc holds deterministically on the plateau event, and #corrupted in ℓ ≤ T_c ≤ m_ℓ. **L1 holds (Case 3, primary adversary).**
  - *Case 1 (Bayesian, f ~ GP), as used in the finite-domain RCGP theorem.* Srinivas's Case-1 lemma conditions on all observations. Here the adversary chooses which observations are uncorrupted, using f. The GP posterior given the selected subset is then not the conditional law of f, so the Case-1 β' is **not justified by the cited argument**.
  - This gap is already present in RCGP-UCB's own finite-domain FC theorem. It is not specific to MS-FRCGP.
  - We do not claim it causes failure. A6 measures the empirical coverage of the uncorrupted-posterior band |f − μ_uc| ≤ √β'·σ_uc for each adversary.
  - **Value-adaptive adversary (sees ε_t): L1 fails.** That adversary can selectively leave uncorrupted only the observations with negative noise, so the uncorrupted noise is no longer zero-mean. This invalidates both FC-RCGP-UCB and MS-FRCGP; it is the stronger stress test.
- **A1-L2 (the robust layer keeps x\*).** On E_ℓ we have lcb̄ ≤ f ≤ ucb̄, so ucb̄(x\*) ≥ f(x\*) ≥ f(x') ≥ lcb̄(x') for all x', and x\* passes the layer's own test. Intersections only come from layers ℓ' > ℓ, which have m_ℓ' > m_ℓ ≥ T_c and are therefore also robust. On ∩_{ℓ' ≥ ℓ} E_ℓ', x\* is never removed. **Holds.**
- **A1-L3 (lower layers stay within the robust candidate set).** This follows directly from Lemma N: M^(i) ⊆ M^(ℓ\*) for i < ℓ\*. Fallback plays from a higher non-empty layer, which is a superset; its regret is charged in L5. **Holds**, and is stronger than FS's own argument.
- **A1-L4 (enough pulls for the first robust layer).** The layer indicators are i.i.d. Bernoulli(p_ℓ) with p_ℓ ≥ 2^{-ℓ}. By Chernoff, n_ℓ(t) ≥ p_ℓ t/2 for all t ≥ t₀ = 8 log(T/δ)/p_ℓ, with probability ≥ 1 − δ. For ℓ\* = ⌈log₂T_c⌉, p_ℓ\* ≥ 1/(2T_c). **Holds.**
- **A1-L5 (total regret).**
  - Robust-layer and lower-layer rounds: FS Lemma 8 gives that a Δ-suboptimal point leaves M^(ℓ\*) after ~W(m_ℓ\*)²γ/Δ² robust-layer pulls. This needs α > 1 in the acquisition and α = 1 in the sets, exactly as implemented. Combined with L4, this gives Õ(W(2T_c)√(T·2^{ℓ\*}·γ)).
  - Higher layers ℓ > ℓ\*: each is a robust elimination instance with width W(m_ℓ) on n_ℓ pulls, giving min(2B n_ℓ, c·W(m_ℓ)√(n_ℓγ)).
  - **Closes, with the polynomial term described in §4.**
- **A1-L6 (clean regime).** With T_c = 0, every layer is "robust", but every layer ℓ still pays its own width W(m_ℓ). The bound is Θ̃(T^{3/4}), not √T. **Holds as a bound, but it does not reach the target rate.**
  - Lower-bound evidence that this is not just a weak proof: at practical horizons the per-arm sample count needed before any elimination exceeds the horizon. Layer 1 has width ≈ 2.9·10³ at m = 2, so eliminating a gap-1 arm needs σ_post < 1/(2W), i.e. ≳ (2W)²σ² ≈ 2·10⁶ pulls of one arm.
- **A1-L7 (fixed vs anchor-adaptive centre).** The proof uses FC layers only. A2 layers would each need their own anchor validity and an adaptive-width argument (Lemmas 10–13 of the paper). This is not done. **Claimed for FC only.**

**Plateau-count heuristic (§A.4).**
- An undetected in-plateau corruption still counts in Lemma 3's bound, because C_1 is a supremum over all y, inside the plateau included.
- An adversary who keeps every corrupted value inside the plateau makes T̂_c = 0 while T_c > 0.
- No data-only upper confidence bound on T_c exists without restricting the adversary. A3 quantifies how often this happens.

## 7. Counterexample search

1. **Clean-regime counterexample to "near-clean rate" at practical T (numerical).** This is computed from the constants above, without any experiment. All layers have W ≥ 1.07·10³ ≫ the range of f (≈ 8). No elimination can happen for T ≤ 10⁶, so MS-FRCGP is uncertainty sampling inside D. Its regret is then T × (average gap) — linear at practical horizons.
2. **D2 (Fast-Slow dilution, constant per-layer budget) is not robust to the primary FREQ adversary.**
   - The adversary sees x_t. Whenever the layers' argmaxes differ, x_t reveals which layer was sampled.
   - The adversary can spend all T_c corruptions on the lowest layer, pushing its UCB at x\* below another arm's LCB.
   - Through nesting, x\* is then removed from that layer. If the attacked layer is ℓ = 1, the removal does not propagate upward, but layer 1 receives half of all rounds and is now confined to suboptimal arms. This gives linear regret on half the rounds until its set empties and it falls back.
   - Hence the spec's D1 design (m_ℓ inside each layer's β) is necessary under FREQ. D2 is valid only for the FS information set (x_t not observed).
3. **The literal Alg. 3 update** can resurrect points that a higher layer eliminated, breaking Lemma N. This is shown numerically in A4 (literal-sets ablation).

## 8. Is the theorem stronger than a direct corollary of existing work?

- A1′ is a transfer of FS Theorem 10's skeleton with RCGP layers. It is new only in combining the frequency count, unbounded magnitude and an unknown count.
- Its rate is weaker than the target. An obvious competitor, FC-RCGP-UCB with T_c := 0, needs no budget and has the zero-cost clean rate. It has **no** corrupted-case guarantee, but in the upstream experiments it performs as well as the T_c-aware version.
- A more useful theorem would explain why the RCGP posterior alone (T_c := 0) is robust. It would need to bound the extra regret through the posterior's own cautiousness rather than through inflated β. This is suggested as the next research step and is **not** attempted here.

## 9. Decision

- Wave 0: **INCONCLUSIVE**. The proof route exists, but its penalty is polynomial (T^{3/4}, caused by Ψ). The Case-1 E_conf subtlety is unresolved, and there is no independent proof audit.
- Next jobs allowed under the protocol: none at confirmation scale. Waves 1–2 are run as EXPLORATORY at the owner's explicit request, to measure:
  - (a) the vacuity of the exact constants;
  - (b) the practical behaviour of the layered mechanism under the upstream schedule;
  - (c) coverage and nesting invariants;
  - (d) how FC-RCGP-UCB with T_c := 0 compares.
