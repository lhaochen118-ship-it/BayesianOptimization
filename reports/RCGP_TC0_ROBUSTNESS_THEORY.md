# Is FC-RCGP-UCB with T_c := 0 robust? A counterexample, and what can be proved

Date: 2026-12-15. Owner request: "Chứng minh RCGP-UCB với T_c=0 bền vững" ("prove that RCGP-UCB with T_c = 0 is robust").

Status: self-audited derivation, not peer-reviewed. Every number below is reproduced by
`experiments/rcgp_tc0_theory_check.py`, which writes `results/TC0_THEORY/` (900 bandit runs and 270 coverage runs,
all completed without exceptions, about 3 minutes on 4 CPUs; `extras.json` takes seconds). §8 lists every
correction made to this document after the first push.

## 0. Bottom line

1. **The claim as stated is false in the worst case (Theorem B).**
   - Setting: two arms, κ = 1, σ = 0.25, δ = 0.1, f = (1, 0.5).
   - FC-RCGP-UCB with T_c := 0 (the A-branch winner "FC[0]") is locked out of the optimal arm by in-plateau
     corruptions, which the P-IMQ weight cannot see.
   - Without using B: n = 2 corruptions lock it out for T = 10² to about 10¹⁴ (the condition first fails at
     T ≈ 10^14.5); n = 3 lock it out for every T (proved below for these constants; checked up to 10^149.5).
   - With the theory's B = 2.86, one corruption locks it out for every T < 10¹³⁶.
   - For fewer corruptions than this, the lock-out is not permanent: arm a is retried once w_t σ_a exceeds |μ_a|.
     Regret is then about Δ times that unlock time, which is sublinear asymptotically but astronomically delayed.
   - Regret is then ≥ Δ(T − n): linear, with probability ≥ 1 − δ.
   - The numerical runs confirm this exactly: regret 499.5 at T = 1000 and 4999.5 at T = 10⁴, in every seed. The
     optimal arm is pulled once.
   - Plain GP-UCB and the upstream β-schedule fail in the same way.
2. **What can be proved instead (Theorem A): a Ψ-free, magnitude-free regret bound for a known corruption count
   C ≥ T_c.**
   - Width: w_t = B_k + √(log det A_t + 2 log(1/δ)) + Z·C, where Z = (L + B + c + σ²/c)/σ.
   - Bound: R_T ≤ 2w_T √(2κTγ_T / log(1 + κ/σ²)) + 2B_k√κ·C, with probability ≥ 1 − 2δ.
   - This is sublinear iff C = o(√(T/γ_T)) up to log factors. For comparison, the RCGP-UCB paper states a
     tolerance of O(T^{1/4}) corruptions for its Ψ width (Ezzerg et al. 2026, as stated there; not re-derived
     here).
   - In the counterexample this policy (PF-RCGP-UCB[C = n]) gets:
     - regret 46 / 127 at T = 1000 for n = 1 / 3;
     - regret 81 / 370 at T = 10⁴;
     - versus 239 – 2429 for the oracle-Ψ RCGP-UCB, and 499.5 / 4999.5 for T_c := 0.
3. **What T_c := 0 does guarantee (Proposition C).** It is robust to corruptions that land far outside the plateau.
   - Each such corruption contributes at most z_j ≈ √κ c² / (σ² e_j) → 0 to the confidence error, where e_j is its
     distance past the plateau.
   - With e ≈ 10⁶, Σz_j ≈ 0 for 16 corruptions.
   - It is not robust to in-plateau corruptions, nor to corruptions just past the plateau (e ≈ c).
   - This is the theory behind the empirical A5 picture: FC[0] wins at A ≫ L, and every method loses about 25 per
     corruption at A ≤ L.

So the request cannot be fulfilled as stated, because the statement is false. Theorem B shows it is false, and
Theorem A with Proposition C states exactly what is true.

## 1. Setting and notation

- **Arms.** A finite arm set 𝒳 (|𝒳| = K) with kernel k, κ = max_x k(x, x), and feature map φ with k(x, x′) = ⟨φ(x),
  φ(x′)⟩. Finite K means finite dimension.
- **Objective.** f(x) = ⟨φ(x), θ⟩ with ‖θ‖ = ‖f‖_k ≤ B_k. Hence sup|f − g| ≤ B := B_k√κ for centre g = 0.
- **Observations.** y_t = f(x_t) + ε_t, with ε_t i.i.d. σ-sub-Gaussian, except at T_c rounds, where the adversary
  replaces y_t.
- **Primary (FREQ) adversary.** The decision to corrupt round t, and the value y_t, are measurable with respect to
  the history F_{t−1}, x_t and the adversary's own randomness. The adversary does not see ε_t.
  - A value-adaptive adversary that sees ε_t is excluded: its selection bias breaks the martingale argument below.
- **FC-RCGP (P-IMQ, fixed centre).** Exactly as `pimq_terms` (`src/bo_research/core/finite_gp.py`):
  - e = max(|y − g| − L, 0)
  - v = σ²(1 + e²/c²)
  - ỹ = y + 2σ² sign(y − g)·e / (c² + e²)
  - The posterior conditions exactly on ỹ_s ~ N(f(x_s), v_s).
  - Inside the plateau (e = 0), ỹ = y and v = σ²: identical to a GP.
- **Plateau.** N_T = σ√(2 log(2T/δ)) and L ≥ B + N_T. Then E_N = {max_t |ε_t| ≤ N_T} has probability ≥ 1 − δ, and
  on E_N every clean observation lies inside the plateau.
- **Feature form.** With X_s = φ(x_s)/√v_s and A_t = I + Σ_{s≤t} X_s X_sᵀ:
  - μ_t(x) = φ(x)ᵀ A_t⁻¹ Σ_s X_s ỹ_s/√v_s
  - σ_t²(x) = ‖φ(x)‖²_{A_t⁻¹}
  - This is the kernelised posterior with prior GP(0, k).
- **Information gain.** γ_T = max_{|S|=T} ½ log det(I + σ⁻² K_S).

## 2. Theorem B: T_c := 0 is not robust (counterexample)

**Setup.**
- K = 2 independent arms (k = κI), f = (f_a, f_b) with f_a > f_b ≥ 0, Δ = f_a − f_b. (The same proof works for K
  independent arms with some suboptimal f_b ≥ 0: replace ℓ_t by √(2 log(Kπ²t²/(6δ))), which √β′_t still dominates.)
- Any index policy x_t = argmax μ_{t−1} + w_t σ_{t−1}, where w_t is nondecreasing and satisfies w_t ≥ ℓ_t :=
  √(2 log(π² t² / (6δ))).
- The RCGP-UCB theory width with T_c := 0 is w_t = √β′_t = √(2 log(K t² π² / (2δ))) ≥ ℓ_t.
- The adversary replaces the first n pulls of arm a by y = g − L. This is inside the plateau (e = 0), so the RCGP
  weight equals the GP weight.

**Claim.** If

  L·n·κ > w_T·σ·√κ·√(nκ + σ²),        (★)

then with probability ≥ 1 − δ arm a is pulled at most n times, and R_T ≥ Δ(T − n).

**Proof.**
1. *Arm a after its n corrupted pulls.* Arm a's posterior uses only its own data, because the arms are
   independent. After the n corrupted pulls:
   - μ_a = −L·nκ / (nκ + σ²)
   - σ_a = σ√κ / √(nκ + σ²)
   - These do not change while a is not pulled. So for all t ≤ T, UCB_a,t ≤ μ_a + w_T σ_a, which is < 0 by (★).
2. *Arm b, at every time t.* Suppose arm b has m ≥ 1 clean observations with sample mean ȳ_m. Write s = σ²/κ. Then:
   - μ_b = m ȳ_m / (m + s) and σ_b = σ / √(m + s).
   - A union bound over m of sub-Gaussian tails gives, with probability ≥ 1 − δ, for all m: ȳ_m ≥ f_b − σ ℓ_m / √m.
   - Hence UCB_b,t ≥ m f_b / (m + s) + σ(w_t − ℓ_m)/√(m + s), using √m / (m + s) ≤ 1/√(m + s).
   - Since m ≤ t, ℓ_m ≤ ℓ_t ≤ w_t, so UCB_b,t ≥ m f_b / (m + s) ≥ 0.
   - For m = 0, UCB_b = w_t√κ > 0.
3. *Lock-out.* So UCB_b,t > UCB_a,t for every t after the n-th pull of a. Arm a is pulled at most n times, and the
   regret is ≥ Δ(T − n). ∎

**When (★) holds.** Here L ≥ N_T = σ√(2 log(3T/δ)) (RCGPTheory uses δ/3) and w_T² = 2 log(K T² π² / (2δ)).
- **General σ, large T.** Squaring (★) and keeping the leading log T terms gives n² > 2(n + σ²/κ). So n ≥ 3
  suffices for all sufficiently large T whenever σ²/κ < 1.5, even with B = 0. This is an asymptotic statement only.
- **Every T, for the constants used here** (κ = 1, σ = 0.25, δ = 0.1, K = 2, B = 0, n = 3). Divide (★)² by σ²:
  - left side 9·2 log(30T) = 18 log T + 61.2;
  - right side (3 + σ²)·2 log(98.7 T²) = 12.25 log T + 28.1.
  - The left side is larger for every T ≥ 1, so three in-plateau corruptions give linear regret at every horizon.
- **n = 2 without B** satisfies (★) for T = 10² to 10¹² (`results/TC0_THEORY/lockout_condition.csv`). It first fails
  at T ≈ 10^14.5 (`extras.json`); asymptotically n² − 2n − 2σ² = −0.125 < 0.
- **n = 1 with the theory's B = gp_sup_bound = 2.86** holds up to T ≈ 10¹³⁶. Without B it fails already at T = 10.
  Example at T = 1000: L = 4.00, w_T = 6.07, max UCB_a = −2.29 < 0.
- When (★) fails, the lock-out ends at the first t with w_t σ_a > |μ_a| − (UCB_b slack). Arm a is then retried, and
  if the adversary has no corruptions left it recovers. The regret is then about Δ times the unlock time. That is
  sublinear in T, but the unlock time is exponential in (L/σ)².

**Numerical confirmation** (30 seeds each; `results/TC0_THEORY/lockout_summary.csv`):

| T | n | FC-RCGP-UCB[T_c=0] | same, upstream β | GP-UCB | FC-RCGP-UCB[T_c=n, ORACLE] (Ψ width) | PF-RCGP-UCB[C=n] (Theorem A) |
|---|---|---|---|---|---|---|
| 1000 | 0 | 3.85 | 4.48 | 3.75 | 3.85 | 3.72 |
| 1000 | 1 | **499.5** (arm a pulled 1×) | **499.5** | **499.5** | 238.6 | 46.2 |
| 1000 | 3 | **499.5** | **499.5** | **499.5** | 247.7 | 127.3 |
| 10⁴ | 0 | 5.35 | 6.15 | 4.80 | 5.35 | 4.07 |
| 10⁴ | 1 | **4999.5** | **4999.5** | **4999.5** | 2159.6 | 81.2 |
| 10⁴ | 3 | **4999.5** | **4999.5** | **4999.5** | 2429.0 | 370.4 |

The standard deviation of the T_c := 0 rows is 0: every seed locks out. The upstream schedule does not satisfy w_t ≥ ℓ_t for small t, so for it the lock-out is shown empirically, not by the proof. GP-UCB (Srinivas width, K = 2) satisfies w_t ≥ ℓ_t and treats y = −L exactly as RCGP does, so the proof covers it. The oracle-Ψ width avoids lock-out but
explores almost uniformly, with regret ≈ 0.22–0.25·T.

**Scope.**
- The corruption sits inside the plateau, where RCGP *is* a GP by design, so no fixed-plateau weight can detect it.
  This is exactly the A5 "unsolved regime".
- The counterexample needs the adversary to know which arm is optimal. That is allowed in a worst-case statement.
- It does not contradict RCGP-UCB's theorem, which uses the Ψ(T_c) width. It shows that dropping the T_c term
  (T_c := 0) loses the worst-case guarantee even for a constant number of corruptions.

## 3. Theorem A: a Ψ-free, magnitude-free bound for a known count

**Lemma 1 (confidence with corrupted pseudo-observations).** Let 𝒞_t be the corrupted rounds up to t. Write
ξ_j = ỹ_j − f(x_j) and z_j = min( |ξ_j|/√v_j , √κ·|ξ_j|/v_j ). Then with probability ≥ 1 − 2δ, simultaneously for
all t and x:

  |μ_t(x) − f(x)| ≤ ( B_k + √(log det A_t + 2 log(1/δ)) + Σ_{j∈𝒞_t} z_j ) · σ_t(x),

and z_j ≤ Z := (L + B + c + σ²/c)/σ for every corrupted observation, whatever its magnitude.

**Proof.**
1. *Decomposition.* Write ỹ_s = f(x_s) + ξ_s. Since Σ_s X_s X_sᵀ θ = (A_t − I)θ,

     μ_t(x) − f(x) = −φᵀA_t⁻¹θ + φᵀA_t⁻¹ S_t + Σ_{j∈𝒞_t} φᵀA_t⁻¹ X_j ξ_j/√v_j,

   with S_t = Σ_{s∉𝒞} X_s ξ_s/√v_s. On E_N every clean s is in the plateau, so ξ_s = ε_s and v_s = σ².
2. *Bias.* |φᵀA⁻¹θ| ≤ ‖φ‖_{A⁻¹}‖θ‖_{A⁻¹} ≤ σ_t(x)·B_k, since A ⪰ I.
3. *Noise.* Set η_s = ε_s/σ on clean rounds and η_j = 0 on corrupted rounds.
   - The X_s are predictable: x_s and the corruption decision use only F_{s−1} and the adversary's randomness.
   - Each η_s is conditionally 1-sub-Gaussian (0 is trivially so).
   - The self-normalised bound (Abbasi-Yadkori et al. 2011, Thm 1, regulariser I) gives, with probability ≥ 1 − δ,
     for all t: ‖S_t‖²_{A_t⁻¹} ≤ log det A_t + 2 log(1/δ). Hence |φᵀA⁻¹S| ≤ σ_t(x)·√(…).
   - S contains the clean terms only, but A_t contains every X, corrupted ones included. The theorem allows this,
     because the corrupted X_j enter with η_j = 0.
4. *Corruption.* |φᵀA⁻¹X_j| ξ_j/√v_j ≤ σ_t(x)·‖X_j‖_{A⁻¹}·|ξ_j|/√v_j, and ‖X_j‖²_{A⁻¹} ≤ ‖X_j‖²/(1 + ‖X_j‖²) < 1.
   - Alternatively, |φᵀA⁻¹φ_j| ≤ σ_t(x)√κ gives the bound σ_t(x)√κ|ξ_j|/v_j.
   - Take the minimum of the two.
5. *Magnitude-free bound on z_j.* Let r = y − g and |r| = L + e.
   - If e = 0: ỹ = y, so |ξ| ≤ L + B and v = σ².
   - If e > 0: |ξ| ≤ L + e + B + σ²/c, because 2e/(c² + e²) ≤ 1/c, and √v ≥ σ·max(1, e/c).
   - In both cases |ξ|/√v ≤ (L + B + σ²/c)/σ + e/(σ√(1 + e²/c²)) ≤ Z.
6. *Probability.* Union over E_N and the martingale event. ∎

**Remarks.**
- For e → ∞, √κ|ξ|/v ≈ √κ c²/(σ² e) → 0. This is the RCGP effect: far outliers are switched off.
- For in-plateau corruptions, z_j ≈ (L + B)/σ: RCGP gives no protection, which is exactly Theorem B.
- log det A_t ≤ log det(I + σ⁻² K_t) ≤ 2γ_t, because v_s ≥ σ².
- Coverage check (`results/TC0_THEORY/coverage_summary.csv`):
  - RBF kernel, 64 arms, f in the RKHS with known ‖f‖_k, T = 300, 30 seeds, C ∈ {1, 4, 16}.
  - Three corruption kinds: in-plateau, e = c, and e = 10⁶.
  - **0 violations in 81,000 steps**, for both Σz_j and Z·C_t.
  - Minimum slack 0.96 in units of σ_t, so the bound is tight up to about one standard deviation.
  - The far outliers (e = 10⁶) give Σz_j ≈ 0.

**Theorem A (PF-RCGP-UCB, known count).**
- Policy: x_t = argmax_x μ_{t−1}(x) + w_{t−1} σ_{t−1}(x), with w_t = B_k + √(log det A_t + 2 log(1/δ)) + Z·C, for a
  known C ≥ T_c.
- Claim: with probability ≥ 1 − 2δ,

  R_T ≤ 2 w_T √( 2κ T γ_T / log(1 + κ/σ²) ) + 2 B_k √κ · C.

**Proof.**
1. *Per-round regret.* On the event of Lemma 1, f(x*) ≤ UCB_t(x*) ≤ UCB_t(x_t), and f(x_t) ≥ LCB_t(x_t). Hence
   r_t ≤ 2w_{t−1}σ_{t−1}(x_t) ≤ 2w_T σ_{t−1}(x_t), since w_t is nondecreasing.
2. *Corrupted rounds.* Use r_t ≤ 2 sup|f| ≤ 2B_k√κ.
3. *Clean rounds.* Here σ²_{t−1}(x_t) = σ²‖X_t‖²_{A_{t−1}⁻¹}, and ‖X_t‖² ≤ κ/σ².
   - x ≤ (κ/σ²)/log(1 + κ/σ²)·log(1 + x) on [0, κ/σ²].
   - log det A_T = Σ_{all t} log(1 + ‖X_t‖²_{A_{t−1}⁻¹}) ≤ 2γ_T.
   - So Σ_clean σ²_{t−1}(x_t) ≤ 2κγ_T / log(1 + κ/σ²).
4. *Cauchy–Schwarz* over the at most T clean rounds finishes the proof. ∎

**Consequences.**
- *Order.* w_T = O(B_k + √γ_T + Z·C), so R_T = Õ((B_k + √γ_T + C(L+B)/σ)·√(Tγ_T)).
  - This is linear in C, with no Ψ(T_c) ≈ T_c κ/σ² factor.
  - It is sublinear iff C = o(√(T/γ_T)).
  - RCGP-UCB's width (√β′ + C_w√T_c)·Ψ(T_c) grows like T_c^{3/2}.
- *Numbers.*
  - K = 64 (RBF, lengthscale 0.2), σ = 0.25, T = 1000, theory constants: Z ≈ 37.8. Take B_k := B = 3.89 and
    γ_T ≤ 40.3 (greedy upper bound). The Theorem A width at C = 1 is then ≈ 50.9, versus 1136 for RCGP-UCB's Ψ
    width (`extras.json`, `constants.json`).
  - K = 2, same σ and T: Z ≈ 22.6, versus 956 for the Ψ width.
- *Price.* C must be known, as in RCGP-UCB with an oracle T_c. The Ψ-free result does **not** make T_c := 0 safe.
- *Novelty caveat.*
  - This is essentially the known-budget analysis of Bogunovic, Krause & Scarlett (2020, "Corruption-tolerant
    Gaussian process bandit optimization"). There the width carries the total corruption magnitude.
  - RCGP turns that magnitude budget into a count budget: each corruption contributes at most Z σ-units.
  - That conversion, and the heteroscedastic self-normalised step with adversary-chosen weights, is the only new
    piece. It is a modest lemma, not a headline result.
  - Novelty is not verified against the 2021–2026 literature.

## 4. Proposition C: what T_c := 0 actually guarantees

Apply Lemma 1 to a policy with width w_t^0 = B_k + √(log det A_t + 2 log(1/δ)) + s_t, where s_t ≥ 0 is any slack.
The "T_c := 0" rule is the case where s_t is whatever room the schedule happens to leave.

**Claim.** If the realised corruptions satisfy Σ_{j∈𝒞_t} z_j ≤ s_t for all t, then with probability ≥ 1 − 2δ

  R_T ≤ 2 w_T^0 √( 2κ T γ_T / log(1 + κ/σ²) ) + 2 B_k √κ · T_c.

The algorithm needs no knowledge of T_c. The last term remains, because the elliptical-potential step covers clean
rounds only, and it is linear in the realised count.

**How much slack T_c := 0 actually has.** In the K = 2 example, the theory width √β′_T exceeds the Lemma 1 width
without a corruption term by only s_T ≈ 0.20 at T = 1000 and ≈ 0.45 at T = 10⁴ (`extras.json`). So the theory
schedule tolerates a total effective influence Σz_j of well under one σ-unit. That is fine for far outliers, but a
single in-plateau corruption (z ≈ 20) or a corruption at e ≈ c (z ≈ 9) already exceeds it.

Since z_j ≤ √κ(L + B + e_j + σ²/c)/(σ²(1 + e_j²/c²)) ≈ √κc²/(σ²e_j) for e_j ≫ c:

- **Robust:** any number C of corruptions that land at distance e_j past the plateau, with
  Σ_j √κc²/(σ²e_j) ≲ s. For example, C corruptions each with e ≥ C√κc²/(σ²s).
  - The coverage runs show Σz ≈ 0 for e = 10⁶, consistent with A5: FC[0] has regret ≈ 22–25 up to A/σ = 10¹⁵.
- **Not robust:** in-plateau corruptions (z_j = (L + B)/σ, Theorem B), and corruptions just past the plateau
  (e ≈ c: z_j ≈ 8.6–9.4 per corruption in the coverage runs).
  - An adversary that knows L simply stays inside the plateau.

This is the precise version of the empirical statement "FC[0] dominates in A". It dominates because the A
adversaries mostly used magnitudes ≫ L, where z_j → 0.

## 5. Relation to earlier results in this repository

| Earlier finding | Explained by |
|---|---|
| A1/A5: FC[0] regret ≈ 22–25 vs MS-FRCGP{u} ≈ 97 at large A | Proposition C (z_j → 0 for e ≫ c) |
| A5: every method loses ≈ 25 per in-plateau corruption | Lemma 1 (z_j = (L + B)/σ in the plateau); Theorem B (worst case: linear) |
| A7 FAIL; Θ̃(T^{3/4}) penalty of layering | Ψ(T_c) ≈ T_c κ/σ² in the RCGP-UCB width; Theorem A removes Ψ but needs C |
| A3: no detector sees in-plateau corruptions | In the plateau, RCGP = GP pointwise, so (★) applies to every fixed-plateau method |

## 6. Assumptions, deviations, limitations

- **Frequentist RKHS setting** (Case 3). The theory width √β′_t in `RCGPTheory` is the Bayesian Srinivas width. It
  is used in Theorem B only through w_t ≥ ℓ_t.
- **Primary adversary only.** For a value-adaptive adversary (one that sees ε_t), step 3 of Lemma 1 fails.
- Theorem B is for K = 2, independent arms and a nonnegative f_b. It extends to any K with an isolated optimal arm.
  Correlated arms make lock-out easier to escape through neighbours; no claim is made for that case.
- **PF-RCGP-UCB in the runs uses the true ‖f‖_k as B_k.** This is a standard known-RKHS-norm assumption, labelled
  here as an oracle constant. Its C is the true n, an oracle count.
- The coverage runs use δ = 0.1. The noise event E_N held in 96.7–100 % of seeds. Violations would be allowed with
  probability ≤ 2δ; none occurred.
- **No upstream RCGP code was modified.** The new policy and checks live in the experiment script.

## 7. Next steps this suggests

1. **In-plateau robustness needs a different mechanism.** No fixed-plateau weight helps there. Options:
   - a data-driven plateau that shrinks as μ concentrates (L_t ≈ wσ_t + N, the A2 idea, but without the Ψ blow-up);
   - an elimination wrapper (Bogunovic-style fast/slow instances) that does not need C.
2. **Close the gap between Theorem A and the lower bound.** Known-C lower bounds are Ω(C) for magnitude-bounded
   corruption. Is Z·C·√(Tγ) improvable to an additive C-term (as elimination-style corrupted-bandit analyses achieve for magnitude budgets; exact reference to verify)?
3. **Unknown C.** Combine Theorem A with a doubling or "C-agnostic" wrapper. This is the honest form of what
   "T_c := 0 is robust" was hoping for.

## 8. Corrections log and reasoning history (kept for the reviewer)

**Corrections made to this document after the first push (commit e24cdae).** These were found by a full re-audit:

1. The Theorem A width at K = 64 was given as "≈ 44". That was a hand estimate that was never computed. The computed
   value is ≈ 50.9 (now in `extras.json`).
2. Proposition C wrongly dropped the +2B_k√κ·T_c term. Corrupted rounds are not covered by the elliptical-potential
   step, so the term stays.
3. "n ≥ 3 for every T" was stated for general σ, but it is only asymptotic in general. It is now proved for every T
   only for the constants used (explicit inequality in §2).
4. Missing information was added:
   - the horizons where the lock-out condition fails (n = 1 with B: 10¹³⁶; n = 2 without B: 10^14.5);
   - the fact that sub-threshold lock-outs are temporary;
   - the slack of the T_c := 0 width.
5. "Sublinear iff C = o(√(T/γ))" was compared with "T^{1/4} for RCGP-UCB" as if both were derived here. The T^{1/4}
   figure is the paper's own claim and is now attributed to the paper.
6. "0 failures" was reworded: the script does not count failures; it raises on any exception.

**Corrections made before the first push.** None of these affected any number in the pushed version:

- Seeds were built with Python `hash(kind)`, which is randomised per process. This was replaced by a fixed index
  before any result was produced.
- A citation "Bogunovic et al. 2022 (elimination)" could not be verified. It was replaced by "exact reference to
  verify".
- GP-UCB's lock-out had been labelled "empirical only". It is covered by the proof, since its width satisfies
  w_t ≥ ℓ_t.

**Reasoning history.**
- The first derivation (before writing anything) claimed that a *single* in-plateau corruption gives linear regret
  for every T.
- That holds only up to T ≈ 10¹³⁶ with B = 2.86, and fails at once with B = 0. The asymptotic analysis of (★) shows
  that a constant n ≥ 3 is what is needed. The statement was corrected accordingly.
- The value-adaptive adversary (one that sees ε_t) was considered and excluded. The decision of whether to corrupt
  would depend on ε_t, so η_s would no longer be conditionally mean-zero, and the self-normalised step would fail.
- No claim is made for it.
