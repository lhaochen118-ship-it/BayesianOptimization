# FRPE-RCGP — theory (spec `handoff_v3/`, gates G2–G4, G8, G9)

Status: **SELF_AUDITED_ONLY**. There was no independent reviewer (spec 04, "Independent proof audit"). Every
numeric constant is reproduced by the code cited next to it.

Scope:
- finite domain 𝒳, |𝒳| = K;
- kernel k with κ = max k(x,x) and feature map φ;
- f ∈ ℋ_k with ‖f‖_k ≤ B_k known (frequentist RKHS; no GP-prior assumption is mixed in), hence |f| ≤ B := B_k√κ;
- fixed centre g ≡ 0;
- σ-sub-Gaussian noise;
- a **non-anticipating FREQ adversary**: at round t it knows f, the history, x_t and its own randomness, but not ε_t;
  at most C rounds have c_t ≠ 0; the magnitude is arbitrary;
- the value-adaptive adversary (sees ε_t) is **not** covered.

Notation:
- N = σ√(2 log(4T/δ)) and L = B + N;
- E_N = {max_t |ε_t| ≤ N}, with P(E_N) ≥ 1 − δ/2 (two-sided sub-Gaussian tail, union over T rounds);
- P-IMQ as in `pimq_terms` (verified against pinned upstream to 3.4e-13, test S0):
  - e = (|y| − L)_+
  - v = σ²(1 + e²/c²)
  - ỹ = y + 2σ² sign(y) e/(c² + e²)
- c is chosen to minimise Z_rep from public constants only (`p_imq_constants.best_shape`).

## Summary of gates

| Item | Claim | Verdict | Evidence |
|---|---|---|---|
| P0 | A1 = √(a²+c²)/σ, A2 = (a+√(a²+c²))/(2σ²), a = L+B+σ²/c; σA2 ≤ A1, so Z_rep = √2·A1 | **PASS** (closed form) | S1: grid certificate on [1e-12c, 1e12c] |
| P1 | Replication-Dilution: \|c̄_x\|/√v̄_x ≤ Z_rep C_x/√n_x on E_N | **PASS** (proof) | S2: 49,770 cases, 0 violations, 6,400 all-corrupted; max ratio 0.70 |
| P2 | Clean-noise self-normalised bound with response-dependent corrupted variances | **PASS** (proof) | S4: 0 / 60 runs uncovered |
| P3 | Epoch-wise confidence \|μ_h − f\| ≤ (β_h + Z_rep √(Σ_a C²_{h,a}/n_{h,a})) σ_h^R, uniform over h, x | **PASS** (proof) | S4; F-tests coverage column |
| P4 | Rare switching: \|S_h\| ≤ 2γ/ln η + 1, n_min ≥ ⌈lψ⌉, N_h ≤ (3+ψ) l_h, max design sd² ≤ ηC₁γ/l | **PASS** (proof) | S7 invariants |
| T1a | R_T = Õ(β_T√(γ_T T) + Z_rep C_cap γ_T) — **primary target, with one log T (= H) factor** | **PASS (self-audited)** | explicit constants below |
| T1b | fallback Cγ^{3/2} | implied by T1a | — |
| T2 | Budget-free cap C_cap(T) from public constants | **PASS as a statement; vacuous in practice** | C_cap = 0 for T ≤ 10⁴ (`budget_cap.py`) |
| T3 | FREQ lower bound Ω(C·B) for in-plateau count corruption | **PASS (two-point)**; the γ-dependence is open | F8 |
| T4 | Multi-cap adaptation | not attempted (gate: T1 and the finite screen; see the handoff) | — |

## P0 — influence envelopes

For a corrupted pseudo-observation, ξ = ỹ − f(x):
- If e = 0: ỹ = y and |y| ≤ L, so |ξ| ≤ L + B.
- If e > 0: |y| = L + e and the correction is 2σ²e/(c² + e²) ≤ σ²/c, so |ξ| ≤ L + B + e + σ²/c.

Hence |ξ| ≤ a + e with a = L + B + σ²/c.

**A1 = sup_e (a+e)/(σ√(1+e²/c²)).**
- d/de log = 1/(a+e) − e/(c²+e²) = 0 gives e* = c²/a. The derivative is positive before e* and negative after.
- Value: (a + c²/a)/√(1 + c²/a²) = √(a²+c²). So **A1 = √(a²+c²)/σ**.

**A2 = sup_e (a+e)/(σ²(1+e²/c²)).**
- d/de log = 1/(a+e) − 2e/(c²+e²) = 0 gives e² + 2ae − c² = 0, so e* = s − a with s = √(a²+c²).
- Then c² + e*² = 2s(s − a).
- Value: c²s/(2s(s − a)) = (s + a)/2. So **A2 = (a+s)/(2σ²)**.

Since a ≤ s, σA2 = (a+s)/(2σ) ≤ s/σ = A1, so **Z_rep = √2·max(A1, σA2) = √2·√(a²+c²)/σ**.
- At e = 0 and e → ∞ both ratios tend to finite limits (a/σ and 0 for A1; a/σ² and 0 for A2).
- No P-IMQ term is omitted: S1 also checks the exact correction 2σ²e/(c²+e²).
- **Comparison with the repo's earlier Z** (`RCGP_TC0_ROBUSTNESS_THEORY.md`): Z_old = (a + c)/σ ≥ A1. The new
  envelope is tighter.
- Numbers (σ = 0.25, B = 1.5, δ = 0.1, T = 512): L = 2.61, c = 0.64, Z_rep = 24.1. Z_rep grows only like √log T
  (26.1 at T = 10⁶).

## P1 — Replication-Dilution Lemma

**Statement.**
- Setting: one action x with n = n_x pseudo-observations, C = C_x of them corrupted (any values, chosen by a
  non-anticipating adversary), on E_N.
- Definitions: S = Σ_i 1/v_i, v̄ = 1/S, c̄ = v̄ Σ_{i∈𝒞} ξ_i/v_i. Then ȳ − f(x) = v̄ Σ_{clean} ε_i/σ² + c̄ exactly, by
  precision aggregation.
- Claim: |c̄|/√v̄ = |Σ_{i∈𝒞} ξ_i/v_i| / √S ≤ min( A1√C , σA2·C/√(n−C) ) ≤ Z_rep·C/√n.

**Proof.**
1. On E_N every clean observation is in the plateau, so v_i = σ². Hence S ≥ (n − C)/σ².
2. *Bound (a).* |ξ_i|/v_i ≤ A2, so |Σ ξ_i/v_i| ≤ C·A2, and dividing by √S ≥ √(n − C)/σ gives σA2·C/√(n − C).
   - If C ≤ n/2 this is ≤ √2σA2·C/√n.
3. *Bound (b).* |ξ_i|/v_i ≤ A1/√v_i. By Cauchy–Schwarz, Σ_{𝒞} 1/√v_i ≤ √C·√(Σ_{𝒞} 1/v_i) ≤ √(C·S). Hence the ratio
   is ≤ A1√C.
   - If C > n/2 then √C < √2·C/√n, so the ratio is ≤ √2·A1·C/√n.
4. Both cases are covered.
5. *Boundary cases.*
   - C = 0: the ratio is 0.
   - C = n: bound (b) applies, and so does Cauchy–Schwarz over all n.
   - n = 1: C ∈ {0, 1}; bound (b) gives A1 ≤ √2·A1. ∎

Required checks (spec 02 §6):
1. Clean ⇒ v = σ² holds on E_N.
2. The adversary does not see ε_t (primary model).
3. The boundary cases are proved above and tested in S2.
4. c̄ matches the implementation's a_x, b_x statistics (S3: identity to 1e-12).
5. Masks are used only in the proof and the logger.

## P2 — clean-noise concentration with response-dependent corrupted variances

**Setup.**
- Fix epoch h and let F_h⁰ be the σ-field at its start.
- The design (S_h, n_h) and the query order are F_h⁰-measurable: they are computed before the epoch's first query
  from inputs and the active set only. This is enforced in code; S7 checks it.
- Let κ_t = 1{c_t = 0}. It is decided before ε_t, so it is predictable w.r.t. 𝒢_{t−1} = σ(F_h⁰, ε_s (s < t),
  adversary randomness up to t).
- Define X_t = φ(x_t)/σ, η_t = ε_t/σ (conditionally 1-sub-Gaussian given 𝒢_{t−1}), M = Σ_t κ_t X_t η_t and
  V = I + Σ_t κ_t X_t X_tᵀ.

**Bound.** Abbasi-Yadkori et al. (2011, Thm 1), applied to the predictable sequence κ_t X_t, gives with probability
≥ 1 − δ_h, at the epoch end:

  ‖M‖²_{V⁻¹} ≤ log det V + 2 log(1/δ_h).

**Comparison with the robust posterior.** The robust posterior precision is A_h = I + Σ_t φ_tφ_tᵀ/v_t. On E_N,
clean rounds have v_t = σ², and corrupted rounds add PSD terms (v_t > 0, response-dependent). Hence **A_h ⪰ V**
and A_h⁻¹ ⪯ V⁻¹. Corrupted v_t never enter the martingale, so no predictability is assumed for them.

**Log det.** log det V ≤ log det(I + σ⁻² Σ_{all t} φ_tφ_tᵀ) = `epoch_logdet` (computable from the design)
≤ 2γ_{N_h} ≤ 2γ_T.

**Union.** Take δ_h = δ/(2H) over the H ≤ ⌈log₂ T⌉ complete epochs (Σ_{h<H} l_h ≤ T), plus E_N at δ/2. The total
failure probability is ≤ δ.

## P3 — epoch-wise robust confidence

Write ỹ_t = f(x_t) + ξ_t with ξ_t = ε_t on clean rounds (on E_N). Exactly, with θ the RKHS coefficient (‖θ‖ ≤ B_k):

  μ_h(x) − f(x) = −φᵀA⁻¹θ + φᵀA⁻¹M + φᵀA⁻¹ Σ_a φ_a D_a,   D_a = Σ_{t∈𝒞, x_t=a} ξ_t/v_t.

The three terms are bounded as follows.

1. **Bias.** |φᵀA⁻¹θ| ≤ ‖φ‖_{A⁻¹}‖θ‖ ≤ σ_h(x)·B_k.
2. **Noise.** |φᵀA⁻¹M| ≤ ‖φ‖_{A⁻¹}‖M‖_{A⁻¹} ≤ σ_h(x)·‖M‖_{V⁻¹} ≤ σ_h(x)·√(ld_h + 2 log(2H/δ)), by P2.
3. **Corruption.** With S_a = Σ_{x_t=a} 1/v_t, let Φ̃ have columns √S_a φ_a, so A = I + Φ̃Φ̃ᵀ. Let d_a = D_a/√S_a
   = c̄_a/√v̄_a. Then:
   - Σ_a φ_a D_a = Φ̃d, so |φᵀA⁻¹Φ̃d| ≤ ‖φ‖_{A⁻¹}·‖A^{-1/2}Φ̃‖_op·‖d‖₂.
   - Φ̃ᵀ(I + Φ̃Φ̃ᵀ)⁻¹Φ̃ ⪯ I, so the operator norm is ≤ 1.
   - By P1, ‖d‖₂ ≤ Z_rep √(Σ_a C_{h,a}²/n_{h,a}) ≤ Z_rep C_h/√n_min,h.

**Theorem P3.** With probability ≥ 1 − δ, for all epochs h and all x ∈ 𝒳:

  |μ_h(x) − f(x)| ≤ ( β_h + Z_rep √(Σ_a C_{h,a}²/n_{h,a}) ) σ_h(x),   β_h = B_k + √(ld_h + 2 log(2H/δ)),

and so ≤ (β_h + Δ_h)σ_h(x), with Δ_h = Z_rep C_cap/√n_min,h, whenever C ≤ C_cap. Hidden labels are used only in
the proof.

**The key difference from RGP-PE (Bogunovic, Li, Krause & Scarlett 2022, Lemma 2).**
- Their corruption enlargement is C√u_h/(λ u_min). It comes from bounding each of the u_h per-point averages by
  C/u_min and then applying Cauchy–Schwarz over the u_h points.
- Grouping by distinct action and using the operator-norm bound gives C_h/√u_min instead, which is smaller by a
  factor √(u_h/u_min) ≈ √(1/ψ) ≈ √(2γ_T/ln η).
- **The same argument applies to RGP-PE's own ADD setting**: d_a = √n_a·c̄_a/σ and ‖d‖₂ ≤ Σ_a C_a/(σ√n_a). If it
  survives audit, it tightens RGP-PE's Cγ^{3/2} to Cγ log T as well (Remark R1). This is self-audited only, and
  novelty against post-2022 work is not verified.

## P4 — rare switching and information gain

Let l = l_h = 2^{h+1}, ψ = ln η/(2γ_T) and C₁ = 2κ/log(1 + κ/σ²).

- **(a) Distinct actions.** Every switch multiplies det(I + σ⁻²K_design) by more than η, and the final log det is
  ≤ 2γ_l. So switches ≤ 2γ_l/ln η. The frozen-sd argmax is constant between switches, so |S_h| ≤ switches + 1.
- **(b) Repeats.** n_h(x) = max(count(x), ⌈lψ⌉), so n_min ≥ max(1, lψ).
- **(c) Epoch length.**
  - N_h = Σ n_h(x) ≤ l + |S_h|·⌈lψ⌉ ≤ l + |S_h|lψ + |S_h|;
  - |S_h|lψ ≤ l(1 + ψ) and |S_h| ≤ l;
  - hence **N_h ≤ (3 + ψ)l**.
- **(d) Design variance.**
  - Determinant–eigenvalue lemma: if det V_{j−1}/det V_r ≤ η then ‖φ‖²_{V_r⁻¹} ≤ η‖φ‖²_{V_{j−1}⁻¹}, because all
    eigenvalues of V_r^{-1/2}V_{j−1}V_r^{-1/2} are ≥ 1 and their product is ≤ η.
  - For z ∈ A_h: σ_l(z) ≤ σ_{j−1}(z) ≤ σ_r(z) ≤ σ_r(x_j) ≤ √η·σ_{j−1}(x_j).
  - Averaging over j and using Σ_j σ²_{j−1}(x_j) ≤ C₁γ_l gives **max_{z∈A_h} σ^des_l(z)² ≤ ηC₁γ_l/l**.
- **(e) Robust vs design variance.** Call an epoch *undamaged* if C_{h,a} ≤ n_{h,a}/2 for every a ∈ S_h.
  - On E_N: A^R ⪰ I + ½Σ_a n_a φ_aφ_aᵀ/σ² ⪰ ½(I + Σ_{design} φφᵀ/σ²), since n_a ≥ design count.
  - Hence **σ^R_h(z)² ≤ 2σ^des_h(z)²**.
  - A *damaged* epoch needs C_h > n_min,h/2 ≥ max(1, l_hψ)/2, which forces l_h < 2C/ψ = 4Cγ_T/ln η.

## T1 — known-cap regret

**Theorem T1.** Assume C ≤ C_cap, ψ = ln η/(2γ_T), η > 1 and H = ⌈log₂ T⌉. With probability ≥ 1 − δ:

  R_T ≤ 4(3+ψ)B
      + 8√2(2+√2)(3+ψ) β_H √(ηC₁γ_T T)
      + 8√2(3+ψ) √(2ηC₁/ln η) · H · Z_rep · C_cap · γ_T
      + 32(3+ψ) B C γ_T / ln η.                                                        (T1)

**So R_T = Õ(β_T√(γ_T T) + Z_rep C_cap γ_T).** This is the spec's *primary* target, with G(γ) = γ, up to the
H = ⌈log₂ T⌉ factor that comes from using the public cap in every epoch.

**Proof.**
1. On the event of P3, induction over epochs shows that x* is never eliminated: UCB_h(x*) ≥ f(x*) ≥ f(z) ≥ LCB_h(z)
   for all z.
2. *Per-query regret.* Every query of epoch h+1 (or of the final segment after the last complete epoch) is in
   A_{h+1} ⊆ A_h.
   - If epoch h is undamaged: f(x*) − f(x) ≤ 2(β_h + Δ_h)(σ^R_h(x*) + σ^R_h(x)) ≤ 4√2(β_h + Δ_h)√(ηC₁γ_T/l_h), by
     P4(d) and (e).
   - If epoch h is damaged: f(x*) − f(x) ≤ 2B.
3. *Lengths.* Epoch h+1 has length ≤ (3+ψ)l_{h+1} = 2(3+ψ)l_h. The final segment is shorter than the epoch that did
   not fit. Epoch 0 costs ≤ 2B·2(3+ψ).
4. *Clean part.* Σ_h 2(3+ψ)l_h·4√2β_h√(ηC₁γ_T/l_h) ≤ 8√2(3+ψ)β_H√(ηC₁γ_T)·Σ_{h<H}√l_h, and
   Σ_h √l_h ≤ (2+√2)√T.
5. *Corruption part* (undamaged epochs). Since Δ_h ≤ Z_rep C_cap/√max(1, l_hψ):
   - 2(3+ψ)l_h·4√2·Z_rep C_cap/√(l_hψ)·√(ηC₁γ_T/l_h) = 8√2(3+ψ)Z_rep C_cap√(ηC₁γ_T/ψ), which is **constant in h**.
   - √(γ_T/ψ) = γ_T√(2/ln η).
   - When l_hψ < 1 the term is smaller, since √(γ_T l_h) < √(γ_T/ψ).
   - Summing over ≤ H epochs gives the third term of (T1).
6. *Damaged part.* Damaged epochs have l_h < 4Cγ_T/ln η, so Σ 2(3+ψ)l_h·2B ≤ 32(3+ψ)BCγ_T/ln η. ∎

**Why this beats RGP-PE's γ^{3/2}.** The γ count in the corruption term is:
- one √γ from max σ ≈ √(γ/l);
- one √γ from 1/√n_min ≈ √(γ/l);
- and nothing else, because P3 charges C_h/√n_min rather than C√u_h/u_min (see P3).

**Practical caveat (a negative result).** The explicit constants in (T1) make the bound vacuous (R_T/T > 2B) for
every T ≲ 10⁸ at σ = 0.25, B_k = 1.5 (`budget_cap.t1_terms`). In the algorithm itself:
- at T ≤ 512 the last-epoch n_min has median 1 and 90th percentile 2 (max 63, in clean T = 512 runs only);
- the theory width (β_h + Δ_h) is 6.8–10.4 in clean cells and 21–202 for C = 1–8, so few arms are eliminated
  (final active 51 of 64 at T = 512 and 36 at T = 2048 in F7; 62 of 64 in F1 at K = 64).
- These two lines were re-measured from F1 on 2026-12-16. An earlier version said "n_min ≤ 3" and "width
  ≈ 25–30 eliminates nothing".

So FRPE with theory constants degenerates to near-uniform exploration at the horizons in the spec grid. The
empirical tests (F-series) quantify this.

## T2 — budget-free cap

C_cap(T) = ⌊R_clean/(R_corr per unit + R_dam per unit)⌋ from (T1). It uses public constants only, so it is uniform
for every C ≤ C_cap.

Values for σ = 0.25, B_k = 1.5, γ_T from the greedy bound:

| T | C_cap(T) |
|---|---|
| 512 | 0 |
| 2048 | 0 |
| 10⁴ | 0 |
| 10⁵ | 2 |
| 10⁶ | 6 |
| 10⁷ | 15 |
| 10⁸ | 42 |

**Verdict.** PASS as a statement. Practically vacuous: at the spec's horizons the budget-free mode *is* FRPE with
C_cap = 0, which has no corruption allowance. This is a fixed-horizon statement. An unknown horizon needs doubling,
which is not done.

## T3 — FREQ lower bound (two-point)

**Construction.**
- Two arms (any kernel with two orthogonal bumps works; we use k = κI). Instances f₁ = Δe₁ and f₂ = Δe₂, with
  Δ ≤ B.
- Adversary on instance j: while fewer than C rounds have been corrupted, a query of arm j is replaced by pure
  noise, c_t = −f_j(x_t).
- This is non-anticipating, the count is ≤ C, and |y| ≤ Δ + N ≤ L, so the corruption is in-plateau.

**Argument.**
- During the first C rounds, every observation under either instance is pure noise. So the action laws coincide.
- Σ_j regret_j over those rounds equals CΔ.
- Hence **max_j E R_T(f_j) ≥ CΔ/2 = Ω(C·B)** for every algorithm, together with the clean lower bounds
  (Scarlett et al. 2017; Cai & Scarlett 2021).

**Gap to T1.** A factor Z_rep·γ_T·H ≈ (L+B)/σ·γ_T·log T remains.

**Open.** Whether a γ-dependent FREQ lower bound exists. This needs M-instance bump packing with in-plateau count
corruption: the adversary must silence C pulls spread over many bumps.

F8 verifies:
- the realised count is ≤ C;
- the first-C actions are identical across instances;
- max_j regret ≥ CΔ/2 in every cell.

## Remarks and open items

- **R1 (RGP-PE).** The P3 grouping argument appears to tighten RGP-PE's Theorem 3 from Cγ^{3/2} to Cγ·log T under
  ADD. This is a candidate standalone note. It needs independent audit and a literature check (2022–2026 follow-ups,
  e.g. any "Cγ_T" corrupted GP-bandit result).
- **R2.** The log T factor in (T1) comes from charging C_cap in every epoch. If the algorithm could charge only C_h
  it would disappear, but C_h is hidden. Open: an epoch-adaptive cap that removes the H factor.
- **R3.** No A2 / adaptive-centre coverage, no value-adaptive adversary, no continuous domain (that needs a
  covering argument and Lipschitz constants).

## Literature consistency check (done 2026-12-15, after the proofs; sources read by sub-agents, partly via summaries)

**Cai & Scarlett 2021 (ICML; arXiv 2008.08757), Theorem 3.**
- Model: additive, magnitude-bounded c_t : D → [−B0, B0], with budget Σ_t max_x |c_t(x)| ≤ C. The adversary knows
  the player's distribution Φ_t. The setting is noiseless, the algorithms deterministic, and Θ(1) ≤ C ≤ T^{1−Ω(1)}.
- Lower bounds: SE Ω(C (log T)^{d/2}); Matérn-ν Ω(C^{ν/(d+ν)} T^{d/(d+ν)}). Both come on top of the standard lower
  bounds.
- Relation to our model. **CORRECTED 2026-12-16.** The earlier version said "FREQ ⊇ ADD(C·B0), so their bound
  transfers". **That was wrong.** The independent D5 pass (`reports/FRPE_D2_D5_THEORY.md` §D5.0) found that
  neither model contains the other:
  - an ADD adversary may spread small corruptions over many more than C rounds, which count-C FREQ forbids;
  - a FREQ adversary may use unbounded magnitude, which ADD forbids.
  - Their construction ("push all values to zero until the budget is exhausted") corrupts ≈ C·M/ε rounds, so it
    is **not** a count-C adversary.
  - So Cai–Scarlett's Theorem 3 does **not** directly lower-bound our model.
- ADD comparison, which is valid for **R1** (RGP-PE is an ADD algorithm; our own algebra, not their statement).
  Take Matérn with γ_T ≍ T^{g}, g = d/(2ν+d), and ignore logs.
  - C^{ν/(d+ν)} T^{d/(d+ν)} ≤ √(Tγ_T) + Cγ_T holds for every C. Equality (up to constants) holds only at
    C ≍ T^{(1−g)/2}.
  - SE: Cγ_T ≍ C (log T)^{d+1} ≥ C (log T)^{d/2}.
  - Verdict for R1: no contradiction with Cai–Scarlett.
- Count-model replacement for T1 (D5, SELF_AUDITED_ONLY). For any algorithm,
  R_T ≥ (C/8)·sup_ε ε·M(ε) subject to M(ε)(C+1) ≤ 2T. This gives:
  - Ω(K·C·B) = Ω(C·B·γ_T/log T) for K independent arms;
  - Ω(B·C^{ν/d}·T^{1−ν/d}) for Matérn with d > ν.
  - T1's Z·C·γ·H sits above it, so there is no contradiction; the gap is ≈ log² T for independent arms.
- Their Table 1 lists the prior corrupted-sample upper bounds as SE O*(R_std + C√(T (log T)^d)) and Matérn
  O*(R_std + C T^{(ν+d)/(2ν+d)}), i.e. of the form C·R^{(0)}. A Cγ_T rate would improve these substantially.
  That is exactly why T1 / R1 need an **independent audit** before any claim is made. Status stays
  SELF_AUDITED_ONLY.

**Ezzerg, Bogunovic, Knoblauch (arXiv 2511.15315v2), FC-RCGP-UCB and A2-RCGP-UCB.**
- Model: a frequency budget T_c with unbounded magnitude, given as an input. c_t is chosen after seeing x_t.
- Algorithms: plain sequential UCB on the RCGP posterior. **No repeats, no phases, no rare switching, no precision
  aggregation.**
- Rates: FC Õ(Ψ(T_c)(1+√T_c)√(β T(γ+T_c))), with Ψ(x) ≈ x for large x, which tolerates T_c = O(T^α) for α < 1/4.
  A2 tolerates α < 1/7. With T_c = 0 both match GP-UCB.
- In-plateau corruption is not treated explicitly. T_c in the experiments counts out-of-plateau observations.
- FRPE's contribution relative to it: an additive Z·C·γ term, tolerating C up to ≈ √T/γ_T up to logs, versus a
  multiplicative T_c² penalty. In-plateau corruption is handled by repeats. No lower bound is given there.

**Bogunovic, Li, Krause, Scarlett 2022 (RGP-PE).** O*(β√(Tγ) + Cγ^{3/2}) under ADD with known C. The rate is
stated to match Cai–Scarlett for SE up to logs and constants; that holds because γ is polylog there. R1 does not
conflict with it.
