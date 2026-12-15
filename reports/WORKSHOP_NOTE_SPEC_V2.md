# The Robust Surrogate Does the Work: Negative Results for Budget-Free Layering, Robust Prior Selection and Gibbs Trajectory Stability in Corrupted GP Bandits

> **Superseded** by the merged paper `reports/WORKSHOP_PAPER_MERGED.md` (2026-12-15). Kept as a source note.


*Workshop note (mostly negative results). Draft v1, 2026-12-15. Spec: `handoff_v2/` (Research Execution Spec v1).
Every number below can be traced to `results/<TEST>/` (raw_results.csv, aggregate_results.json, test_report.md) in
this repository, branch `claude/dazzling-hawking-e8usvk`.*

**Status label.** None of the three theory gates (Wave 0) passed. Every experiment is **EXPLORATORY** and was run at
the owner's explicit request. Nothing here is a paper-level positive claim. The note reports what did not work,
why, and the few clean theoretical facts established along the way.

---

## Abstract

We study GP bandits under **frequency-constrained adversarial corruption**: at most T_c rounds are corrupted, with
arbitrary magnitude. The strong baseline is RCGP-UCB, a UCB rule on a robust-conjugate GP posterior with P-IMQ
weights. We pre-registered three natural add-ons to it and tested each with frozen pass rules, paired
common-random-number (CRN) seeds and bootstrap CIs:

- **(A) Budget-free layering.** MS-FRCGP removes the need to know T_c by running Fast-Slow-style multi-layer
  elimination with RCGP layers.
- **(B) Robust prior selection.** DPD-HP-RCGP-TS uses exponential weights over a prior bank, with the bounded
  density-power-divergence (DPD) score in place of the log score.
- **(C) Trajectory stability.** Gibbs-RCGP is a softmax (Gibbs) policy over the robust acquisition. It is meant to
  limit how far one corruption can push the whole query trajectory.

All three fail in the same way: **the robust surrogate alone accounts for essentially all of the gain.** Concretely,
the gain comes from FC-RCGP-UCB run with T_c := 0, which needs no budget and no layers, priors or randomisation:

1. **(A)** FC[0] reaches regret ≈ 22–25 under corruption, where GP-UCB reaches 126–212. Every layered variant
   is worse: MS-FRCGP ≈ 198–204 (near-linear) and MS-FRCGP{u} ≈ 97.
   - We show that the layered bound closes only with a **Θ̃(T^{3/4}) clean-regime penalty**, caused entirely by the
     variance-proxy factor Ψ(m).
   - The plateau count used to estimate T_c is not an estimator: it misses every in-plateau corruption and gives
     up to 124 false positives per run.
2. **(B)** DPD weights are 0.11–0.36× the regret of HP-GP-TS. But ablation shows that the **RCGP surrogate
   explains most of it** (0.18–0.33× with the same score). A plain clipped log score beats DPD (25.4 vs 27.1).
   - The bounded score is bounded but not small. A hyperprior-targeting adversary spends each corruption at the
     bound, and DPD then loses to the log score (up to 1.53×).
   - DPD never beats the best fixed robust prior in hindsight (1.1–1.76×), and the gap grows with bank size.
3. **(C)** We prove a sharp softmax TV lemma (osc/4, a factor-2 improvement on the spec's constant).
   - We show that the spec's per-step trajectory theorem is **false**: a Markov counterexample gives LHS 8.998
     against RHS 1. The corrected coupling bound is vacuous (≈ 0.95·G·T).
   - The FC-RCGP single-observation influence is magnitude-free but **does not decay** in time.
   - Empirically, Gibbs randomisation lowers sensitivity only by paying clean regret. Where a reduction appears on a
     continuous problem, the **deterministic** RCGP-UCB achieves the same reduction (−3.49 vs −3.46 support visits
     per corruption).
   - The "trajectory-shift amplification" reported for GP-UCB in our earlier phase **does not replicate** at
     T = 512: its sign is not reproducible. A persistent, growing corruption effect appears only for randomised
     GP-TS (+23 → +45 regret).

We release the harness, the frozen configs and all raw rows (63,214 runs in total).

---

## 1. Setting

- **Objective and noise.** f is on a finite domain of K arms. K = 32–128 for the exact engine; for the continuous
  "M1 bump" family in C3/C7 the candidate set has up to 2112 points. Noise is Gaussian with σ = 0.25.
- **Horizon.** T = 128–1024.
- **Corruption models** (spec): FREQ (≤ T_c corrupted rounds, any magnitude A), ADD (Σ|c_t| ≤ C) and REP
  (replace y by f_0 + ε).
- **Adversaries:**
  - *oblivious*;
  - *query-adaptive* (sees x_t);
  - *value-adaptive* (also sees ε_t);
  - *distribution-aware* (ADD);
  - *prior attack* (B4: knows the hyperposterior weights and predictive laws).
- **Engine.** Exact float64 Cholesky GP/RCGP posteriors. The RCGP posterior matches upstream RobustConjugateGP
  (EZZERG/RCGP@68bd978) to 3.8·10⁻⁹ in the mean and 3·10⁻¹⁴ in the variance. FC[0] ≡ GP-UCB[β′(δ/3)] is
  bit-identical in all clean in-plateau runs.
- **Pairing.** Clean and corrupted runs share the noise and policy random streams (explicit CRN). A random policy is
  used as the pairing check: its trajectory-shift term must be exactly 0, and it is, in every run.
- **Statistics.** Paired bootstrap 95% CIs, Holm correction where several variants are compared, 20–30 seeds per
  cell. Pass rules were frozen in each test's config before it ran. The exceptions are disclosed in §7.
- **ORACLE rows** are labelled as such: the true-prior TS, the best fixed prior in hindsight, and FC[oracle] with
  known T_c.

## 2. Branch A — budget-free RCGP-BO by layering

**Idea.** RCGP-UCB's theory needs T_c inside β_t and the width factor Ψ(T_c). Fast-Slow Algorithm 3 removes the
need to know the budget by sampling layer ℓ with probability 2^{-ℓ}, each layer assuming budget m_ℓ = 2^ℓ, with
nested elimination sets. MS-FRCGP uses FC-RCGP layers.

### 2.1 Theory (Wave 0)

- **Exact constants are vacuous at practical T.** For K = 64, σ = 0.25, T = 128 and δ = 0.1, the width factor
  √β·Ψ(T_c) is 5.96 at T_c = 0, 1075 at T_c = 1 and 8006 at T_c = 4.
  - The range of f is ≈ 8, so no arm can ever be eliminated for T ≤ 10⁶.
  - Every layer has width W ≥ 1.07·10³.
- **The bound closes, but with a polynomial clean penalty.**

  R_T ≤ Õ(W(2T_c)√(T T_c γ_T)) + Σ_ℓ min{2B n_ℓ, c W(m_ℓ)√(n_ℓ γ_T)},  with W(m) = (√β′ + C_w√m)Ψ(m).

  Since Ψ(m) ≍ m κ/σ², we have W(m) ≍ m^{3/2}, and the sum over layers is **Θ̃(T^{3/4}) even when T_c = 0**.
  - The penalty comes entirely from Ψ.
  - A Ψ-free robust confidence bound would make the overhead polylogarithmic.
- **A design subtlety.** Fast-Slow's constant per-layer budget (D2) is not robust when the adversary sees x_t. It can
  infer the sampled layer from x_t and spend all corruptions on layer 1. Each layer's β must therefore carry m_ℓ
  (D1).
- **An ambiguity in Algorithm 3.** Read literally, Alg. 3 lets a layer's own update resurrect points that a higher
  layer eliminated, contradicting the paper's stated invariant. We implement the intersected update; the literal
  one is kept as an ablation.

### 2.2 Experiments (A0–A9; 15,064 runs)

| Method (FREQ, A = 100σ, query-adaptive, T = 128) | Cumulative regret |
|---|---|
| FC{u}[0] (T_c := 0, upstream practical β) | ≈ 22–24 |
| FC[0] (T_c := 0, theory β) | ≈ 25 |
| GP-UCB | 126–146 (A1); 36–145 across A6 cells |
| MS-FRCGP{u} (layered, practical β) | ≈ 97–100 |
| RGP-PE[oracle C] | ≈ 177–207 |
| FC[oracle T_c] | ≈ 197–199 (theory width vacuous) |
| MS-FRCGP (layered, theory β) | ≈ 198–204 (near-linear) |

- **A0 (Fast-Slow Alg. 3 port).** All invariants hold. Regret is flat in C_add (≈ 132), but GP-UCB is better at every
  budget tested: 22.7 → 41.5 for C_add = 0 … 5. Robustness is bought with ≈ 5.8× clean regret.
- **A1/A2/A5/A6.** Coverage is 100% because the bands are enormous. A5's pre-registered "MS-FRCGP within 1.10× of
  FC[oracle]" therefore PASSES vacuously: both are near-linear.
  - At A = 10σ = 2.5, which is below the plateau L_T = 4.90, corruptions are not down-weighted. Every method then
    loses ≈ 25 regret per corruption.
- **A3 (plateau count as a T_c estimator).**
  - The theory plateau has 0 false positives but misses every corruption with A ≤ 10σ (count error −4 at T_c = 4).
  - The practical (App. I) plateau also misses small corruptions, and gives up to 124 false positives per run at
    A = 10⁴σ, because corrupted values drag its data-dependent centre.
  - In general no data-only upper confidence bound on T_c exists: an adversary that stays inside the plateau makes
    T̂_c = 0 while T_c > 0.
- **A7 (clean overhead, FAIL as predicted).** Log-log slope of clean regret in T:

  | Method | Slope |
  |---|---|
  | MS-FRCGP | 1.00 |
  | MS-FRCGP{u} | 0.57–0.77 |
  | GP-UCB / FC[0] | 0.21–0.30 |

  Under corruption (T_c = 4, T = 512), FC[0] stays at 36 / 93 / 185 for d = 1 / 2 / 4, while GP-UCB is at 536–618.
- **A8 (misspecification).** With a Matérn-1/2 or 3/2 truth and an RBF model, the ranking is unchanged.
- **A9 (runtime).** Every method is O(K²) per step, at 0.12–1.12 ms per step.
- **A5 limit test.** There are no numerical failures at A/σ = 10⁸, 10¹² or 10¹⁵.

**Lesson A.** The budget is not the bottleneck. The robust posterior with T_c := 0 already absorbs
large-magnitude corruptions, and layering only adds width. The open theoretical question is to *explain why FC[0] is
robust* (through the posterior's own down-weighting, not an inflated β).

## 3. Branch B — robust prior selection with a bounded score

**Idea.** HP-GP-TS keeps exponential weights w(p) ∝ w(p)·exp(η·s(q_p, y)) over a bank of GP priors, where s is the log
score. A single corrupted y can move the log score by an unbounded amount. We replace it with the DPD score
s_α(q, y) = q(y)^α/α − (1+α)^{-1}∫q^{1+α} and use RCGP per-prior posteriors.

### 3.1 Theory (Wave 0)

- **Lemma B-S (bounded score).** −c(1+α)^{-3/2} ≤ s_α ≤ c(1/α − (1+α)^{-3/2}), with c = (2πv)^{-α/2}. Both ends are
  attained.
- **Difference bound.** |s_p − s_q| ≤ D_α = c_min/α ≤ 2S_α.
- **Lemma B-L (exact).** The one-step log-odds change is exactly η(s_p − s_q), because Z cancels. Hence it is at most
  ηD_α.
  - These lemmas are sharper than the spec's and are checked at every step of every DPD run, with 0 violations.
  - An adversarial grid with y up to 10¹⁵ attains the bounds.
- **Where the regret theorem breaks.** In the clean case, properness makes the true-prior log-odds a submartingale,
  so the true prior does not collapse.
  - After a corruption, however, every *later* predictive is computed from a contaminated history. Properness, which
    compares a forecast with the true law, then fails at every later round, not only at the corrupted one.
  - Bounding this indirect drift needs the RCGP predictive shift to *decay* in t − s. It does not (C2).
  - The resulting bound is O(ηTΛ): linear in T, and therefore vacuous.

### 3.2 Experiments (B0–B9; 16,310 runs)

| Comparison (corrupted cells, FREQ A = 100σ) | Ratio of cumulative regret |
|---|---|
| DPD-HP-RCGP-TS(0.1) / HP-GP-TS | 0.11–0.36× |
| DPD-HP-RCGP-TS(0.1) / HP-RCGP-TS[log] | 0.65–0.94× |
| DPD-HP-RCGP-TS(0.1) / best fixed RCGP-TS in hindsight (ORACLE) | **1.1–1.76×**, growing with M: ≈ 1.1 (M = 2), 1.5 (M = 4), 1.6–1.75 (M = 8) |
| Clean: DPD-HP-RCGP-TS / HP-GP-TS | 1.03 [1.00, 1.07] (B1); 0.95 [0.92, 0.99] (B2) |

- **B3 (magnitude).** For A/σ = 1, 10, 100, 10⁴ the ratio vs HP-GP-TS is 1.02, 0.94, 0.26, 0.19.
  - Small corruptions sit inside the plateau, so the robust variants give nothing there.
  - The DPD log-odds step stays ≤ ηD_α = 10.48 nats, while the log score on the same surrogate jumps by 3.9·10³ nats
    (A = 10²σ) and 3.8·10⁷ nats (A = 10⁴σ).
- **B4 (hyperprior-targeted attack).** The adversary chooses y on a 4001-point grid to maximise the wrong prior's
  score gain.
  - DPD is then *worse* than the log score in several cells: M = 4, C = 3/5, query attack gives 1.53× and 1.44×
    (CI > 1).
  - DPD is 1.3–3.7× the best fixed prior.
  - A bounded score bounds the push per corruption (≤ 10.5 nats at α = 0.1) but does not make it small. The attacker
    simply spends every corruption at the bound.
- **B7 (score ablation, surrogate fixed).** DPD / log = 0.77 [0.65, 0.89] at A = 10⁴σ, but a clipped log score
  (k = 3) is better still: 25.4 vs DPD 27.1–27.2 vs log 35.2. The best fixed prior is at 19.2.
  - What matters is *bounding* the score, not DPD specifically.
- **B8 (posterior ablation).** The RCGP surrogate gives 0.18–0.33× the regret of the GP surrogate with the same
  score, and every CI excludes 1. Robust weights on a non-robust posterior (HP-GP-TS[DPD]) do not help.
- **B5 (indistinguishable priors).** Final true-prior weights are 0.35–0.67, so there is no identification.
  - Clean regret is the same for every selector (16.8–19.2).
  - Under C = 3, the RCGP-based selectors stay at 21.5–23.6, against 100–109 for the GP-based ones.
- **B6 (true kernel outside the bank).**

  | Method | Regret |
  |---|---|
  | Best fixed (ORACLE) | 47.1 |
  | HP-RCGP-TS[log] | 58.6 |
  | DPD(0.3) | 62.4 |
  | DPD(0.1) | 73.9 |
  | HP-GP-TS | 171 |

  DPD is not the best selector here.
- **B9 (runtime).** M = 8 costs 1.3–2.2× per step relative to M = 2, which is sublinear in M.

**Lesson B.** "A bounded score gives robust selection" is the wrong intuition twice over:

1. The robust *posterior* carries the effect.
2. A bounded per-step push is still exploitable by an adversary who aims at the weights.

## 4. Branch C — trajectory stability via Gibbs policies

**Idea.** One corruption at round s changes a_t, and therefore x_t, and therefore every later observation. A Gibbs
policy π_t = softmax(η a_t) is Lipschitz in a_t in total variation (TV), so it might bound the cumulative trajectory
effect.

### 4.1 Theory (Wave 0)

- **Lemma C0 (sharp).** TV(softmax(z), softmax(z′)) ≤ min(1, osc(z′ − z)/4) ≤ min(1, ‖z′ − z‖_∞/2).
  - *Proof idea.* The derivative of p along z + su is p_i(u_i − E_p u), and the mean absolute deviation on an
    interval of length r is at most r/2.
  - The constant is attained to first order: TV = tanh(d/4)/2.
  - A common uniform mixture multiplies TV by exactly (1 − ε).
  - Verified on 1000 cases.
- **The spec's Theorem C1 (per-step form) is false.**
  - The spec's bound uses L_{t,s}, the sensitivity of a_t to observation s *with the other observations held fixed*.
    That misses propagation through the trajectory.
  - Counterexample: two arms, a_t(x) = y_{t−1}·1{x = x_{t−1}}, f = (M, M/2), σ = 0, one corruption −2M, with M = 1,
    η = 20, T = 10. This gives LHS = 8.998 against spec RHS = 1.
- **The corrected coupling form holds but is vacuous.**

  |Σ_t E_clean g − Σ_t E_corr g| ≤ G Σ_t min(1, Σ_{u≤t} q_u).

  Once Σq ≥ 1, every remaining round is charged, so the bound is O(G·T) for constant η and C ≥ 1.
- **FC-RCGP influence is magnitude-free.** Exact rank-1 algebra on the leave-one-out posterior gives
  μ(x; y_s) = μ_−(x) + k(x)ψ(y_s), where ψ is bounded for the P-IMQ weights. This yields a magnitude-free bound Λ
  (median 1.21, max 12.8 at K = 64).
  - For a standard GP, ψ is linear in y.
  - The bound is **not** derived for A2-RCGP: its adaptive centre couples the weights.

### 4.2 Experiments (C0–C7; 31,840 runs)

- **C1/C2 (single observation).**
  - GP-UCB's ‖Δa‖_∞ grows linearly with magnitude: 0.08 → 799 for A/σ = 1 → 10⁴.
  - FC-RCGP's saturates at 0.73–0.75. TV at η = 1 is 0.97 (GP) against 0.09 (RCGP).
  - The influence **does not decay** over 40 later rounds. Exactly this decay would be needed to make the coupling
    bound non-vacuous.
- **C3 (re-validating the earlier "amplification" claim; FAIL).**
  - Continuous bump, GP-UCB vs random, d = 1/2, T = 128/256/512, 30 CRN seeds; 4320 runs.
  - Pairing checks pass everywhere: the random policy's shift is 0, and direct_N = used.
  - GP-UCB d = 2 trajectory-shift term shift_N/used, pooled over T:

    | Adversary | shift_N/used | 95% CI |
    |---|---|---|
    | query-adaptive | 0.40 | [−1.22, 1.94] |
    | value-adaptive | 3.75 | [1.45, 5.96] |

  - At T ≤ 256 alone the effect looked significant (1.83 / 5.29). At T = 512 the cell means are −3.71 / 0.84, and
    both CIs include 0.
  - **Mechanism.** Only ≈ 2 corruptions are used per run, but the SD of shift_N grows with T: 7.1 → 20.5 → 42.8
    support visits in d = 2. One corruption can *delay or advance* discovery of the bump.
  - So the effect has a large magnitude but no reproducible sign. The phase-1 "≈ 3.3 informative observations lost
    per corruption" holds only for the value-adaptive attack.
- **C4 (finite arms, 7560 runs, Holm over 7 Gibbs variants).**
  - The shift is *policy-specific*. Under REP, GP-UCB's shift is 0.48 support visits (CI includes 0), while GP-TS
    loses 2.91 visits per corruption beyond the 1 erased (dR ≈ +20).
  - Gibbs-RCGP with the spec's η ∈ {0.1, 0.5, 1} is near-uniform: clean regret 108–173 against 23–43 for the
    UCB/TS baselines.
  - With η = 32 it approaches RCGP-UCB (clean 43–50 on bump, 27–30 on gp). It has the lowest sensitivity under
    rep_value on gp (dR 16 vs 22–26 for FC[0] / FC{u}[0]).
  - But no variant beats the best robust baseline with Holm significance, and none meets the 1.25× clean-cost
    bound.
  - The coupling proxy B̂ is ≈ 0.93–0.96·G·T.
- **C5 (T up to 1024).** Only GP-TS shows a persistent, growing effect: dR +23 → +45, slope 0.32 [0.13, 0.46].
  - GP-UCB and FC[0] have |dR| of a few units with no trend: the deterministic rule re-finds the bump.
  - Gibbs-RCGP(8) clean regret grows near-linearly: 72 → 312 in d = 1, against 43 → 78 for GP-UCB.
- **C6 (exploration floor ε).** ε = 0.05 or 0.1 increases corrupted regret in 31 of 32 cells and clean regret in
  every cell (ratio 1.03–1.83). The (1 − ε) TV contraction buys nothing, because the robust surrogate has already
  neutralised the corrupted value.
- **C7 (continuous bump, same streams as C3; 4320 runs).**
  - Gibbs-RCGP(32) lowers shift_N/used against GP-UCB in d = 2 under the value-adaptive attack: −3.46, CI
    [−6.07, −0.95]. Under the query-adaptive attack the change is not significant: CI [−2.89, 0.10].
  - **The deterministic RCGP-UCB gives the same reduction** (−3.49, CI [−6.49, −0.83]).
  - Clean cost is a ratio of 1.00–1.09, because η·acq/Δ over 2112 candidates is nearly greedy.

**Lesson C.** Randomisation is not what stabilises the trajectory:

- When the Gibbs temperature is high enough to matter, it costs clean regret.
- When it is low enough to be cheap, it is just RCGP-UCB.
- The corruption effect that *does* persist belongs to randomised TS, not to deterministic UCB.

## 5. The common thread

| Branch | Add-on | What actually helped | Evidence |
|---|---|---|---|
| A | budget-free layers | RCGP posterior with T_c := 0 | FC[0] ≈ 22–25 vs MS-FRCGP{u} ≈ 97 |
| B | bounded-score prior weights | RCGP per-prior posterior | B8 0.18–0.33×; B7 clipped log ≥ DPD |
| C | Gibbs randomisation | RCGP surrogate | C7 RCGP-UCB −3.49 ≈ Gibbs −3.46 |

The next theoretical object is therefore not another wrapper around RCGP. It is a regret analysis of **RCGP-UCB with
T_c := 0 against an unknown, frequency-bounded adversary**. Such an analysis would need either:

- a confidence bound that does not pay Ψ(T_c) and exploits the posterior's down-weighting of outliers; or
- an influence bound that **decays in t − s**.

Our measurements say the latter does not hold for the fixed-centre RCGP (C2). So the former, or an
adaptive-centre/forgetting variant, is the place to look.

## 6. Limitations

- **Scope.** The objectives are synthetic only: GP samples, RKHS functions and the M1 bump. Finite arms have
  K ≤ 128. The continuous candidate set has ≤ 2112 points, T ≤ 1024 and d ≤ 4.
- **Theory review.** No independent audit of the proofs was done; only a self-audit.
- **Literature search.** The citation search demanded by the protocol was not completed, so no novelty claim is
  made.
- **Plateau.** The practical RCGP plateau and centre were used for the continuous family, not the theory
  configuration.
- **Value-adaptive adversary.** It invalidates the confidence events by construction, so it is reported as a stress
  test.
- **Pass rules.** Test-level PASS means only that the frozen rule held. Several PASSes are vacuous (A5) or descriptive
  (A3, A8, B5, B6).

## 7. Deviations from the pre-registration (disclosed)

- **C0:** the floating-point tolerance was changed after a first FAIL on a ±10⁶ same-sign edge case (oscillation
  rounded to 0 while TV = 5.8·10⁻¹²). The claim was not changed.
- **C1/C2:** no pass rule was frozen in the config. It was fixed after the raw data existed and before the analysis,
  from spec C.7.
- **C5:** the slope is taken on mean |dR|, because dR can be negative. Signed means are reported too.
- **C4:** η ∈ {8, 32} was added before the run, after a smoke test showed that η ≤ 2 is near-uniform.
- **B1/B2:** extended to T = 256. Corrupted cells were added beyond the spec's "clean" ones and are reported
  separately.
- **C3:** M2's original seeds came from Python's salted `hash` and were not reproducible across sessions. C3 uses
  explicit CRN seeds.

## 8. Reproducibility

- **Run and analyse.**
  - `python experiments/{a,b}_experiments.py <TEST> [nproc]`, then `experiments/{a,b}_analyze.py`.
  - Branch C: `experiments/c0_softmax_tv.py`, `c12_single_observation.py`, `c3_paired_trajectory.py`,
    `c456_policy_comparison.py`, `c7_continuous_bump.py`, `c7_gpucb_clean.py`, then `experiments/c_analyze.py`.
- **Kaggle.** C3 and C7 ran as Kaggle shards; the job scripts are in `jobs/kaggle/spec_v2/`.
- **Tests.** Unit tests: `pytest tests/test_finite_engine.py` (10 pass).
- **Per-test artefacts.** `results/<TEST>/{config.yaml, run_manifest.json, raw_results.csv, aggregate_results.json,
  test_report.md, status.json, figures/}`.

## Appendix — test index

| Test | Status | One line |
|---|---|---|
| A0 | PASS | Fast-Slow Alg. 3 port faithful; flat in C_add; ≈ 5.8× clean cost |
| A1 | PASS | FC[0] ≡ GP-UCB clean; oracle width vacuous |
| A2 | PASS | same for A2-RCGP |
| A3 | PASS (descriptive) | plateau count is not a T_c estimator |
| A4 | PASS | nesting, monotonicity, replay invariants |
| A5 | PASS (vacuous) | MS-FRCGP vs FC[oracle], both near-linear; FC[0] dominates |
| A6 | PASS | confidence events hold (vacuously wide) for every adversary |
| A7 | **FAIL** | clean slope 1.0 (MS-FRCGP) vs 0.21–0.30 |
| A8 | PASS (descriptive) | ranking unchanged under misspecification |
| A9 | PASS | O(K²) per step, no failures |
| B0 | PASS | HP/PE-GP-TS clean reproduction |
| B1 | PASS | lemma holds; DPD 1.11–1.34× the oracle prior |
| B2 | PASS | gap to oracle grows with M (up to 1.76×) |
| B3 | PASS | DPD log-odds step ≤ 10.48; log score up to 3.8·10⁷ |
| B4 | PASS (rule) / negative | prior attack: DPD worse than log in some cells |
| B5 | PASS (descriptive) | indistinguishable priors, no identification |
| B6 | PASS (descriptive) | DPD not the best selector out of bank |
| B7 | PASS | DPD < log, but clipped log < DPD |
| B8 | PASS | RCGP surrogate is the dominant effect |
| B9 | PASS | runtime 1.3–2.2× from M = 2 to 8 |
| C0 | PASS | sharp TV lemma (osc/4) |
| C1/C2 | PASS (post-hoc rule) | magnitude-free, non-decaying FC-RCGP influence |
| C3 | **FAIL** | GP-UCB shift sign not reproducible at T = 512 |
| C4 | INCONCLUSIVE | shift is GP-TS-specific; Gibbs pays clean regret |
| C5 | INCONCLUSIVE | only GP-TS has growing dR |
| C6 | INCONCLUSIVE | ε-floor hurts in 31/32 cells |
| C7 | INCONCLUSIVE | Gibbs reduction equals deterministic RCGP-UCB's |
