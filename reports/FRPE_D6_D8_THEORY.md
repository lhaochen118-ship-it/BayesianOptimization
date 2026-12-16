# FRPE-RCGP: extensions D8 (value-adaptive adversary) and D6 (continuous domain)

Status of the whole note: **SELF_AUDITED_ONLY**. There was no independent reviewer. Notation, the algorithm,
P0–P4 and T1 are taken from `reports/FRPE_THEORY.md` unchanged unless stated. The numerical sanity checks were
throwaway scripts run in the session scratchpad and are not committed.

Recap of the notation used below:
- N = σ√(2 log(4T/δ)), L = B + N, E_N = {max_t |ε_t| ≤ N}.
- For epoch h and active point a ∈ S_h:
  - n_a = n_{h,a} is the number of queries of a;
  - C_a = C_{h,a} is the number of corrupted queries of a;
  - m_a = n_a − C_a is the number of clean queries of a.
- S_a = Σ_{x_t=a} 1/v_t, A = A_h = I + Σ_t φ_tφ_tᵀ/v_t, and σ_h(x) = ‖φ(x)‖_{A⁻¹}.
- Φ̃ has columns √S_a φ_a, so A = I + Φ̃Φ̃ᵀ and ‖A^{-1/2}Φ̃‖_op ≤ 1.
- Ψ has columns √n_a φ_a/σ, and V_full = I + ΨΨᵀ = I + σ⁻²Σ_{all t} φ_tφ_tᵀ, so log det V_full = ld_h ≤ 2γ_T.

---

## D8 — value-adaptive adversary

### Model

Same as FREQ (at most C corrupted rounds, arbitrary magnitude, the adversary knows f, the history and x_t), except
that at round t **the adversary also sees ε_t** before choosing c_t.

Noise assumption: ε_t is conditionally σ-sub-Gaussian given 𝒢'_{t−1}. This σ-field contains F_h⁰, all past noise,
all past adversary choices and x_t; it does not contain ε_t. This is the usual exogenous-noise assumption. Only the
*selection* κ_t = 1{c_t = 0} is now allowed to depend on ε_t.

### What survives unchanged

- **E_N.** ε_t is exogenous, so P(E_N) ≥ 1 − δ/2 still holds.
- **P0, P1.** Both are deterministic statements on E_N, valid for any values of the corrupted ξ_t. On E_N a clean
  round has |y| ≤ B + N = L, so v = σ². P1's proof never uses how the corrupted set was chosen.
- **P4.** The design (S_h, n_h, order) is F_h⁰-measurable and does not look at the epoch's responses.
  - (a)–(d) are statements about the design only.
  - (e) holds deterministically on E_N.

### What breaks: P2 as stated is false

P2 applies the self-normalised martingale bound to M = Σ_t κ_t X_t η_t. That requires κ_t to be predictable. Under
D8 κ_t depends on ε_t, so the theorem no longer applies, and the inequality itself fails.

**Attack A (selection by censoring).**
- Setup: one arm (k ≡ κ = 1, φ = 1), n rounds, σ = 1.
- The adversary corrupts the C rounds with the largest ε_t. It replaces each of their responses by an in-plateau
  value, for example y_t = f(x) − N. Those rounds are in the plateau, so v_t = σ² and they look clean to the
  algorithm.
- The clean sub-sample is {ε_t} minus its top-C order statistics.
- **Bias of the clean sub-sample mean.**
  - In expectation it is −(1/(n−C))·E[Σ top-C ε] ≈ −C σ √(2 log(n/C)) / n for C ≪ n. This uses the Gaussian tail
    for the order statistics: the C-th largest of n is about σ√(2 log(n/C)).
  - In the non-anticipating model the bias is 0.
- **Simulated (200 reps; script `experiments/frpe_aux/d8_numeric_check.py`, re-run in round 5 with identical output).** The clean SN statistic is (Σ_clean ε)²/(1 + m); the P2 bound is log(1+n) + 2 log(1/δ)
  with δ = 0.05.

  | n | C | clean-mean bias | prediction −C√(2log(n/C))/n | clean SN statistic (mean) | P2 bound | fraction violated |
  |---|---|---|---|---|---|---|
  | 100 | 5 | −0.10 | −0.12 | 2.0 | 10.6 | 1% |
  | 1000 | 30 | −0.070 | −0.079 | 5.8 | 12.9 | 7.5% (> δ) |
  | 10⁴ | 10³ | −0.19 | −0.21 | 341 | 15.2 | **100%** |

**Verdict on P2 (literal):** **NEGATIVE.** The clean-only self-normalised bound fails under a value-adaptive
adversary: the clean noise is biased by Θ(σ C √log(n/C) / n) per arm.

### (a) Worst-case removal bound (Lemma R)

**Lemma R.** Let ε_1, …, ε_n be the noises at one arm in one epoch. For any (adversarially, ε-dependently) chosen
removed set R with |R| = j ≤ C, and kept set K = [n] \ R:

1. **Deterministic, on E_N:** |Σ_{i∈R} ε_i| ≤ Σ_{top-j} |ε_i| ≤ j·N = j σ√(2 log(4T/δ)).
2. **Order-statistics refinement.** With probability ≥ 1 − δ', simultaneously for all R with |R| ≤ C:
   |Σ_{i∈R} ε_i| ≤ σ √(2j (j log(2en/j) + log(C/δ'))).
   - For j ≪ n this is about j σ √(2 log(2en/j)).

   *Proof.* Σ_{i∈R} s_i ε_i is σ√j-sub-Gaussian for any fixed R and fixed signs s. Take a union bound over the
   C(n, j)·2^j ≤ (2en/j)^j pairs (R, s) for each j ≤ C, at level δ'/C. Then
   max_s Σ_R s_i ε_i = Σ_R |ε_i| ≥ |Σ_R ε_i|. ∎
3. **Effect on the clean mean.**
   - The bias is |mean_K ε − mean_{[n]} ε| ≤ (|Σ_R ε| + (j/n)|Σ_{[n]} ε|)/(n − j).
   - Hence it is ≤ 2jN/(n − j) deterministically on E_N, and about C σ √(2 log(en/C))/n on the event of part 2.
   - Attack A shows the order σ C √log(n/C) / n is attained.

This is the requested "≤ σ·C·√(2 log n)/n per arm" bound, up to the constant inside the log.

### (b) Repair of P2/P3 (Lemma P2-VA, Theorem P3-VA)

The idea has three parts:
- Never put an ε-dependent selector inside a martingale.
- Use martingales only over index sets fixed at F_h⁰.
- Push the selection effect into a deterministic, corruption-like term handled by Lemma R(1) and the Φ̃ operator-norm
  trick of P3.

**Decomposition.** Fix epoch h. Let G_a = Σ_{x_t=a} ε_t (the full sum) and E_a = Σ_{x_t=a, clean} ε_t. Let
U = {a ∈ S_h : C_a ≤ n_a/2}. The set U is chosen by the adversary and depends on ε. The noise term of P3 is

  Σ_a φ_a E_a/σ² = Σ_{a∈U} φ_a G_a/σ² + Φ̃ w,

where w_a is defined as follows:
- for a ∈ U: w_a = −(Σ_{corrupted at a} ε_t)/(σ²√S_a);
- for a ∉ U: w_a = E_a/(σ²√S_a).

**Bound on w (deterministic on E_N).** On E_N, S_a ≥ m_a/σ², because clean rounds have v = σ².
- *a ∈ U.* m_a ≥ n_a/2, so √S_a ≥ √n_a/(√2σ). By Lemma R(1), |w_a| ≤ C_a N·√2/(σ√n_a).
- *a ∉ U with m_a ≥ 1.*
  - |E_a| ≤ m_a N, so |w_a| ≤ √m_a N/σ.
  - Since C_a > n_a/2 > m_a, we have √m_a < √(n_a/2) < √2·C_a/√n_a.
- *m_a = 0.* Then w_a = 0.

Hence **|w_a| ≤ √2 (N/σ) C_a/√n_a for every a**, and ‖w‖₂ ≤ √2 (N/σ) √(Σ_a C_a²/n_a). This was checked on
2·10⁵ random (n, C_a, σ, removal rule) cases with 0 violations; the maximum ratio was 1.000, with equality at
n = 2, C_a = 1.

**Bound on the full-noise part.**
- For any *fixed* U' ⊆ S_h, Σ_{a∈U'} φ_a G_a/σ² = Σ_{t: x_t∈U'} X_t η_t. Its index set is F_h⁰-measurable, so it is
  predictable. Abbasi-Yadkori et al. (2011, Thm 1) then gives, with probability ≥ 1 − δ_h 2^{−|S_h|}:
  ‖·‖²_{V_{U'}⁻¹} ≤ log det V_{U'} + 2 log(2^{|S_h|}/δ_h), with V_{U'} = I + Ψ_{U'}Ψ_{U'}ᵀ.
- A union bound over the 2^{|S_h|} subsets (S_h is fixed given F_h⁰) makes this hold for the random U.
- log det V_U ≤ log det V_full = ld_h.
- On E_N, A ⪰ I + Σ_{a∈U} m_a φ_aφ_aᵀ/σ² ⪰ ½ V_U, so ‖·‖_{A⁻¹} ≤ √2 ‖·‖_{V_U⁻¹}.

**Lemma P2-VA.** With δ_h = δ/(2H), on E_N and an event of probability ≥ 1 − δ/2, for all epochs h:

  ‖Σ_{a∈U} φ_a G_a/σ²‖_{A_h⁻¹} ≤ √2·√( ld_h + 2 log(2H/δ) + 2|S_h| ln 2 ).

**Theorem P3-VA.** Under the value-adaptive adversary, with probability ≥ 1 − δ, for all h and all x:

  |μ_h(x) − f(x)| ≤ ( β_h^VA + Z_VA √(Σ_a C_{h,a}²/n_{h,a}) ) σ_h(x),

where:
- β_h^VA = B_k + √2·√( ld_h + 2 log(2H/δ) + 2 ln 2·|S_h| );
- Z_VA = Z_rep + √2 N/σ = Z_rep + 2√(log(4T/δ)).

*Proof.* Use the bias and corruption terms of P3 as before. The corruption vector d of P3 and the selection vector w
both enter as Φ̃(d + w), so their contribution is ≤ σ_h(x)(‖d‖ + ‖w‖). Add Lemma P2-VA. ∎

**Size of the extra terms.**
- **Z_VA ≤ 2 Z_rep**, since Z_rep = √2√(a²+c²)/σ ≥ √2 a/σ ≥ √2 N/σ.
  - Example: σ = 0.25, B = 1.5, δ = 0.1, T = 512 gives N = 1.11 and Z_VA = 24.1 + 6.3 = 30.4.
- **β changes** by a factor √2, plus the additive 2 ln 2·|S_h| ≤ 2 ln 2·(2γ_T/ln η + 1) under the root.
  - This is still O(γ_T), with no extra log factor.
  - It does not depend on |𝒳|.
- **In terms of n, C, σ, δ:** the extra width per arm is √2·(σ√(2 log(4T/δ))/σ)·C_a/√n_a. That is a
  standardised shift of 2√(log(4T/δ))·C_a/√n_a, i.e. selection bias ≤ 2σ√(log(4T/δ))·C_a/n_a in mean units.
  - With Lemma R(2) instead of R(1), this can be sharpened to about σ C_a √(2 log(2e n_a/C_a))/n_a. That needs
    one more union over arms and epochs.

The algorithm needs only its constants changed: β_h → β_h^VA, which is computable because |S_h| and ld_h are known,
and Z_rep → Z_VA. With the old constants, coverage is not guaranteed under D8.

### (c) T1 under D8

The proof of T1 uses P3 only through the width (β_h + Z·C/√n_min)σ_h. Steps 1–6 go through verbatim with β → β^VA
and Z_rep → Z_VA. The damaged-epoch accounting in P4(e) is deterministic on E_N, and the probability budget is the
same (δ/2 + δ/2).

**Theorem T1-VA.** For C ≤ C_cap and a value-adaptive adversary, with probability ≥ 1 − δ:

  R_T ≤ 4(3+ψ)B
      + 8√2(2+√2)(3+ψ) β_H^VA √(ηC₁γ_T T)
      + 8√2(3+ψ) √(2ηC₁/ln η) · H · Z_VA · C_cap · γ_T
      + 32(3+ψ) B C γ_T / ln η,

where:
- β_H^VA ≤ B_k + √2·√( 2γ_T(1 + 2 ln 2/ln η) + 2 ln 2 + 2 log(2H/δ) );
- Z_VA = Z_rep + 2√(log(4T/δ)) ≤ 2 Z_rep.

So R_T = Õ(β_T√(γ_T T) + Z_rep C_cap γ_T) still holds. The clean term grows by at most a factor of about
√2·√(1 + 2 ln 2/ln η), and the corruption term by at most 2.

**Verdict D8.**
- P2 as stated: **NEGATIVE** (counterexample: Attack A).
- P2/P3 repaired, and T1 for value-adaptive adversaries with modified constants: **PROVED**.

Status: **SELF_AUDITED_ONLY**.

Caveats:
1. T2's C_cap must be recomputed with Z_VA and β^VA. It only gets smaller, and was already 0 for T ≤ 10⁴.
2. Not covered: an adversary that also sees *future* noise, or that adapts the design. The design is
   F_h⁰-measurable, so the adversary cannot influence it within an epoch.

---

## D6 — continuous domain D = [0,1]^d

### Setting

- f ∈ ℋ_k(D) with ‖f‖_k ≤ B_k.
- k is stationary, k(x,x') = κρ(x − x'), and **twice differentiable at 0**. Equivalently, its spectral measure μ has
  a finite second moment.
- Define Λ = −∇²k(0) = ∫ωωᵀ dμ(ω) and L_k = √λ_max(Λ).
- The noise and corruption model are as in FRPE_THEORY (or D8).

### Lemma L (RKHS ⇒ Lipschitz, global, no derivative of f needed)

For all x, x' ∈ D: |f(x) − f(x')| ≤ B_k L_k ‖x − x'‖₂.

*Proof.*
1. By Cauchy–Schwarz, |f(x) − f(x')| = |⟨f, k(x,·) − k(x',·)⟩| ≤ B_k ‖k(x,·) − k(x',·)‖_k.
2. ‖k(x,·) − k(x',·)‖²_k = 2(κ − k(x − x')) = 2∫(1 − cos ωᵀr) dμ(ω), with r = x − x'.
3. Since 1 − cos u ≤ u²/2 for all u, this is ≤ rᵀΛr ≤ L_k²‖r‖². ∎

Constants:
- **SE:** κ exp(−r²/(2ℓ²)) gives L_k = √κ/ℓ.
- **Matérn-ν with ν > 1:** standard scaling √(2ν) r/ℓ gives k(r) = κ(1 − ν r²/(2(ν−1)ℓ²) + o(r²)), so
  L_k = √(κν/(ν−1))/ℓ.
  - Check ν = 3/2: L_k² = 3κ/ℓ². Check ν = 5/2: L_k² = 5κ/(3ℓ²).
  - Λ is finite iff ν > 1.
- **Matérn-ν with ν ≤ 1:** only Hölder continuity is available. κ − k(r) ≤ c_ν κ (r/ℓ)^{2ν}, so
  |f(x) − f(x')| ≤ B_k√(2c_νκ)(‖x − x'‖/ℓ)^ν. See remark D6-iii.

### Discretisation

- Take the midpoint grid X_ε with m = ⌈√d/(2ε)⌉ points per axis.
- Its ℓ₂ covering radius is √d/(2m) ≤ ε, and N(ε) = |X_ε| = m^d ≤ (√d/(2ε) + 1)^d. This is ≤ (1/ε)^d up to the
  factor (√d/2 + ε)^d; with an ℓ∞ net of radius ε it is exactly ⌈1/(2ε)⌉^d.
- Run FRPE unchanged on the finite set X_ε, with the same kernel, B_k, σ, δ, η, C_cap and horizon T. For γ_T, use any
  public upper bound γ̄_T ≥ γ_T(D), for example the published SE/Matérn bounds.

**Facts used.**
1. **No misspecification.** The restriction f|_{X_ε} lies in ℋ_k(X_ε) with norm ≤ B_k, because restricting does not
   increase the RKHS norm. So the finite-arm problem on X_ε satisfies every assumption of T1 exactly. The corruption
   budget C is the same, since it counts rounds.
2. **Information gain.** γ_T(X_ε) ≤ γ_T(D), because the sup over designs is taken over a subset. P4 needs only an
   upper bound in ψ = ln η/(2γ̄_T): |S_h| ≤ 2γ/ln η + 1 ≤ 2γ̄/ln η + 1 and |S_h|ψ ≤ 1 + ψ still hold.
3. **No dependence on |𝒳| in the confidence widths.**
   - β_h comes from the self-normalised bound in feature space; P3 is uniform in x by Cauchy–Schwarz.
   - E_N is a union over T rounds, not over arms.
   - P1 and the H-union are arm-free.
   - D8's 2^{|S_h|} union is over *design* points, bounded via γ, not over X_ε.

   So **log N(ε) enters no constant of T1**. It would enter only if one used a per-arm union bound, e.g. a
   chi-square bound over all arms, giving β² ∝ log N(ε) = d log(√d T/2 + 1). That is a reason to avoid such bounds.
4. **Regret decomposition.** Let x* = argmax_D f and x*_ε be its nearest net point. Then
   R_T(D) = T(f(x*) − f(x*_ε)) + R_T^net ≤ T B_k L_k ε + R_T^net, by Lemma L.

### Theorem D6

Assume k is stationary with L_k < ∞ (SE, or Matérn ν > 1), C ≤ C_cap, and ε = 1/T. Then with probability ≥ 1 − δ,
FRPE on X_{1/T} satisfies

  R_T(D) ≤ RHS(T1)[γ_T := γ̄_T(D)] + B_k L_k.

Under a value-adaptive adversary the same holds with RHS(T1-VA).

Compared with T1:
- β, Z_rep, H, C₁ and ψ are unchanged, with γ replaced by γ_T(D).
- There is one additive constant, B_k L_k.
- N(ε) = (√d T/2 + 1)^d affects only computation.

Rates: γ_T(D) = O((log T)^{d+1}) for SE and Õ(T^{d/(2ν+d)}) for Matérn (Vakili et al. 2021). This gives
- SE: Õ(√T (log T)^{d+1} + C (log T)^{d+2});
- Matérn: Õ(T^{(ν+d)/(2ν+d)} + C T^{d/(2ν+d)}).

**Proof.** Combine facts 1–4 with T1 (or T1-VA) applied to the finite instance (X_ε, f|_{X_ε}). ∎

### Interaction with rare switching and repeats (D6-i)

- The design never touches more than |S_h| ≤ 2γ̄_T/ln η + 1 distinct points per epoch, however fine the net is.
  - Each switch multiplies the design determinant by more than η.
  - Near-duplicate grid points are highly correlated, so selecting one barely reduces the frozen sd of its
    neighbours, and they will not be selected separately unless the determinant grows by a factor η.
- Every selected point gets n_h(x) ≥ ⌈lψ⌉ repeats, so n_min is independent of ε.
- So discretisation does **not** dilute repeats, does not increase |S_h|, and leaves the Replication-Dilution
  argument (P1) and the per-action grouping (P3) intact.
- One adversarial nuance: the adversary cannot exploit a fine net by "spreading" corruption over neighbouring
  points. The corruption term depends on Σ_a C_a²/n_a over *selected* points only, and every selected point has
  ≥ ⌈lψ⌉ repeats.
- The real cost is computational: each frozen-sd argmax and each elimination sweep costs O(N(ε)) = O((√d T)^d) kernel
  evaluations. With an ℓ∞ net or ε = T^{−1/2}, the additive term becomes B_k L_k √d √T, which is still dominated by
  the clean term. The net then has size about (√(dT))^d.

### Remarks

- **(D6-ii) Coarser net.** ε = 1/√T already suffices for the rate, because the T B_k L_k ε = B_k L_k √T term is
  absorbed into the clean term √(γT). This shrinks the net to about T^{d/2} points.
- **(D6-iii) Matérn ν ≤ 1 (Hölder).** Choose ε = T^{−1/ν}. The discretisation term is
  T·B_k√(2c_νκ)(ε/ℓ)^ν = O(B_k). The net has size about T^{d/ν}, and the theorem is otherwise identical. The Hölder
  constant c_ν is not derived explicitly here, so this case is **PARTIAL**.
- **(D6-iv) Non-stationary kernels, other domains.** Replace L_k by sup_x √λ_max(∇_x∇_{x'}k(x,x')|_{x'=x}) via the
  same Cauchy–Schwarz argument. Not checked further.

**Verdict D6.**
- **PROVED** for stationary kernels with a finite second spectral moment (SE; Matérn ν > 1).
- **PARTIAL** for Matérn ν ≤ 1 (Hölder constant not made explicit).

Status: **SELF_AUDITED_ONLY**. The key observation is that FRPE's confidence width has no log |𝒳| term, so the
covering costs only the additive B_k L_k plus computation.
