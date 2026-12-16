# R1 audit: can RGP-PE's corruption term C·γ_T^{3/2} be tightened to C·γ_T·log T?

Status: **INDEPENDENT_AUDIT (single agent)**, 2026-12-15. The auditor has no stake in the claim. Nothing outside this
file was modified.

**Verdict: CONFIRMED-WITH-CAVEATS.** The improved confidence lemma is correct for RGP-PE's estimator and λ exactly,
and it holds pathwise for any additive corruption. With it, the corruption part of the regret becomes
O(C·γ_T·log T). RGP-PE's own bound, before the log is hidden in O*, is O(C·γ_T^{3/2}·log T).

There are four caveats, given in §6:
- the elimination width in Line 15 has to be changed;
- the log T factor stays, as it does in the original;
- the "damaged epoch" step is not needed under ADD;
- the argument is elementary. It is new relative to the literature found here, but that search is not exhaustive.

---

## 1. Sources and how they were read

| Source | How it was read |
|---|---|
| Bogunovic, Li, Krause, Scarlett, arXiv 2202.01850 (the arXiv PDF, converted with `pdftotext -layout`) | **Verbatim**: §2–3.2 (model, Eq. (7) estimator, Algorithm 1, Lemma 2, Theorem 3, Corollaries 5 and 7), App. B (proof of Lemma 2, Eqs. (24)–(52)), App. C (Lemmas 10–14), App. D (Lemma 15, proof of Thm 3, Eqs. (86)–(104)). App. E (linear reduction) was not read. |
| `reports/FRPE_THEORY.md` (P3, P4, T1, R1, literature check) | Verbatim, read critically. |
| Semantic Scholar "citations" API for arXiv:2202.01850 (14 citing papers listed) | Titles verbatim. Abstracts of 2605.10299, 2410.07533, 2506.01625 and 2301.12061 were read verbatim from the arXiv API. |
| Ye, Xiong, Gu, Zhang (ICML 2023, arXiv 2212.05949); He et al. (NeurIPS 2022, arXiv 2205.06811) | **Search-engine summary only**; the papers were not opened. |
| Numerical check (script now in the repo: `experiments/frpe_aux/r1_estimator_check.py`; re-run in audit round 5 reproduces 0 violations, max 0.9996 grouped, 1.45 printed) | 3000 random instances (random kernels, λ ∈ [0.01, 10], repeats, corruptions). |

## 2. RGP-PE's original derivation (verbatim equation numbers)

**Estimator, Eq. (7).** μ̃_t(x) = k_t(x)ᵀ(K_t + λI_t)⁻¹Ỹ_t, where Ỹ_t[i] is the average of all ỹ_j with x_j = x_i.

**Lemma 2, Eq. (10).** |μ̃^{(h)}(x) − f(x)| ≤ (β_h + C√u_h/(λ u_min)) σ^{(h)}(x).

**Proof of Lemma 2 (App. B).**
- Eqs. (26)–(40) show that the averaged-noise term equals the ordinary noise term, so μ̃ = μ + corruption term (32).
- Corruption term: (42)–(44) give Σ_{x'} (C_t(x')/u_t(x')) u_t(x') φ(x)ᵀΓ_t⁻¹φ(x'), with Γ_t = Φ_tᵀΦ_t + λI.
- **(45)** bounds |C_t(x')| ≤ C **per distinct point**.
- **(46)** bounds 1/u_t(x') ≤ 1/u_min.
- **(47)** applies weighted Cauchy–Schwarz with weights u_t(x'), which gives the factor √(Σ u_t(x')) = √t.
- (48)–(50) give (C√t/u_min)·‖φ(x)‖_{Γ⁻¹}.

**Where γ^{3/2} comes from (App. D).**
- Lemma 15, Eq. (86), with u_min = l_{h−1}ψ (Eq. (87)), gives the per-round gap
  4(β + C√u_{h−1}/(l_{h−1}ψλ))·√(η(2λ+1)γ/l_{h−1}).
  The σ bound is Lemma 13, Eq. (77).
- Eq. (97) uses u_h ≤ l_h(2 + ψ|S_h|) (Lemma 11, Eq. (56)). Lemma 14, Eq. (80), gives |S_h| ≤ 2γ_T/ln η, so
  ψ|S_h| ≤ 1.
- The corruption contribution per epoch is then
  ≈ 4·l_h·3 · C√(3l_{h−1})/(l_{h−1}ψλ) · √(η(2λ+1)γ/l_{h−1}) = Θ(C√γ/ψ).
  The powers of l cancel. With ψ = ln η/(2γ_T) this is **Θ(C γ_T^{3/2})**: one √γ from σ_max (Eq. (77)) and
  one γ from 1/ψ.
  - That 1/ψ is really √u/u_min ≈ √(3l)/(lψ) times √l. It comes from (45)–(47): charging C at **every** distinct
    point and then paying √t in Cauchy–Schwarz.
- (99)–(101) sum over at most H̄ = log₂T epochs. Eq. (102) is C√(12η(2λ+1)γ_T³/(λ²(ln η)²)) per H̄.
- Eqs. (103)–(104) hide H̄ in O*. So the paper's explicit bound is **O(H̄·C·γ_T^{3/2})**.

**Side finding A (estimator).** By the same algebra as (33)–(40), Φᵀ applied to any per-point average vector equals Φᵀ
applied to the raw vector. So **μ̃ in Eq. (7) is identical to the ordinary GP/KRR posterior mean on the corrupted
data**; it is not a different estimator. The numerical check agrees to 1e-8 relative accuracy. The robustness comes
entirely from the design (repeats), not from the averaging.

**Side finding B (λ vs √λ in Eq. (10)/(50)).**
- (49)–(50) use ‖φ(x)‖_{Γ⁻¹} = λ^{-1/2}σ_t(x), which is Eq. (51). So the correct factor is C√t/(√λ·u_min), not
  C√t/(λ·u_min).
- As printed, Eq. (10) is false for λ > 1. The numerical check found a violation ratio of up to 1.45 at λ ≈ 10.
- The √λ version had 0 violations.
- This is harmless for the rates, since λ is treated as a constant.

## 3. Re-derivation with the grouped bound (RGP-PE's estimator and λ, exactly)

Fix epoch h. Write t = u_h, and let u_a be the number of plays of distinct action a ∈ S_h.

Per-action corruption sums:
- C(a) = Σ_{j: x_j=a} c_j;
- c̄_a = C(a)/u_a;
- C_h = Σ_{j in epoch} |c_j|.

**Step 1 (identical to (32)/(42)).** μ̃(x) − μ(x) = φ(x)ᵀΓ⁻¹ Σ_i φ(x_i)c̄_{x_i} = φ(x)ᵀΓ⁻¹ Σ_a C(a)φ_a, where
Γ = Σ_a u_a φ_aφ_aᵀ + λI.

**Step 2 (grouping).** Let Φ̃ have columns √u_a φ_a, so Γ = Φ̃Φ̃ᵀ + λI. Let d_a = C(a)/√u_a = √u_a c̄_a. Then
Σ_a C(a)φ_a = Φ̃d.

**Step 3 (operator norm).**
- |φᵀΓ⁻¹Φ̃d| ≤ ‖Γ^{-1/2}φ‖·‖Γ^{-1/2}Φ̃‖_op·‖d‖₂.
- ‖Γ^{-1/2}Φ̃‖²_op = ‖Φ̃ᵀ(Φ̃Φ̃ᵀ + λI)⁻¹Φ̃‖ ≤ 1, because its eigenvalues are s/(s+λ).
- ‖Γ^{-1/2}φ‖ = λ^{-1/2}σ_t(x), by Eq. (51).

The same constant follows from a more elementary route: per action, |φᵀΓ⁻¹φ_a| ≤ ‖φ‖_{Γ⁻¹}‖φ_a‖_{Γ⁻¹}, with
‖φ_a‖²_{Γ⁻¹} ≤ k_aa/(u_a k_aa + λ) ≤ 1/u_a. This gives |Δ| ≤ λ^{-1/2}σ(x)·Σ_a|C(a)|/√u_a.

**Step 4 (corruption vector, ADD magnitude budget).**
- ‖d‖₂² = Σ_a C(a)²/u_a ≤ (Σ_a|C(a)|)²/u_min ≤ C_h²/u_min, where |C(a)| ≤ Σ_{x_j=a}|c_j|.
- The bound is attained when the whole budget sits on the least-played action. So it is tight in the worst case.

**Grouped Lemma 2'.** For all x, h, pathwise in the corruption, on the event of Assumption 1:

  |μ̃^{(h)}(x) − f(x)| ≤ ( β_h + C_h/√(λ u_min) ) σ^{(h)}(x) ≤ ( β_h + C/√(λ u_min) ) σ^{(h)}(x).

Checks against the questions asked:
- **(a) Is the bound valid for their estimator and regularisation exactly?** Yes. It uses the same μ̃, Γ, σ and λ.
  No assumption on the adversary is needed: the bound is deterministic in c.
  - Numerically, |Δ| / (λ^{-1/2}σ‖d‖) had a maximum of 0.9996 over 3000 instances, with 0 violations.
  - The step ‖d‖ ≤ C_h/√u_min had 0 violations.
- **(b) What is the per-epoch charge?** It is C_h/√(λ u_min), with C_h the ℓ1 magnitude mass of the epoch.
  Averaging enters only through d_a = √u_a c̄_a = C(a)/√u_a.
  - Compared with (10), it is smaller by a factor √(u_h/u_min)·√λ-convention. Here u_h/u_min ≤ (2+ψ|S|)/ψ ≈ 6γ_T/ln η.
- **(c)** The epoch sum is worked through in §4.

## 4. Epoch sum (careful)

**Algorithm change.** The algorithm must use the new width in Line 15:
w_h = β_h + C/√(λ l_hψ), where u_min ≥ ⌈l_hψ⌉ ≥ max(1, l_hψ). It must use C, because C_h is unknown.
- Then x* is never eliminated (as in (88)–(89)).
- For x ∈ X_h: f(x*) − f(x) ≤ 4 w_{h−1}·max_{X_{h−1}} σ^{(h−1)}.

**Bounds used.**
- Lemma 13: σ_max,h−1 ≤ √(η(2λ+1)γ_T/l_{h−1}). It applies unchanged, because σ depends only on the design.
- Lemma 11 together with Lemma 14 and ψ = ln η/(2γ_T): u_h ≤ l_h(2 + ψ|S_h|) ≤ 3l_h = 6l_{h−1}.

**Corruption part of epoch h** (case l_{h−1}ψ ≥ 1):

  u_h·4·C/√(λ l_{h−1}ψ)·√(η(2λ+1)γ_T/l_{h−1}) ≤ 24 C √(η(2λ+1)/λ)·√(γ_T/ψ) = 24√2·C·γ_T·√(η(2λ+1)/(λ ln η)).

- This is **independent of h**: the powers of l cancel exactly.
- If l_{h−1}ψ < 1, use u_min ≥ 1. The term is then 24 C√(η(2λ+1)/λ)·√(γ_T l_{h−1}) < the same constant, since
  l_{h−1} < 1/ψ.
- Summing over at most H̄ = log₂T epochs gives **R_corr ≤ 24√2·H̄·C·γ_T·√(η(2λ+1)/(λ ln η)) = O(C γ_T log T)**.
- The clean part is unchanged: O(H̄ β_H̄ √(η(2λ+1)Tγ_T)), as in (102).

**Does a √γ or √|S_h| reappear?** No.
- ‖d‖ has no |S_h| factor (Step 4).
- σ_max contributes exactly one √(γ/l).
- 1/√u_min contributes exactly one √(1/(lψ)) = √(2γ/(l ln η)).
- u_h contributes l, because ψ|S_h| ≤ 1.
- Total: l·√(γ/l)·√(γ/l) = γ.
- The only remaining log factor is H̄, from charging C (not C_h) in every epoch. The original bound has the same
  factor, hidden in O*.

**Damaged epochs.** These are not needed for RGP-PE under ADD. RGP-PE's σ is the design posterior variance, which
does not depend on the observations, so no "σ^R ≤ 2σ^des" step arises. The FRPE-specific damaged-epoch argument
(P4(e), T1 step 6) is harmless here but unnecessary. The claim's phrase "damaged epochs handled separately" does not
apply to RGP-PE.

**Sanity checks.**
- Linear kernel, γ ≍ d log T: the bound gives O(C d log²T). This is consistent with the Ω(dC) lower bound and with
  the Õ(dC) of He et al. 2022. It improves on RGP-PE's d^{3/2}, which the authors themselves flag as a gap (§3.3).
- SE and Matérn: the bound is ≥ Cai–Scarlett's lower bounds. The repo's check in FRPE_THEORY was redone mentally and
  agrees: for Matérn, C^{ν/(d+ν)}T^{d/(d+ν)} ≤ √(Tγ) + Cγ. So there is no contradiction.

## 5. Literature search (2022–2026)

- **Semantic Scholar, citations of 2202.01850** (14 items): 2610.10000, 2605.10299 (adversarial kernelized bandits:
  adversarial reward functions, Õ(√(Tγ_T)), *not* a corruption budget), 2511.15315 (Ezzerg et al.: frequency budget,
  multiplicative penalty), 2506.01625 (robust satisficing), 2502.19006 (noise-free GP-UCB), 2410.16972, 2410.07533
  (linear corruption minimax; linear only), 2408.08859, 2405.11204 (dueling), 2301.12061 (biased distributed
  feedback), 2207.06456, and others. **None states a C·γ_T corruption term for GP/kernel bandits.**
- **Ye et al., ICML 2023 (2212.05949)**: Õ(√(T·dim_E·ln N) + ζ·dim_E) for general classes with eluder dimension
  dim_E. Seen in summary only. It is not specialised to RKHS. The eluder dimension of RKHS classes is not bounded by
  γ_T in general, so this does not give Cγ_T.
- **He et al., NeurIPS 2022 (2205.06811)**: Õ(d√T + dC). This is linear only.
- Web searches ("corruption-robust kernelized bandit Cγ_T", "weighted kernel ridge corruption information gain")
  found no kernel analogue of CW-OFUL and no improved RGP-PE.
- **Conclusion:** no prior C·γ_T (or C·γ_T·polylog) result for corrupted GP bandits was found. The search was not
  exhaustive: Google Scholar was not queried, and some citing papers were judged by title or abstract only.

## 6. Verdict: CONFIRMED-WITH-CAVEATS

**Confirmed.** Replacing (45)–(47) by the grouped operator-norm bound is valid for RGP-PE's exact estimator and λ.
It gives the confidence width β + C/√(λ l_hψ). With RGP-PE's own Lemmas 11, 13 and 14, the corruption regret is
24√2·log₂T·C·γ_T·√(η(2λ+1)/(λ ln η)) = O(C γ_T log T), compared with the original O(C γ_T^{3/2} log T).

**Caveats.**
1. **The algorithm must be modified.** Line 15 must use the new, narrower width. Tightening the lemma alone does not
   improve the regret of the unmodified algorithm, because the regret is driven by the width used for elimination.
2. **log T remains.** It is the same H̄ factor the paper hides in O*. Writing O*(Cγ_T) is legitimate only under the
   paper's own O* convention. Removing it would need C_h-adaptive widths, which are unavailable.
3. **The damaged-epoch argument from FRPE is irrelevant for RGP-PE under ADD.** It does no harm, but it should not be
   presented as part of the RGP-PE argument.
4. **The argument is elementary**: per-arm Cauchy–Schwarz in the Γ⁻¹ inner product, plus ‖φ_a‖²_{Γ⁻¹} ≤ 1/u_a. The
   improvement is real, but a note should present it modestly.
5. **The novelty check is partial** (§5).

Minor issues in the original paper, independent of R1:
- μ̃ in Eq. (7) equals the standard posterior mean.
- Eq. (10)/(50) should read √λ, not λ. As printed, it fails for λ > 1.

**On FRPE_THEORY.md P3:** the description "C√u_h/(λu_min) vs C_h/√u_min, factor √(u_h/u_min)" is accurate up to the
λ-convention. Its statement "‖d‖₂ ≤ Σ_a C_a/(σ√n_a)" is correct (with λ = σ²).
