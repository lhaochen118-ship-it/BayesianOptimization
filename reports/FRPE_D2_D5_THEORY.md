# FRPE-RCGP — items D2 (removing the H factor) and D5 (γ-dependent FREQ lower bound)

Status of the whole file: **SELF_AUDITED_ONLY**. Nobody else has reviewed these proofs. No literature claim here
was re-verified against the primary sources in this pass; external results are cited from memory and flagged [CITE?].

Setting and notation follow `reports/FRPE_THEORY.md`. The points used here:
- finite 𝒳 with |𝒳| = K;
- |f| ≤ B = B_k√κ;
- FREQ adversary: it sees x_t but not ε_t, corrupts at most C rounds, with arbitrary magnitude;
- epochs h = 0, 1, … with l_h = 2^{h+1}, H = ⌈log₂ T⌉, and ψ = ln η/(2γ_T);
- Δ_h = Z_rep C_cap/√n_min,h.

Code check: `src/bo_research/frpe/design_schedule.py::rare_switching_design` rebuilds the design covariance from the
prior in every epoch (`S = Ka.copy()`). So the design of epoch h uses only l_h input points, and P4(d) holds with
γ_{l_h}, not just with γ_T. D2.1 relies on this.

Symbols used for flags: **[✓]** checked step; **[?]** step I am unsure of; **[H]** heuristic, not proved.

---

## D2 — removing the H = ⌈log₂ T⌉ factor

### D2 summary of results

| # | Statement | Verdict |
|---|---|---|
| D2.1 | The T1 corruption term is really c·Z C_cap √γ_T Σ_h √γ_{l_h}. For polynomially growing γ (Matérn etc.) this is O(Z C_cap γ̄_T/(1−2^{−g/2})): **no H factor**. For polylog γ (SE), a factor ≈ 2H/(d+3) remains. | **PROVED** (refined summation of T1) |
| D2.2 | No analysis of fixed-width FRPE can charge only C_h (the true per-epoch counts). At C = 0 there is a 2-arm instance with regret ≥ c·Z_rep C_cap σ/((1+η)(3+ψ)). | **NEGATIVE** (proved; one design-balance step flagged [?]) |
| D2.3 | Adaptivity to unknown C is impossible under FREQ, because the adversary sees x_t. Suppose an algorithm satisfies R_T ≤ R₀ + a·C for every C, with clean regret R₀ = o(T). Then a ≥ Ω(ΔT/R₀). So doubling, multi-layer and BARBAR-style schemes cannot give additive Σ_h C_h-type bounds in this model. | **NEGATIVE** (proved) |
| D2.4 | BARBAR-style kernel variant with an adversary that does **not** see x_t (outside FREQ) | **OPEN** (sketch only) |
| D2.5 | Whether a known-cap epochal algorithm can avoid H for SE-type (polylog) γ | **OPEN**. In the K-armed case H is not information-theoretically needed (see D5.2). |

Overall D2 verdict: **PARTIAL**. H is removed for polynomial-γ kernels. Charging only C_h is impossible.
Adaptive-C (BARBAR / doubling) routes are provably closed under FREQ. The polylog-γ case is open.

### D2.1 — refined summation (PROVED)

**Statement.** Assume the hypotheses of T1. Let γ̄ be any nondecreasing upper bound on the maximum information gain
γ_l, and use γ̄ in place of γ in P4. Then with probability ≥ 1 − δ, the third (corruption) term of (T1) can be
replaced by

  R_corr ≤ 8√2(3+ψ) √(2ηC₁/ln η) · Z_rep C_cap · √γ̄_T · Σ_{h≤H} √γ̄_{l_h}.             (D2.1)

**Corollary (polynomial growth).** Suppose γ̄_l/γ̄_{2l} ≤ 2^{−g} for all l, with some g ∈ (0, 1]. For example
γ̄_l = Γ l^g (log l)^p with p ≥ 0. Matérn-ν has g = d/(2ν+d), via the Vakili et al. 2021 bound [CITE?]. Then

  R_corr ≤ 8√2(3+ψ) √(2ηC₁/ln η) · Z_rep C_cap γ̄_T / (1 − 2^{−g/2}).

This replaces H by 1/(1 − 2^{−g/2}) ≤ 2.89/g + 1. That is an improvement as soon as g ≳ 3/log₂ T.

**Corollary (polylog growth).** Take γ̄_l = Γ (ln l)^{d+1} (SE). Then
Σ_{h<H} √γ̄_{2^{h+1}} ≈ (2/(d+3)) H √γ̄_T, so the factor H/((d+3)/2) remains.

**Proof.**
1. *Per-query regret in epoch h+1.* T1 step 2 (undamaged epoch h) gives f(x*) − f(x) ≤ 2(β_h + Δ_h)(σ^R_h(x*) + σ^R_h(x)).
   - P4(e) gives σ^R_h(z)² ≤ 2 σ^des_h(z)².
   - P4(d) gives σ^des_h(z)² ≤ ηC₁γ_{l_h}/l_h for z ∈ A_h.
   - P4(d) needs Σ_{j≤l_h} σ²_{j−1}(x_j) ≤ C₁ γ_{l_h} for the **epoch's own** l_h design points. This holds because
     the design restarts from the prior (code check above). [✓]
   - Hence f(x*) − f(x) ≤ 4√2(β_h + Δ_h) √(ηC₁γ̄_{l_h}/l_h).
   - T1 wrote γ_T here. That is a valid but looser upper bound.
2. *Corruption part of epoch h+1* (length ≤ 2(3+ψ)l_h). If l_hψ ≥ 1, then Δ_h ≤ Z C_cap/√(l_hψ), and the corruption
   part is
   2(3+ψ) l_h · 4√2 · Z C_cap (l_hψ)^{−1/2} · √(ηC₁γ̄_{l_h}/l_h) = 8√2(3+ψ) Z C_cap √(ηC₁ γ̄_{l_h}/ψ).
   - Substituting 1/ψ = 2γ̄_T/ln η gives the summand of (D2.1).
   - If l_hψ < 1, then n_min ≥ 1 and the summand is 8√2(3+ψ) Z C_cap √(ηC₁ l_h γ̄_{l_h}). This is smaller, since
     l_h < 1/ψ. [✓]
3. *Summing over epochs.* Sum over h ≤ H; the final incomplete segment is covered as in T1 step 3. This gives (D2.1).
4. *Polynomial corollary.* By the ratio assumption, √γ̄_{l_h} ≤ √γ̄_{l_{H'}} · 2^{−g(H'−h)/2}, where H' is the last
   complete epoch.
   - l_{H'} ≤ T because Σ l_h ≤ T, so the geometric sum is ≤ √γ̄_T/(1 − 2^{−g/2}).
   - The final segment is controlled by the width of epoch H', so it adds at most one further term of the same
     size. That term is absorbed by enlarging the constant 1/(1−2^{−g/2}) to 1 + 1/(1−2^{−g/2}). [✓]
5. *Unchanged terms.* The clean term and the damaged term are unchanged. In particular, damaged epochs need
   l_h < 4Cγ_T/ln η, which involves the true C and no H. ∎

**Variant (algorithm change, also proved with the same algebra).** Use an epoch-dependent ψ_h = ln η/(2γ̄_{l_h}).
- P4(a)–(c) hold verbatim with γ̄_{l_h}: switches ≤ 2γ̄_{l_h}/ln η, and N_h ≤ (3+ψ_h)l_h.
- P4(e) damaged threshold: l_h < 4Cγ̄_{l_h}/ln η ≤ 4Cγ̄_T/ln η.
- The summand becomes ∝ Z C_cap γ̄_{l_h}, so R_corr ∝ Z C_cap Σ_h γ̄_{l_h}.
- By Cauchy–Schwarz this is ≤ (D2.1) up to constants: Σ γ̄_{l_h} ≤ √γ̄_T Σ √γ̄_{l_h}.
- It still keeps H/(d+2) for SE.
- [?] The factor (3+ψ_h) is then ≤ 3 + ψ_0, which can be large when γ̄_{l_0} is tiny. Cap it as ψ_h ≤ 1 to keep
  constants bounded.

### D2.2 — charging only C_h is impossible for fixed widths (NEGATIVE)

**Statement.** Take K = 2, k = κI with κ = 1, f(x₁) = g > 0, f(x₂) = 0, and **C = 0**. Run FRPE with any cap
C_cap ≥ 1 and suppose T ≥ 8(3+ψ)Z C_cap σ/g. Then, on the event of P3:

  R_T ≥ 2 Z_rep C_cap σ/((1+η)(3+ψ)) − O(g(σ² + 1)).

Hence no bound of the form R_clean + F(Σ_h C_h) holds: the C_cap-dependence is paid even when every C_h = 0.

**Proof.**
1. *Survival condition.* With C = 0 and on the P3 event, |μ_h(x_i) − f(x_i)| ≤ β_h σ_h(x_i). Arm 2 survives
   elimination after epoch h iff μ_h(x₁) − μ_h(x₂) ≤ (β_h + Δ_h)(σ₁ + σ₂). The left side is ≤ g + β_h(σ₁ + σ₂).
   So arm 2 survives whenever g ≤ Δ_h(σ₁ + σ₂). [✓]
2. *Lower bound on Δ_h σ_i.*
   - n_min,h ≤ N_h ≤ (3+ψ)l_h (P4(c)), so Δ_h ≥ Z C_cap/√((3+ψ)l_h).
   - With only clean data, v = σ² and σ_h(x_i)² = (1 + n_i/σ²)^{−1} ≥ σ²/(σ² + N_h).
   - Hence Δ_h(σ₁ + σ₂) ≥ 2Z C_cap σ/((3+ψ)l_h + σ²). [✓]
3. *Last surviving epoch.* Let h* be the largest h with (3+ψ)l_h + σ² ≤ 2Z C_cap σ/g. Arm 2 is active in every
   epoch ≤ h*+1.
4. *Design balance* [?]. For two orthogonal arms, the frozen-argmax rule plays the lower-count arm until
   det(I + K/σ²) grows by the factor η, and then re-freezes. This gives
   (1 + n_max/σ²) ≤ η(1 + n_min/σ²) + O(1), so count_{h+1}(x₂) ≥ l_{h+1}/(1+η) − σ² − 1.
   - I checked this by reading the code, not by a full proof. The tie-breaking rule (lowest index) only shifts it by
     O(1).
5. *Regret.* The regret is ≥ g · count_{h*+1}(x₂). By maximality of h*,
   l_{h*+1} > (2Z C_cap σ/g − σ²)/(3+ψ). Combining the two gives the claim. ∎

**Interpretation.** The algorithm must protect every epoch against C_cap, because the adversary chooses where to
spend its budget. So the width, and hence the regret, depends on C_cap and not on C_h. This instance gives no H,
though: a single gap g is paid once. To force H for this algorithm, one would need gaps at every scale, each
absorbing a constant fraction of every epoch's plays. For independent arms the per-arm accounting gives only
O(K Z C_cap σ) [H] (see D5.2), so I could **not** build an algorithm-specific Ω(H) instance.

### D2.3 — adaptive C is impossible under FREQ (NEGATIVE)

**Theorem D2.3.** Take any algorithm 𝒜, possibly randomised, and two arms (or two disjoint bumps) with
f = Δe₁ and f' = Δe₁ + 2Δe₂, where Δ ≤ B/√5 so that ‖f'‖_k ≤ B_k. Let n₂ be the number of queries of x₂.

Adversary on f' with count budget C: while fewer than C rounds have been corrupted, a query of x₂ gets
c_t = f(x₂) − f'(x₂) = −2Δ. The observation is then y = ε_t. It is in the plateau, non-anticipating, and needs only
x_t.

Then

  E_{f'}[R_T] ≥ Δ(T − C)·P_f(n₂ ≤ C) ≥ Δ(T − C)(1 − E_f[n₂]/(C+1)).

**Corollary.** Suppose 𝒜 satisfies, for all instances and all count-C FREQ adversaries,
E R_T ≤ R₀(T) + a·C, with the same 𝒜 for every C (C unknown). Take C = ⌈2R₀/Δ⌉, so that E_f n₂ ≤ R₀/Δ ≤ (C+1)/2
and P_f(n₂ ≤ C) ≥ 1/2. Then:

  Δ(T − C)/2 ≤ R₀ + a(2R₀/Δ + 1),   i.e.   a ≥ (Δ²T/4 − ΔR₀ − O(Δ²))/(2R₀ + Δ) = Ω(ΔT/R₀).

With R₀ = Õ(√(γT)), any unknown-C algorithm pays a corruption coefficient of order √(T/γ). This is the C·√T-type
("multiplicative") rate. There is a high-probability version: replace expectations by the 1−δ events, with
C = ⌈R₀/Δ⌉.

**Proof.**
1. *Coupling.* Let τ be the round of the (C+1)-th query of x₂. By induction over t, on {n₂(t) ≤ C} the conditional
   law of y_t given the history and x_t is the same under (f, clean) and (f', adversary):
   - if x_t = x₁, both give Δ + ε_t;
   - if x_t = x₂, both give ε_t, because the budget is not exhausted.
   The algorithm's kernels are the same. So the trajectory laws agree on every event E ∩ {n₂(T) ≤ C}, E ∈ 𝓕_T. [✓]
2. *Regret on that event.* Under f', regret = Δ(T − n₂) ≥ Δ(T − C). [✓]
3. *Clean count.* Under f, regret ≥ Δ·n₂, so E_f n₂ ≤ R₀/Δ. Markov's inequality completes the proof. ∎

**Consequence for D2(b) and D2(c).**
- *Doubling with a certificate* (run with ĉ, double on detected inconsistency). The run above shows the
  corruption can be **undetectable**: the trajectory is identical in law to a clean run of f. So no certificate
  can fire. Doubling only helps if eliminated points are re-sampled. Even then, D2.3 bounds what any scheme can
  achieve.
- *Lykouris et al. 2018 (multi-layer) and Gupta–Koren–Talwar 2019 (BARBAR)* [CITE? for the exact model]. Both
  analyses need the corruption c_t(·) to be fixed **before** the learner's random arm draw. Then the expected
  corruption landing on arm i is ∝ p_i·C, and the estimation error is C_h/N_h rather than C_h/n_i.
  - Under FREQ the adversary sees x_t and puts its whole budget on the rarely sampled arm. That is exactly the
    mechanism of D2.3.
  - Hence **no BARBAR-style Σ_h C_h × (something) bound is possible under FREQ** unless C is known. With known C,
    the cap must be used in every epoch (D2.2).
- This matches the known "strong vs weak adversary" dichotomy in corrupted linear bandits (He et al. 2022;
  Bogunovic et al. 2021) [CITE?: I believe both contain an analogous impossibility, not re-checked].

### D2.4 — BARBAR-style variant for an action-oblivious adversary (OPEN; sketch)

Outside FREQ, assume the adversary fixes c_t(·) before x_t ~ π_h is drawn.

**Sketch.**
- In epoch h, sample x ~ π_h, where π_h is a gap-weighted design.
- Requirement on π_h: for all x, σ_h(x) ≤ max(Δ̂_{h−1}(x), 2^{−h})/ζ, at minimal cost Σ π_h Δ̂_{h−1}.
- Plug in the P-IMQ (or clipped, see below) estimator.

**Needed lemma (not proved).** E[corrupted mass at a] ≤ π_h(a) Σ_{t∈h} 1{c_t ≠ 0} + concentration. The grouped
operator-norm bound of P3 would then give a corruption error ≈ Z C_h √(Σ_a π_h(a)²/n_a)·σ_h ≈ Z C_h σ_h/√N_h.

**Then** BARBAR's geometric decay would give R = Õ(clean) + O(Z Σ_h C_h · γ-factor) without H. The γ-factor is
unknown to me: it depends on how large a gap-weighted design must be. The kernel analogue of BARBAR's
"Σ_i 1/Δ_i²" is not available to me.

**Two blocking issues.**
1. Hard elimination is replaced by soft weights over a possibly huge 𝒳.
2. The rare-switching/repeat structure that gives P1 conflicts with i.i.d. sampling.

Kang–Hsieh–Lee 2023 (Lipschitz) may contain a related construction [CITE?].

**Verdict: OPEN.**

**Side remark (proved, elementary).** On E_N, every clean observation satisfies |y| ≤ L. So clipping y to [−L, L]
leaves clean data untouched, and turns a count-C FREQ adversary into an additive one with per-round magnitude
≤ L + B. Z_rep·σ = √2√(a² + c²) is of the same order as L + B. For theory purposes, P-IMQ and hard clipping
therefore have the same envelope up to constants. [?] Whether P-IMQ's soft weighting gains anything provable over
clipping is not established.

---

## D5 — γ-dependent FREQ lower bound for in-plateau count corruption

### D5.0 — correction to `FRPE_THEORY.md` (literature consistency check)

FRPE_THEORY says a FREQ count budget C "is at least as strong as an ADD budget C·B₀", so that Cai–Scarlett's
lower bound "applies to FREQ with C_ADD = C·B₀". **This is not correct as a transfer of lower bounds.**
- Cai–Scarlett's ADD adversary corrupts about C_ADD/ε rounds with magnitude ε, many small corruptions. A count-C
  adversary cannot simulate that.
- Conversely, count-C with unbounded magnitude is not inside ADD(C·B₀).
- Neither model contains the other. Only the intersection, count ≤ C with magnitude ≤ B₀, lies in both.
- So the SE Ω(C (log T)^{d/2}) and Matérn Ω(C^{ν/(d+ν)}T^{d/(d+ν)}) bounds do **not** transfer to FREQ-count. D5.1
  below is the correct count-model analogue.
- The upper-bound side of that check is unaffected.

### D5.1 — theorem (PROVED)

**Packing.** Let ε ∈ (0, B]. Let M(ε) be the largest M such that there are disjoint regions R₁, …, R_M ⊆ 𝒳 and
functions f₁, …, f_M with:
- ‖f_j‖_k ≤ B_k;
- f_j = 0 outside R_j;
- max f_j = ε;
- f_j ≥ 0.

**Theorem D5.1.** Let 𝒜 be any algorithm: deterministic or randomised, knowing C, T and the noise level. Let
M = M(ε) ≥ 4 and T₀ = ⌊M(C+1)/2⌋. Then there is a j ∈ [M] and a count-C, in-plateau, non-anticipating FREQ
adversary such that

  E_{f_j}[R_T] ≥ ε·(min(T, T₀) − C)/2,

which is ≥ ε M C/8 when T ≥ T₀. Hence

  inf_𝒜 sup_{f, adv} E R_T ≥ (C/8) · sup{ ε M(ε) : ε ≤ B, M(ε)(C+1) ≤ 2T },

on top of the clean lower bounds.

**Instance family and adversary.**
- Instances: f_j, j ∈ [M].
- Adversary A_j: if x_t ∈ R_j and fewer than C rounds have been corrupted so far, set c_t = −f_j(x_t). Then
  y_t = ε_t.
  - It uses at most C corrupted rounds.
  - It needs only x_t (non-anticipating).
  - The corrupted observation is pure noise, so it is in the plateau (|y| ≤ N ≤ L on E_N). It is also undetectable
    off E_N, since it has exactly the clean-noise law.

**Proof.**
1. *Reference model and coupling.* Let P₀ be the law of the trajectory with f ≡ 0 and no corruption. Let N_j(t) be
   the number of queries in R_j up to round t. By induction over t, on {N_j(t) ≤ C} the conditional law of y_t given
   the history and x_t is N(0, σ²)-type noise under both (f_j, A_j) and P₀:
   - if x_t ∉ R_j, then f_j(x_t) = 0;
   - if x_t ∈ R_j, the budget remains because at most N_j(t) − 1 < C rounds have been used.
   So the two laws agree on every event E ∩ {N_j(T') ≤ C}, E ∈ 𝓕_{T'}. [✓]
2. *Regret on that event.* Under f_j, each round with x_t ∉ R_j has regret ε. So
   R_T ≥ ε(T' − N_j(T')) ≥ ε(T' − C) on {N_j(T') ≤ C}, and
   E_j R_T ≥ ε(T' − C) P₀(N_j(T') ≤ C).
3. *Averaging over j.* The regions are disjoint, so Σ_j N_j(T') ≤ T'. By Markov,
   (1/M) Σ_j P₀(N_j(T') ≤ C) ≥ 1 − T'/(M(C+1)) ≥ 1/2 for T' = min(T, T₀).
   So max_j E_j R_T ≥ ε(T' − C)/2.
4. *Final bound.* If T' = T₀ and M ≥ 4, then T₀ − C ≥ M(C+1)/2 − 1 − C ≥ MC/4 (for C ≥ 1; [✓] up to rounding).
   ∎

**Why the count budget changes the optimisation compared with Cai–Scarlett.**
- Under ADD each hidden query costs ε, so the adversary hides about C/ε queries, and the regret is ≈ C·M(ε). Small
  ε is then free for the adversary.
- Under count each hidden query costs 1, whatever its magnitude. The regret is ≈ C·εM(ε), so the product ε·M(ε)
  has to be maximised.
- The in-plateau constraint is never binding, because zeroing a bump keeps y in the noise range.

### D5.2 — corollaries

**(i) Finite K arms, k = κI (inside FRPE's own scope).** Here f_j = B·1{x = x_j} and M(B) = K. If T ≥ K(C+1)/2:

  R_T ≥ K C B/8.

Moreover γ_T(κI) = (K/2) log(1 + κT/(Kσ²)). So **R_T = Ω(C·B·γ_T / log(1 + κT/(Kσ²)))**: a γ-dependent lower
bound, tight in γ up to one log.

Comparison with T1 on this kernel:
- T1 (and also D2.1, since γ is logarithmic here) gives ≈ Z_rep σ · C · K log T · H, where Z_rep σ ≍ L + B.
- Gap ≈ ((L + B)/B) · log T · H = O(log² T).
- [H] A per-arm elimination analysis for independent arms (survive while ZσC_cap/n ≳ gap, per-arm plays doubling)
  gives O(K(L + B)C_cap), with no logs. That would make the count bound tight up to (L + B)/B. This is not proved
  here: FRPE's design-based per-arm counts can jump when |A_h| drops.

**(ii) SE kernel on [0,1]^d.** A bump of width w and height ε needs ε ≤ B·exp(−c/w²) [CITE? standard bump bound
from Scarlett et al. 2017], and M ≍ w^{−d}. Hence ε M(ε) ≤ B · max_u u^{d/2} e^{−u} ≍ B (d/(2e))^{d/2}.
- **This gives only Ω(c_d C B)**: the same order as T3's two-point bound, with no γ or log T gain.
- Under count corruption, packing more bumps costs height exponentially fast.

**(iii) Matérn-ν on [0,1]^d.** Here M(ε) ≍ (B/ε)^{d/ν}, so ε M(ε) = B^{d/ν} ε^{1−d/ν}.
- If d ≤ ν, take ε ≍ B: Ω(C B).
- If d > ν, take the smallest admissible ε, with M(ε) ≍ T/C: R_T = **Ω(B C^{ν/d} T^{1−ν/d})**.
- Sanity check (my algebra): this is always ≤ max(T^{(ν+d)/(2ν+d)}, C T^{d/(2ν+d)}) (clean + T1's Cγ_T up to
  logs). The two curves cross at C* = T^{ν(d−2ν)/((2ν+d)(d−ν))}, where the clean term still dominates. So there is
  no contradiction with T1. [✓ algebra checked once]

**Answer to "Ω(C·g(γ_T)) or Ω(C·M·Δ)?"**
- **Ω(C·M·Δ) holds exactly** (D5.1), with Δ = ε the bump height and M = M(ε). Each query of the true bump costs one
  corruption, and the learner must, on average over a symmetric family, put about C queries into each of M regions.
- Whether this is Ω(C·g(γ_T)) depends on the kernel:
  - yes for independent arms (g(γ) = γ/log T);
  - yes in a T-dependent form for rough Matérn (d > ν);
  - **no gain for SE** with this technique.
- No kernel-free Ω(C·g(γ_T)) with g → ∞ follows from it. I cannot rule one out for SE: that would need either a
  better construction or an O(CB) + clean upper bound for SE.

### D5.3 — deterministic vs randomised algorithms

- **Under FREQ (adversary sees x_t), the distinction does not matter.** D5.1 uses only expected counts under P₀,
  averaged over a uniformly random j. It therefore holds for every randomised 𝒜.
- **It matters for an action-oblivious adversary** (one that fixes c_t(·) before a random x_t is drawn and pays 1
  count per round with c_t ≢ 0).
  - Against a randomised 𝒜 that puts positive mass on all M regions every round, hiding bump j means corrupting
    every round. The budget then runs out after C rounds, and only the two-point Ω(CB) of T3 survives. (T3 works
    for oblivious adversaries: corrupt the first C rounds globally.)
  - Against a deterministic 𝒜, x_t is predictable, and D5.1 applies unchanged.
- This mirrors why Cai–Scarlett state their lower bound for deterministic algorithms: their adversary knows only
  the player's distribution [CITE? model details from the earlier summary in FRPE_THEORY].

### D5 verdict

**PARTIAL.**
- PROVED:
  - the count-model lower bound Ω(C · sup_ε ε M(ε));
  - the γ-dependent instance Ω(K C B) = Ω(C B γ_T/log T) for finite independent arms;
  - Ω(B C^{ν/d} T^{1−ν/d}) for Matérn with d > ν;
  - a correction: Cai–Scarlett's ADD lower bounds do not transfer to FREQ-count.
- OPEN: any γ-dependence for SE-type kernels. The remaining gap to T1 is Z_rep·γ_T·H/B in general, and O(log² T) in
  the K-armed case.

---

## Overall verdicts (all SELF_AUDITED_ONLY)

- **D2: PARTIAL.**
  - H removed for polynomial γ: PROVED.
  - Charging only C_h: NEGATIVE.
  - Unknown-C / BARBAR / doubling under FREQ: NEGATIVE (impossibility).
  - Polylog γ, and the action-oblivious BARBAR variant: OPEN.
- **D5: PARTIAL.**
  - Ω(C·M(ε)·ε) for any algorithm: PROVED.
  - Ω(KCB) = Ω(CBγ_T/log T) for finite independent arms: PROVED.
  - SE: no γ gain with this technique; OPEN.
  - The deterministic vs randomised distinction matters only for action-oblivious adversaries.
