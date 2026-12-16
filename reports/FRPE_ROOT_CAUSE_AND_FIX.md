# FRPE-RCGP: why it loses to FC[0], and what can be fixed

Date: 2026-12-16. This answers the owner's question: "reason down to the essence of the problem and see whether it
can be fixed".

Status of the content:
- All proofs are SELF_AUDITED_ONLY.
- All empirical numbers come from the files named in each section.
- Diagnostics used K = 32 rbf, r = 0.5 plateau-target, σ = 0.25, ‖f‖_k = 1.5, via
  `experiments/frpe_aux/diag.py` (moved into the repo on 2026-12-16). Its single-seed per-epoch tables are quoted
  below. All single-seed numbers in §1–§2 were re-run on 2026-12-16 and reproduced exactly: 8746, Δ = 1598.1 and
  319.6, 631, 3625, 9677; γ = 57.3 / 70.4; ψ = 0.0061 / 0.0049; L = 2.77 / 2.85; Z = 25.0 / 25.4.

## 1. Diagnosis: three separable causes

### Cause A: the corruption constant is measured in units of the plateau L, not the noise σ

- With the P-IMQ weighted mean, an in-plateau corruption of size ≈ L is treated as clean by the weights.
- Its influence on the aggregated pseudo-observation is up to (L+B)/n, normalised Z_rep ≈ √2(L+B)/σ ≈ 25.
- With L ≈ 2.8 and σ = 0.25, L/σ ≈ 11.
- The width term is Δ_h = Z·C_cap/√n_min. At C = 64:
  - Δ = 25·64/√1 = 1598 in epoch 0;
  - Δ ≈ 320 in epoch 11, at T = 10⁴.
- Consequence: no arm is ever eliminated (active set stays 32/32), and FRPE plays near-uniformly.
  - Regret 8746 at T = 10⁴, C = 64, single seed.
  - F10 mean over 10 seeds: 6751.

### Cause B: the repeat floor ψ = ln η/(2γ_T) is tiny, so early epochs are uncertifiable

- γ_T ≈ 57–70 for K = 32 rbf, so ψ ≈ 0.005, and n_min = ⌈ψ·l_h⌉ stays ≈ 1–25 until l_h ≈ 4000.
- **Information-theoretic fact.** With unbounded-magnitude count corruption, an arm with n ≤ 2C samples can be
  fully hijacked: C replaced values can move any location estimate anywhere.
  - The median can be moved to any order statistic.
  - P-IMQ is spared only because the corruption is in-plateau; its bound grows with L instead.
- So every epoch with n_min ≤ 2C_cap certifies nothing about the hit arm, and its pulls are pure loss.

### Cause C: phased elimination is structurally inefficient in the clean regime

- Even at C = 0 (width ≈ 7, no Δ), FRPE's clean regret is 631 vs ≈ 90 for GP-UCB and FC[0] (seed 0, T = 10⁴).
- The per-epoch table shows where it goes:
  - after epoch 7, 4–6 near-optimal arms (gaps 0.02–0.07) stay active;
  - they are played uniformly for l_h pulls each epoch;
  - epoch-local data are discarded each epoch.
- RGP-PE has the same structure and is even worse: 2865 clean at T = 10⁴ (F10).
- This is the price of the fixed, reward-independent design that the clean-noise concentration (P2) needs.
- It is **not specific to FRPE**: it holds for the phased-elimination class at these horizons.

### Why FC[0] "wins" anyway, and why that is not robustness

- FC[0] (RCGP-UCB with T_c := 0) adapts every round, so it is efficient whenever the attack does not target its
  weakness.
- The F-test adversary (plateau-target) only pushes top-decile queries to −r·L. FC[0] degrades from 179 clean to
  5371 at C = 64, T = 5·10⁴ (F10). That is serious, but it is not a lock-out.
- **F12 (new, PASS)** runs the Theorem-B lock-out attack from `reports/RCGP_TC0_ROBUSTNESS_THEORY.md`: K = 2,
  f = (1, 0.5), and the first n pulls of the optimal arm are replaced by y = −L, inside the plateau. Results:

| regret / T | n = 3, T = 1e3 | 1e4 | 5e4 | n = 8, T = 1e3 | 1e4 | 5e4 |
|---|---|---|---|---|---|---|
| FC[0] | 0.4995 | 0.5 | 0.5 | 0.4995 | 0.5 | 0.5 |
| GP-UCB | 0.4995 | 0.5 | 0.5 | 0.4995 | 0.5 | 0.5 |
| FRPE[C,KNOWN-CAP] | 0.124 | 0.0175 | **0.0048** | 0.124 | 0.0456 | **0.0091** |
| FRPE-Med[C,KNOWN-CAP] | 0.164 | 0.0199 | **0.0050** | 0.238 | 0.0409 | **0.0082** |

- FC[0] and GP-UCB are locked out: their regret is linear, 0.5·T.
- Both certified FRPE variants escape: their regret/T falls roughly as 1/T.
- **So the real trade-off is "efficient on average but breakable" (FC[0]) versus "certified but expensive"
  (FRPE).** The F1/F2 screens measured only the first half of that trade-off.
- F12 sits at n = 3 and 8 and 10 seeds. Its pass rule was frozen before the run.

## 2. Fixes, and what each achieved

### Fix 1 (Cause A): median aggregation with an exact order-statistics width (`frpe/median_variant.py`, FRPE-Med)

- Replacing c of n values moves the median by at most c ranks.
- Uniform spacings give U_(m+c) − U_(m) ~ Beta(c, n−c+1), exactly.
- The derivative of Φ⁻¹ increases with |u − ½|. Hence on the event |U_(m) − ½| ≤ τ:
  |med_c − ε_(m)| ≤ σ(Φ⁻¹(½+τ+sp_c) − Φ⁻¹(½+τ)).
- Normalised, the corruption term is ≈ 2c/√n when n ≫ c, against 25c/√n for P-IMQ.
- The bound holds **for any corruption values and any adversary timing, including value-adaptive**. The
  argument is deterministic given the uncorrupted noise tape.
- That also removes the D8 problem, at the median level.
- Noise part:
  - Beta(m, m) is 1/(4(2m+1))-sub-Gaussian [Marchal & Arbel 2017].
  - A clipped, odd transform with |g(v)| ≤ ℓ|v| keeps sub-Gaussianity, by the cosh comparison.
  - The design within an epoch is fixed, so the union bound runs over K arms × H epochs. No log-det term is needed.
- GP layer: Λ = diag(s_a²). The same operator-norm step as P3 applies.
- The worst allocation of C_cap over arms is found by an exact knapsack DP.
- The GP interval is intersected with the per-arm interval.

### Fix 2 (Cause B): a repeat floor tied to the cap

- Set n ≥ n_floor(C_cap): the smallest odd n with ½ + τ_n + sp_{C_cap,n} ≤ 0.9. It uses public constants only.
- Every design point is then certifiable in **every** epoch.
- Extra cost: ≤ |S_h|·n_floor per epoch, with n_floor ≈ 2C + O(√(C log)). The total is O(C·γ·log T), the same
  order as T1's corruption term, so the theorem's rate is unchanged.
- Measured effect (single seed, T = 5·10⁴):
  - C = 8: total regret 3625 for FRPE-Med, against 15680 for FRPE and 1911 for FC[0] (both 10-seed F10 means).
  - C = 64: 9677, against 27333 for FRPE and 5371 for FC[0].
- **2.8–4.3× better than FRPE, still 1.8–1.9× worse than FC[0]** (single seed vs 10-seed means).
- The 10-seed screen is F11, below.

### Fix 3 (Cause C): not fixed; it is structural

- After certification, FRPE-Med at C = 8 still spends ≈ 1900 regret over epochs 3–13 on 4–7 near-optimal arms.
- That alone is roughly FC[0]'s whole regret.
- Options, none implemented:
  - (a) **Per-arm cumulative medians across epochs.** Valid via the "noise tape" argument: each arm's samples are
    a prefix of its own i.i.d. tape, with a union over n ≤ T. These could be intersected with the epoch-local GP
    interval. Gain is likely moderate, because the uniform play over near-optimal arms remains.
  - (b) **Gap-proportional sampling inside the epoch, BARBAR-style** (Gupta et al. 2019). It needs a new
    analysis: the design then depends on the previous epoch's estimates, which is fine because those are fixed
    within the epoch.
  - (c) **A hybrid "FC[0] with a certified safety net"**: run FC[0]; every 2^k rounds, run a certification epoch;
    restrict FC[0] to the certified active set. Expected to get most of FC[0]'s average-case efficiency and
    FRPE's lock-out immunity. **This is the most promising practical direction (D11).**

## 3. Bottom line

1. **The essence.**
   - The theory-constant FRPE fails for two fixable reasons:
     - (A) a robustness constant expressed in plateau units;
     - (B) uncertifiable early epochs.
   - It also has one structural reason: (C), phased elimination wastes pulls on near-optimal arms.
   - None of these is a bug or a false theorem: coverage held in 100% of KNOWN-CAP cells in F1–F10.
2. **What can be fixed.**
   - (A) and (B) are fixed by FRPE-Med plus the cap-tied repeat floor: 1.3–3.2× lower regret than FRPE in
     corrupted cells and 1.2–1.4× in clean cells (F11, 10 seeds), and valid for value-adaptive adversaries too.
   - (C) is not fixed. It needs a hybrid or BARBAR-style design (D11, D12 in `FRPE_NEXT_DIRECTIONS.md`).
3. **What FRPE buys.**
   - Immunity to the lock-out attack that provably breaks FC[0] and GP-UCB (F12: 0.5·T vs ≈ 0.005·T).
   - The fair headline is not "FRPE beats FC[0]" but "FC[0] is not robust; certified robustness costs about
     2.0–4.5× average-case regret in corrupted cells and 8.8–9.6× in clean cells at T ≤ 5·10⁴ (F11), against
     non-worst-case adversaries".

## 4. F11: 10-seed screen of FRPE-Med (240 runs, same cells and seeds as F10)

Mean cumulative regret, K = 32 rbf, r = 0.5 plateau-target:

| policy | T=1e4 C=0 | C=8 | C=64 | T=5e4 C=0 | C=8 | C=64 |
|---|---|---|---|---|---|---|
| FC[0] | 93 | 777 | 1146 | 179 | 1911 | 5371 |
| GP-UCB | 90 | 896 | 1173 | 168 | 3222 | 5490 |
| FRPE[C,KNOWN-CAP] (F10) | 1099 | 6640 | 6751 | 2179 | 15680 | 27333 |
| **FRPE-Med[KNOWN-CAP]** | 893 | 2743 | 5158 | 1572 | 4843 | 10708 |
| RGP-PE[C,practical] (F10) | 2865 | 3372 | 5625 | 12049 | 15413 | 25674 |

- FRPE-Med keeps **coverage 1.0 in every cell**. It cuts FRPE's regret by 1.3–3.2× in corrupted cells (2.4–3.2× in 3 of 4 cells; only 1.3× at T = 1e4, C = 64) and by 1.2–1.4× in clean cells and beats
  RGP-PE everywhere.
- Paired ratio FRPE-Med / FC[0]: 3.5 and 4.5 at T = 1e4; 2.5 and **2.0** at T = 5e4 (C = 8, 64). All CIs are > 1,
  so this is a FAIL under the frozen F1 rule.
- **The ratio is falling with T.** Under the attack, FC[0] grows almost linearly (×4.7 for ×5 in T at C = 64);
  FRPE-Med grows ×2.1.
- Extrapolating the ratio as ∝ T^{-1/2} predicts a crossover near T ≈ 2·10⁵. That prediction was then tested
  in **F13** (T = 2·10⁵, 5·10⁵; §6): confirmed at 5e5, borderline at 2e5.
- ψ×8 changes nothing: the cap-tied floor dominates the repeats.

## 5. Theory that explains the certification cost (D5, `FRPE_D2_D5_THEORY.md`, SELF_AUDITED_ONLY)

- Under count-C corruption, any algorithm, deterministic or randomised, satisfies
  R_T ≥ (C/8)·sup_ε ε·M(ε). For K independent arms this is Ω(K·C·B).
- The adversary just silences every query of the true bump, staying inside the plateau.
- So the "certification price" FRPE-Med pays early (≈ |S|·2C pulls of possibly bad arms) is **unavoidable in the
  worst case**, up to log factors.
- FC[0] avoids it on the F-test adversary only because that adversary is not worst-case. On the worst-case
  (lock-out) adversary, FC[0] pays linear regret (F12).
- D2 also shows two things:
  - adaptivity to an unknown C is impossible when the adversary sees x_t;
  - charging only the true C_h, instead of C_cap, is impossible as well.
- So FRPE's need for a known cap is not a weakness of this algorithm. It is a property of the model.

## 6. F13: crossover test (90 runs, 10 seeds; prediction frozen before the run from the F10/F11 trend)

| policy | T=2e5 C=8 | T=2e5 C=64 | T=5e5 C=64 |
|---|---|---|---|
| FC[0] | 3648 | 20930 | 52566 |
| GP-UCB | 6725 | 20611 | 51242 |
| **FRPE-Med[KNOWN-CAP]** | 6264 | **15221** | **16510** |

Paired ratio FRPE-Med / FC[0], with 95% CI:

| T | C | ratio | 95% CI | outcome |
|---|---|---|---|---|
| 2e5 | 64 | 0.73 | [0.52, 1.04] | borderline: CI just touches 1 |
| 5e5 | 64 | **0.31** | **[0.23, 0.46]** | **FRPE-Med 3.2× better** |
| 2e5 | 8 | 1.72 | [0.86, 4.99] | no crossover yet |

- Coverage was 1.0 in every cell.
- FRPE-Med's regret is nearly flat from 2e5 to 5e5 (15221 → 16510): it has finished certifying and eliminating.
  FC[0] and GP-UCB keep growing linearly (≈ 0.105 per round).
- **Status: PARTIAL.** The predicted crossover is confirmed at T = 5·10⁵ and borderline at 2·10⁵.
- It is the first cell in this whole programme where a certified method beats FC[0] on the standard F-test
  adversary.

## 7. Updated bottom line (2026-12-16)

**(A) and (B) are fixed** by FRPE-Med plus the cap-tied repeat floor:
- 1.3–3.2× lower regret than FRPE in corrupted cells, and 1.2–1.4× in clean cells;
- valid for value-adaptive adversaries;
- coverage 1.0 everywhere.

**Against FC[0]:**
- FRPE-Med loses at T ≤ 5·10⁴: 2–4.5×, because of the certification price and cause C.
- It ties around T ≈ 2·10⁵ at C = 64.
- It **wins 3.2× at T = 5·10⁵**.

**Against the lock-out attack:**
- FRPE-Med wins at every T (F12).
- FC[0] and GP-UCB have linear regret there.

**What is still open:**
- Cause C, the uniform play inside phased elimination, is still unfixed.
- The D11 hybrid was screened afterwards in F14 and F15, and F12 was re-run with it (§8).


## 8. D11 hybrid: FC[0] restricted to an FRPE-Med certified active set (F14, F15, F12; 10 seeds; EXPLORATORY)

Paired ratio hybrid / FC[0], with 95% bootstrap CI, on the F10/F11 cells:

| variant | T=1e4 C=0 | C=8 | C=64 | T=5e4 C=0 | C=8 | C=64 |
|---|---|---|---|---|---|---|
| ρ = 0.25 | 5.62 | 2.27 | 2.25 | 5.27 | 1.76 | 1.28 |
| ρ = 0.1 | 3.34 | 1.31 [0.86, 2.15] | 1.19 [0.91, 1.58] | 4.39 | 1.28 [0.82, 2.65] | 0.94 [0.65, 1.36] |
| **ρ_t = min(0.25, 5/√t)** | 3.17 | 1.27 [0.82, 2.12] | 1.20 [0.89, 1.65] | 3.21 | **0.97** [0.61, 2.07] | **0.78** [0.50, 1.11] |

Lock-out (F12), regret / T at T = 1e3 / 1e4 / 5e4:

| variant | n = 3 | n = 8 |
|---|---|---|
| ρ_t = min(0.25, 5/√t) | 0.087 / 0.018 / 0.0051 | 0.154 / 0.032 / 0.0104 |
| ρ = 0.1 | 0.4995 / 0.0265 / 0.0063 | 0.4995 / 0.0533 / 0.0141 |
| FC[0], GP-UCB | 0.5 / 0.5 / 0.5 | 0.5 / 0.5 / 0.5 |

What this shows:
- **The decaying-share hybrid is the best compromise found.** In corrupted cells at T = 5·10⁴ it is as good as
  FC[0] on average (0.78–0.97×; CIs include 1). It escapes the lock-out at every horizon tested.
- **The remaining cost is the clean-regime premium of about 3.2×.** This is the price of certification rounds
  when nothing is corrupted.
- D5 says some certification price is unavoidable against a worst-case count-C adversary. Whether it must be paid
  when the world is actually clean is open: see D15 in `FRPE_NEXT_DIRECTIONS.md`.

## 9. D15: triggered certification (`hybrid.py`, `rho_c_alarm`) — 3-seed sanity screen, T = 1e4

The hybrid certifies at a low share ρ_t = min(0.25, rc/√t). It switches, stickily, to ra/√t as soon as a
completed certifier epoch's valid intervals [LCB, UCB] exclude FC[0]'s posterior mean on some certified arm.

Why this keeps validity:
- Only the *timing* of the certifier's predeclared queries changes.
- Their order and their data are untouched, so the certifier's guarantee is unchanged.
- In a clean world, disagreement is rare because FC[0]'s mean is accurate, so the premium stays low.

Results (3 seeds, sanity only; the confirmation is F16). Re-run on 2026-12-16 with `experiments/frpe_aux/q15.py`;
all hybrid numbers reproduced exactly; output saved in `results/FRPE/D15_sanity_3seeds.txt`:

| variant | K=32 clean | C=8 | C=64 | lock-out n=0 (regret/T) | lock-out n=8 (regret/T) |
|---|---|---|---|---|---|
| FC[0] (F10, 10 seeds) | 93 | 777 | 1146 | 0.0005 | 0.5 |
| hybrid rc = 5 (no trigger) | 294 | 1111 | 1663 | 0.002 | 0.032 |
| **hybrid rc = 1, ra = 5 (D15)** | **181** | **780** | 1315 | 0.002 | 0.060 |
| hybrid rc = 0.5, ra = 5 | 144 | 823 | 1525 | 0.002 | 0.178 |

- With rc = 1 and ra = 5, the clean premium falls from ≈ 3.2× to ≈ 1.9×.
- Corrupted cells stay ≈ FC[0], and the lock-out is still escaped, though more slowly (0.06 at T = 1e4).
- Lowering rc further trades lock-out speed for clean efficiency.
- This variant enters the F16 confirmation.

### 9b. D15 on the F12 lock-out (720 runs, 10 seeds): PASS

| hybrid rc = 1, ra = 5, regret/T | T = 1e3 | T = 1e4 | T = 5e4 |
|---|---|---|---|
| n = 0 | 0.0126 | 0.0023 | 0.0004 |
| n = 3 | 0.0714 | 0.0118 | 0.0035 |
| n = 8 | **0.4694** | 0.0609 | 0.0117 |

- At T = 1e3 with n = 8, D15 is still locked out. The certifier's initial share rc/√t is too small to finish an
  epoch in time.
- It escapes for T ≥ 1e4. FC[0] and GP-UCB stay at 0.5 at every T.

## 10. F16: 30-seed confirmation (1440 runs, Kaggle 6 shards + 1 local; hypothesis frozen before the run)

Paired bootstrap ratio vs FC[0] (2000 resamples; 95% CI). Full table: `results/FRPE/F16/paired_ratios.csv`.

| kernel | T | C | FRPE-Med | D15 (rc=1, ra=5) | hybrid rc=5 |
|---|---|---|---|---|---|
| rbf | 5e4 | 0 | 10.23 [8.95, 11.69] | 2.31 [2.07, 2.59] | 3.79 [3.27, 4.43] |
| rbf | 5e4 | 8 | 1.71 [0.97, 3.78] | 0.76 [0.41, 1.21] | 0.69 [0.40, 1.34] |
| rbf | 5e4 | 64 | 1.72 [1.37, 2.21] | 0.92 [0.73, 1.09] | 0.79 [0.60, 0.99] |
| rbf | 2e5 | 8 | 0.92 [0.43, 3.13] | 0.95 [0.32, **2.84**] | 0.39 [0.19, 1.30] |
| rbf | 2e5 | 64 | 0.65 [0.49, 0.84] | 0.75 [0.53, 0.99] | 0.66 [0.45, 0.93] |
| rbf | 5e5 | 64 | **0.27 [0.20, 0.38]** | 0.75 [0.53, 1.04] | 0.40 [0.26, 0.57] |
| matern32 | 5e4 | 0 | 4.72 [4.19, 5.24] | 1.65 [1.50, 1.84] | 2.43 [2.13, 2.75] |
| matern32 | 5e4 | 8 | 1.12 [0.84, 1.52] | 0.74 [0.53, 0.98] | 0.47 [0.32, 0.66] |
| matern32 | 5e4 | 64 | 2.39 [1.88, 3.06] | 0.90 [0.68, 1.06] | 0.80 [0.58, 1.02] |
| matern32 | 2e5 | 8 | 0.33 [0.24, 0.48] | 0.58 [0.38, 0.80] | 0.19 [0.13, 0.27] |
| matern32 | 2e5 | 64 | 0.90 [0.67, 1.21] | 0.78 [0.58, 0.97] | 0.63 [0.42, 0.86] |
| matern32 | 5e5 | 64 | **0.38 [0.28, 0.52]** | 0.73 [0.52, 0.93] | 0.38 [0.24, 0.55] |

FRPE-Med coverage was 1.0 in every cell.

Verdict: **PARTIAL.**
- **H1 PASS.** FRPE-Med beats FC[0] at T = 5e5, C = 64 on both kernel families, by 2.6–3.7×. With 30 seeds, the
  F13 crossover is now confirmed.
- **H2: frozen rule not met → WEAK-NEG on the graded scale (OPERATING_RULES §6)**, on two counts:
  - In rbf T = 2e5, C = 8, the CI upper bound is 2.84 > 1.5. The FC[0] baseline is very spread there.
  - The rbf clean ratio is 2.31 > 2. The Matérn clean ratio of 1.65 does pass.
- Unplanned observation, not a frozen hypothesis: the constant-schedule hybrid with rc = 5 beats D15 in *every*
  corrupted cell, at 0.19–0.80× FC[0], with the CI below 1 in 7 of 10 corrupted cells (re-counted by script; an
  earlier version said 8).
  - D15's slow initial share costs it at long T: its certifier shrinks the active set too slowly.
  - Trade-off: clean cost 2.4–3.8× for rc = 5 vs 1.65–2.3× for D15.
- The automatic "FAIL" label was overridden: the script applied the F1 rule, which needs clean cells.

Updated bottom line:
- At T = 5e5 with C = 64, FRPE-Med is the best method tested on rbf (0.27), tied with the rc = 5 hybrid on Matérn
  (0.38 vs 0.38). At T = 2e5 it is not uniformly best: Matérn C = 64 gives FRPE-Med 0.90 vs hybrid 0.63. (An
  earlier version said "best at T ≥ 2e5", which was too broad.)
- A certified hybrid with rc = 5 is the best all-round choice when corruption is present, **by mean**. In rbf
  C = 8 cells its advantage does not hold seed by seed (§12).
- No method matches FC[0] in a clean world: D5's certification price is real.

## 11. Batch 3, part 1: F20 (D21) and the alarm diagnostic (2026-12-16)

F20: full-horizon certifier budget (cf = 1), rbf, 10 seeds, paired with F16 seeds 0–9.

| T | C | rc = 5, cf vs no-cf | rc = 5, cf vs FC[0] | D15, cf vs no-cf | D15, cf vs FC[0] |
|---|---|---|---|---|---|
| 5e4 | 0 | 1.03 [1.01, 1.06] | 3.32 | 1.03 | 2.12 |
| 5e4 | 8 | 1.05 [1.03, 1.08] | 1.01 | 1.00 | 0.81 |
| 5e4 | 64 | 1.14 [0.96, 1.36] | 0.89 | 1.00 | 0.91 |
| 2e5 | 8 | 1.04 [1.03, 1.05] | 0.71 | 1.00 | 1.13 |

Verdict: **WEAK-NEG (no gain)**. A full-horizon budget does not help; the single-seed audit check did not
generalise.

**Diagnostic finding (important).** In the hybrids, the certifier barely eliminates anything:
- its final active set is 4–32 of 32 arms, after at most 10 certifier epochs;
- the D15 alarm fired in **0 of 40** F20 runs, and in 0–14% of the F17 local-shard runs (only at C = 64). On the full F17 (all 7 shards, 400 runs) the rate is 0% at C ≤ 8 and 0–30% at C = 64; the 0–14% figure was from partial data.

So D15 ≈ a plain rc = 1 hybrid, and its "clean premium reduction" is simply a smaller certification share.

Consequence (new hypothesis H-FX). The hybrid's gains in corrupted cells probably come from the certifier's
**forced, predeclared exploration data being fed to FC[0]**, which breaks FC[0]'s lock-in. They probably do not
come from certified restriction of the action set.
- If true, the certificate is a by-product; the mechanism is structured forced exploration.
- This must be tested with a control (D24) before any claim about the hybrid.

## 12. Batch 3 results: F17, F18, F19 (2026-12-16; Kaggle 6 shards + 1 local; 640 runs)

Script: `experiments/frpe_aux/b3eval.py`. Output: `results/FRPE/batch3_paired_ratios.csv`.
Per-seed view: `experiments/frpe_aux/median_check.py`, output `results/FRPE/per_seed_view.csv`.

**F17 (D17 rc/ra sweep + D18 donation; rbf, 10 seeds, paired with F16 seeds 0–9): WEAK-NEG.**
The frozen rule is not met.

| variant | clean 5e4 | 5e4 C=8 | 5e4 C=64 | 2e5 C=8 | 5e5 C=64 | alarm rate at C=64 |
|---|---|---|---|---|---|---|
| rc=1, ra=5 (D15) | 2.07 | 0.81 | 0.91 | 1.13 | 0.65 [0.44, 0.97] | 0 (5e4), 0.3 (5e5) |
| rc=1, ra=10 | 2.06 | 0.81 | 0.91 | 1.13 | 0.64 | same |
| rc=2, ra=5 | 2.52 | 1.01 | 0.83 | 0.79 | 0.52 | 0.2 |
| rc=3, ra=5 | 2.81 | 0.92 | 0.80 | 0.72 | 0.46 | 0.3 |
| rc=3, ra=10 | 2.81 | 0.92 | 0.88 | 0.72 | 0.43 | 0.3 |
| rc=5, dn=4 (also cf=1, see below) | 3.49 | 1.01 | 0.89 | 0.71 | **0.33 [0.23, 0.50]** | n/a (no alarm in this variant) |

- No variant has clean ≤ 2 together with every corrupted CI upper ≤ 1.0.
- At T = 5e5, C = 64, every variant beats FC[0] with CI < 1.
- Larger rc trades clean cost for long-horizon gain.
- **The diagnostic part of D17 is confirmed.** The alarm fires in 0% of runs at C ≤ 8 and in 0–30% at C = 64 (0% at T = 5e4 for rc = 1).
- Two of the 8 variants are not in the table (rc=2, ra=10; rc=1, ra=5, dn=4). They are in `results/FRPE/batch3_paired_ratios.csv`.
- **Correction (round 5).** In `hybrid.py`, setting dn also builds the certifier with budget T, the same as cf = 1. A dn = 4 row is therefore "cf = 1 + donation", not "no dn + donation". An earlier version said the dn rows were "practically the no-dn rows"; that was wrong.
  - Donation itself fired only for rc = 5, dn = 4, in 2 of 10 clean seeds (t = 46017).
  - In those seeds it hurt: regret 582 and 610 vs 496 and 402 with cf = 1 alone.
  - rc = 5, dn = 4 vs plain rc = 5 (F16 seeds 0–9): 1.04–1.14 at T ≤ 2e5 and 0.94 at 5e5, C = 64. This is the same cf effect that F20 measured.
  - So the 0.33 at 5e5 credits about 6% to cf; plain rc = 5 on these seeds gives about 0.35.

**F18 (D19, 60 seeds at rbf T = 2e5, C = 8): WEAK-NEG.** D15 / FC[0] = 0.92 [0.50, 1.63]; CI upper 1.63 > 1.5.

**F19 (D20, d = 2, K = 64 rbf, 10 seeds; EXPLORATORY): PASS.**
- The rc = 5 hybrid beats FC[0] in all 4 corrupted cells: 0.18–0.44, CI < 1.
- It also wins by median (0.29–0.54) and by P(better) = 0.7–0.8.
- FRPE-Med coverage is 1.0. FRPE-Med alone loses at 5e4 (1.5–1.8×) and is 0.51–0.95 at 2e5.

### Important caveat found in this round: ratio of means vs per-seed view

In the rbf, C = 8 cells FC[0]'s regret is extremely heavy-tailed (coefficient of variation 1.8–2.7). A few
catastrophic seeds dominate its mean. There, the ratio-of-means advantage of the certified policies does **not**
hold seed by seed:

| cell | policy | ratio of means | median per-seed ratio | P(policy < FC[0]) |
|---|---|---|---|---|
| rbf 5e4 C=8 (F16) | hybrid rc=5 | 0.68 | 3.10 | 0.40 |
| rbf 2e5 C=8 (F16) | hybrid rc=5 | 0.39 | 3.03 | 0.33 |
| rbf 2e5 C=8 (F18, 60 seeds) | hybrid rc=5 | 0.41 | 2.99 | 0.30 |
| rbf 2e5 C=8 (F18, 60 seeds) | FRPE-Med | 1.02 | 7.34 | 0.18 |
| rbf 5e5 C=64 (F16) | FRPE-Med | 0.27 | 0.33 | 0.90 |
| Matérn 5e5 C=64 (F16) | FRPE-Med | 0.38 | 0.43 | 0.80 |
| Matérn 2e5 C=8 (F16) | hybrid rc=5 | 0.19 | 0.19 | 0.97 |

Interpretation:
- **F16-H1, FRPE-Med at T = 5e5 and C = 64, holds by every measure.**
- The per-seed view, recomputed from F16 30 seeds in round 5, separates the hybrid's mean gains into three groups.
  - **Seed-wise wins:** Matérn C = 8 (median 0.19–0.56), T = 5e5 C = 64 (median 0.38–0.42), and d = 2 (F19, median 0.29–0.54).
  - **Not seed-wise:** at C = 64, T ≤ 2e5 (Matérn 5e4 and 2e5, rbf 5e4 and 2e5), the mean ratio is 0.63–0.80 but the median is 0.92–1.07 and P(better) is 0.20–0.50. These are coin flips seed by seed.
  - **D15 (rc = 1, ra = 5):** its corrupted-cell mean gains are almost never seed-wise. The median is 0.97–2.14 and P(better) is 0.10–0.63. Only Matérn 2e5 C = 8 has a median below 1 (0.97).

An earlier version said "the hybrid's gains in Matérn cells and in all C = 64 cells at long T hold seed by seed". That was too broad.
- In rbf at small C, the hybrid (and FRPE-Med) are **tail-risk insurance**. In typical seeds they are about 2–3×
  (hybrid) or about 7× (FRPE-Med) worse than FC[0]. They win on average because they avoid FC[0]'s rare
  catastrophic runs.
- That is a legitimate robustness property, but earlier statements such as "hybrid rc = 5 best in every corrupted
  cell, 0.19–0.80×" must be read as means only.
- Future frozen rules report mean, median and P(better) together (D26).
