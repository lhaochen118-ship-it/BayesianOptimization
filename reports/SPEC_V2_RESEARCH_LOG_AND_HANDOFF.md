# Research Log and Handoff — Spec v2 (branches A, B, C)

**Purpose.** This document lets a new session, human or AI, evaluate everything done on the second research spec and
decide what to do next, without access to the chat that produced it. It records:

- every hypothesis and its verdict;
- the reasoning behind each decision;
- implementation choices;
- bugs found and fixed;
- deviations from the pre-registration;
- positive and negative findings;
- infrastructure and incidents;
- open questions;
- a prioritised plan;
- a checklist of weaknesses that a reviewer should probe.

| Field | Value |
|---|---|
| Session dates | 2026-12-14 … 2026-12-15 |
| Branch | `claude/dazzling-hawking-e8usvk` (default branch untouched) |
| Spec | `handoff_v2/` — `BO_NeurIPS_Research_Execution_Spec_v1.pdf`, `00_AGENT_PROTOCOL.md`, `A_BUDGET_FREE_RCGP.md`, `B_ROBUST_PRIOR_SELECTION.md`, `C_TRAJECTORY_STABILITY.md`, `EXPERIMENT_MATRIX.csv`, `REFERENCES_AND_PRIOR_ART.md` |
| Phase 1 | JARBO / MABO / FRG-BO. Handoff in `reports/RESEARCH_LOG_AND_HANDOFF.md`; this document does not repeat it |

**Read in this order:**

1. This file.
2. `reports/SPEC_V2_FINAL_REPORT.md`: the decision matrix and per-branch findings.
3. `reports/WORKSHOP_NOTE_SPEC_V2.md`: the draft workshop note, with the cross-branch synthesis.
4. `reports/A_wave0/A_WAVE0_REPORT.md`, `reports/B_wave0/B_WAVE0_REPORT.md`, `reports/C_wave0/C_WAVE0_REPORT.md`:
   prior art, exact constants, proofs, counterexamples and the Wave-0 verdicts.
5. `results/<TEST>/test_report.md` for A0–A9, B0–B9 and C0–C7: the frozen hypothesis, rule, tables,
   interpretation and limitations of each test.

---

## 0. Bottom line

All three Wave-0 theory gates are **INCONCLUSIVE**, so every experiment is labelled **EXPLORATORY** and was run because
the owner asked for all test cases. **All 28 tests ran to completion**, with 63,214 runs and 0 failed runs:

| Branch | Runs | Test-level results |
|---|---|---|
| A | 15,064 | 9 PASS, **A7 FAIL** |
| B | 16,310 | 10 PASS |
| C | 31,840 | C0–C2 PASS, **C3 FAIL**, C4–C7 INCONCLUSIVE |

Decisions:

- **A: STOP** (negative). The trivial budget-free FC-RCGP-UCB with T_c := 0 dominates every layered variant.
- **B: STOP as stated.** DPD prior weights never beat the best fixed robust prior in hindsight; the gain comes from
  the RCGP surrogate, and a clipped log score is at least as good as DPD.
- **C: STOP for the Gibbs method.** The spec's Theorem C1 is false. Randomisation lowers sensitivity only at a
  clean-regret cost, and where it seems to help, the deterministic RCGP-UCB helps equally.

**Unifying finding:** in all three branches the RCGP surrogate is the active ingredient, and the add-ons add nothing
measurable. The publishable output is a **negative-results workshop note** plus three small theoretical facts:

1. The sharp softmax TV lemma (osc/4).
2. A counterexample to the per-step trajectory bound.
3. The Θ̃(T^{3/4}) Ψ-penalty of layering.

Two further facts are recorded:

- the exact DPD log-odds identity;
- the magnitude-free but non-decaying FC-RCGP influence.

---

## 1. What was asked, and the rules followed

**Owner request (verbatim):** "Chạy tất cả test case trong file zip. hãy code thật chính xác và tối ưu, ko được có
bất cứ chỗ chưa tối ưu nào." That is: run every test case in the spec zip, with exact and optimal code. The scope
was therefore A0–A9, B0–B9 and C0–C7, plus reports.

**Rules still in force from phase 1** (`OPERATING_RULES.md`):

- Report only progress, results or help needed.
- A Kaggle session queued for more than 10 minutes is deleted and re-pushed.
- Replies to the owner are in Vietnamese and concise.

**Spec protocol** (`handoff_v2/00_AGENT_PROTOCOL.md`):

- No fabrication. Negative results are preserved. ORACLE variants are labelled.
- Upstream RCGP is never modified.
- Numerics are float64 with Cholesky. Seeds are paired. Gates are respected. No dense sweeps.
- Each test emits `config.yaml`, `run_manifest.json`, `raw_results.csv`, `aggregate_results.json`, `test_report.md`,
  `status.json` and `figures/`.

**Gate handling:**

- The protocol says Wave-1+ jobs run only after the Wave-0 gate PASSES. All three gates were INCONCLUSIVE.
- The owner's explicit "run all test cases" was taken as authorisation to run them **as EXPLORATORY**.
- Every `status.json` carries that label, and no result is presented as supporting a paper claim.

---

## 2. Timeline (UTC)

| Time | Event (commit) |
|---|---|
| 12-14 ~13:00–15:11 | Read the spec; built the shared finite-arm engine; Wave-0 report for A; A0–A8 and C0–C2 runs (`ad33fd2`) |
| 15:11–15:43 | B modules; B0–B9; C4–C7 drivers; B/C Wave-0 reports; C4, C5, C6 and B2 (T = 128/256) locally; upstream cross-check saved (`0214fff`, `861943e`, `3949972`, `1cfe45f`) |
| ~15:15 | Pushed 6 Kaggle jobs: C3 shards p1/p2/p3 and C7 shards p0/p1/p2, one shard per account and 4 CPUs each |
| 16:01–16:27 | C7 shards back (1603 / 1717 / 1933 s); C3 p3 (T = 128/256) back (4144 s); C7 analysed with stream identity verified (`e171411` … `faf8aab`) |
| 16:59 | Final report C7 section (`9b0d62b`) |
| 17:00 | C3 p1 (T = 512, d = 1) back after 6473 s (`efdfd9e`) |
| 17:55 | C3 p2 (T = 512, d = 2) back after 9604 s. C3 turned from a preliminary PASS (T ≤ 256) into **FAIL** on the full grid (`67cb6bb`) |
| 12-15 | Merged-config grid fix; Kaggle job scripts archived; workshop note and this handoff written |

---

## 3. Shared engine and implementation decisions

**Code:** `src/bo_research/` (≈ 2.7k lines) and `experiments/`.

### Environment — `corruption/freq_env.py`

- **Information separation.**
  - A policy is built from public configuration only and talks to the environment through `select(t)` and
    `observe(arm, y)`.
  - Clean values, noise and corruption masks live in a `Logger` that the policy can never reach. Unit tests check
    this, and also check that scrambling logger metadata does not change any trajectory.
- **Random streams.** There are separate seed-derived streams per purpose: objective (11), noise (22),
  adversary (33) and policy (44). Noise is pre-generated for t = 1..T, so every policy of a seed sees the same ε. This
  gives explicit CRN pairing.
- **Corruption models** are never conflated:
  - FREQ: count-limited, any magnitude;
  - ADD: total magnitude limited;
  - CLEAN;
  - REP: replacement, used only on the branch-C bump.
- **Adversaries:**
  - `FreqOblivious`, `FreqQueryAdaptive` and `FreqValueAdaptive` (the last also sees ε_t);
  - `AddDistributionAware`;
  - `RepInSupport` and `RepValueAdaptive`;
  - `PriorAttack` (B4, in `experiments/b_experiments.py`). It knows the weights and the predictive laws, and picks c
    on a 4001-point grid to maximise the wrong prior's score gain. The value variant also sees ε_t.

### Posterior — `core/finite_gp.py`

- `ArmPosterior` gives the exact GP/RCGP posterior on K arms, with rank-1 updates checked against exact refits.
- `pimq_terms` implements the P-IMQ weights.
- The finite-domain β (Srinivas) and Ψ(T_c) follow the paper.
- `gamma_greedy_upper` is a certified upper bound on the information gain γ.

### RCGP constants — `budget_free/rcgp_theory_config.py`

The exact theory constants are computed, not approximated: N_T, B, β′, L_T, D, c = argmin of the exact C_1, C_w, and
√β·Ψ. See the table in the A Wave-0 report §3.

### Policies

- `baselines/finite_policies.py`: GP-UCB, GP-TS and RGP-PE.
- `budget_free/algorithm.py`:
  - FC-RCGP-UCB and A2-RCGP-UCB, with the theory schedule or the upstream practical `{u}` schedule
    β_t = max(1.7√(2 log(t+1)), 1);
  - `ms_frcgp`, the layered method;
  - the Fast-Slow ports, Alg. 1 and Alg. 3 (`fast_slow.py`, `layered.py`).
- `robust_prior/`:
  - the DPD, log and clipped-log scores, with exact bounds;
  - HPTS: hyperprior TS with score and surrogate options; `greedy=True` gives the MAP-prior baseline;
  - PEGPTS and FixedTS.
- `trajectory_stability/`:
  - the softmax and Gibbs helpers, with the TV bound;
  - GibbsUCB and RobustUCB;
  - RCGP leave-one-out influence (ψ, φ) and the magnitude-free bound Λ.

### Upstream fidelity

- The RCGP posterior was cross-checked against EZZERG/RCGP@68bd978. Max |Δmean| is 3.8·10⁻⁹, caused by the upstream
  1e-8 ε. Max |Δvar| is 3·10⁻¹⁴ after removing the upstream 1e-6 jitter. See `results/checks/`.
- Upstream code was **not modified**.

### Tests

`tests/test_finite_engine.py` has 10 tests, all passing on the final code:

- rank-1 vs exact;
- the P-IMQ definition;
- the upstream formula;
- C_1 exact ≤ Lemma 14;
- the γ upper bound;
- the logger cannot be reached from a policy;
- replay and metadata-scramble invariance;
- FC[0] ≡ GP-UCB inside the plateau;
- layer nesting;
- the ADD budget.

### Reporting

`experiments/report_util.py` holds a single `finalize()` that writes the aggregate, the report and the status for
every test. Figures follow one dataviz rule set: dot + CI plots, a fixed categorical palette, the legend outside the
axes, and one axis.

### Analysis conventions

- Paired bootstrap 95% CIs.
- Ratios are of per-seed cumulative regret.
- Pairing merges on seed **plus** the cell keys (T, K, bank, budget, A/σ, adversary).
- Holm correction is used in C4.
- ORACLE rows (true prior, best fixed in hindsight, worst fixed) are built per seed in `b_analyze.add_oracles`.

---

## 4. Branch A — budget-free RCGP-BO

### 4.1 Hypothesis (spec A.3)

MS-FRCGP is Fast-Slow multi-layer elimination with FC-RCGP layers (budget m_ℓ = 2^ℓ inside each layer's β). Run
without T_c, its regret should be:

1. sublinear wherever known-T_c FC is;
2. within a polylog factor of known-T_c FC;
3. close to GP-UCB when T_c = 0.

### 4.2 Wave-0 reasoning

**What closes.** A1′ holds with R_T ≤ Õ(W(2T_c)√(T T_c γ)) + Σ_ℓ min{2B n_ℓ, cW(m_ℓ)√(n_ℓ γ)}, where
W(m) = (√β′ + C_w√m)Ψ(m).

**Why it fails the target.**

- Ψ(m) ≍ mκ/σ², so W ≍ m^{3/2}, and the layer sum is Θ̃(T^{3/4}) even when T_c = 0.
- Target (ii) also fails, by a factor √T_c.
- The whole penalty is the Ψ factor. A Ψ-free bound would give polylog overhead.

**Numerical vacuity** (K = 64, σ = 0.25, T = 128, δ = 0.1):

| T_c | √β·Ψ(T_c) |
|---|---|
| 0 | 5.96 |
| 1 | 1075 |
| 2 | 2910 |
| 4 | 8006 |

- Every layer has W ≥ 1.07·10³, while the range of f is ≈ 8.
- Eliminating a gap-1 arm in layer 1 needs ≈ 2·10⁶ pulls.
- So MS-FRCGP is uncertainty sampling at any practical T.

**Lemma status:**

| Lemma | Status |
|---|---|
| L1 (Case 3) | holds |
| L1 (Case 1) | not justified by the cited argument; the same gap exists in RCGP-UCB's own FC theorem |
| L1 (value-adaptive adversary) | fails |
| L2, L3, L4 | hold |
| L5 | closes with the T^{3/4} term |
| L6 | holds as a bound but misses the target |
| L7 | FC only |

**Counterexamples and ambiguities.**

- D2 (constant per-layer budget) is broken by an x_t-observing adversary, which focuses its corruptions on layer 1.
- The literal Alg. 3 update can resurrect eliminated points, so the intersected update is used and the literal one
  kept as an ablation.

**Upstream fact that changed the baseline.** The official experiments use β_t = max(1.7√(2 log(t+1)), 1) with **no
T_c term**. The code comment says the √T_c term "is too pessimistic". So FC[0] and FC{u}[0] are the natural
competitors.

**Gate:** INCONCLUSIVE.

### 4.3 Tests and results

Frozen rules are in `results/A*/status.json`. All regret values are cumulative at T = 128 unless stated.

| Test | Question | Result | Status |
|---|---|---|---|
| A0 | Fast-Slow Alg. 3 port faithful? (ADD, distribution-aware, C_add ∈ {0, 1, 3, 5}) | Invariants 100%. First-layer corruption ≤ 3 + B0 ln(4(1+log₂T)/δ) = 14.5. Regret flat ≈ 132, but GP-UCB is better at every C_add (22.7 → 41.5): ≈ 5.8× clean cost | PASS |
| A1 | FC-RCGP-UCB exact theory | FC[0] ≡ GP-UCB in clean in-plateau runs. FC[oracle] coverage 1.0 but regret ≈ 197–199 for T_c ≥ 1 (vacuous width). FC[0] ≈ 25 vs GP-UCB 126–146 at A = 100σ | PASS |
| A2 | A2-RCGP-UCB | Same pattern; larger constants (L_R = 8007 at T_c = 4) | PASS |
| A3 | Plateau count as a T_c estimator | Theory plateau: 0 false positives, misses every corruption with A ≤ 10σ (count error −4). Practical plateau: up to 124 false positives per run at A = 10⁴σ | PASS (descriptive) |
| A4 | MS-FRCGP invariants | Nesting, monotonicity, x* retention; bit-identical replay | PASS |
| A5 | Magnitude robustness | No failures up to A/σ = 10¹⁵. Ratio vs FC[oracle] ≤ 1.10, **vacuously** (both near-linear). FC[0] / FC{u}[0] ≈ 22–25; MS-FRCGP{u} ≈ 97; MS-FRCGP ≈ 198–204. At A = 10σ (inside the plateau) every method loses ≈ 25 per corruption | PASS (vacuous) |
| A6 | Adversary types | E_conf holds in every run, even for the value-adaptive adversary, because the widths are vacuous. Ranking: FC{u}[0] 22–24 < FC[0] 25 < GP-UCB 36–145 ≪ MS-FRCGP{u} 97–100 < RGP-PE 177–207 < MS-FRCGP 198–204 | PASS |
| A7 | Clean overhead polylog? | Slope 1.00 (MS-FRCGP), 0.57–0.77 (MS-FRCGP{u}), 0.21–0.30 (GP-UCB / FC[0]). With T_c = 4 at T = 512: FC[0] 36 / 93 / 185 (d = 1 / 2 / 4) vs GP-UCB 536–618 | **FAIL** (predicted in Wave 0) |
| A8 | Misspecification (Matérn-1/2 and 3/2 truth, RBF model) | FC[0] / FC{u}[0] still best. MS-FRCGP near-linear; MS-FRCGP{u} 2–4× FC[0] | PASS (descriptive) |
| A9 | Runtime | 0.12–1.12 ms per step; O(K²) (A2: O(K³)); no failures | PASS |

### 4.4 Decision and why

**STOP.** Main-branch success needed MS-FRCGP to be competitive with known-T_c methods *and* sublinear in the clean
case. It is linear with theory widths, and 4× worse than the trivial FC[0] with practical widths.

The decisive comparison is not in the spec's pass rules: it is FC[0] vs everything. It is recorded here and in A5/A6.

### 4.5 What could reopen A

A theorem for FC-RCGP-UCB with T_c := 0 against an unknown FREQ adversary, whose width does **not** carry Ψ(T_c). It
would use the posterior's down-weighting of out-of-plateau values instead of an inflated β.

This explains the empirics: FC[0] stays at its clean level whenever corruptions leave the plateau. The hard case is
the in-plateau corruption (A ≤ L_T): every method loses ≈ 25 per corruption there, and no detector can see it.

---

## 5. Branch B — robust prior selection

### 5.1 Hypothesis (spec B.1 / B.6)

A finite-bank TS with exponential weights over priors, using a bounded DPD predictive score and RCGP per-prior
posteriors (DPD-HP-RCGP-TS):

1. keeps a regret guarantee under FREQ corruption;
2. avoids hyperposterior collapse;
3. beats **both** clean prior selection (HP-GP-TS / PE-GP-TS) and the best robust fixed prior.

### 5.2 Wave-0 reasoning

**Proved (exact, sharper than the spec):**

- Lemma B-S, the bounded score: −c(1+α)^{-3/2} ≤ s ≤ c(1/α − (1+α)^{-3/2}).
- The difference bound D_α = c_min/α ≤ 2S_α.
- Lemma B-L: the log-odds step is exactly η(s_p − s_q).

**Clean case:** properness makes the true-prior log-odds a submartingale with bounded increments. Azuma then gives
non-collapse.

**Where it breaks.**

- After a corruption at s, every later predictive q_{p,t} is computed from a contaminated history. Properness then
  fails at **every** later round.
- Lemma B-L bounds only the direct push.
- The indirect drift is ≤ η·Lip·Λ per later round. The DPD score is Lipschitz in μ, with |∂s/∂μ| ≤ c_min/√(αe v_min).
- That gives O(ηTΛ) in total, which is vacuous unless the RCGP influence decays in t − s. C2 measured that it does
  not.

**Counterexample search:**

- No counterexample to B-L is possible: it is an identity.
- The hyperprior **can be steered**. With α = 0.1, C = 5 and η = 1, an adversary can push up to 52 nats, enough to
  flip any weight vector. With α = 0.3, D_α = 3.84.

**Gate:** INCONCLUSIVE.

### 5.3 Tests and results

| Test | Question | Result | Status |
|---|---|---|---|
| B0 | Clean reproduction of HP/PE-GP-TS | Between the true-prior oracle and the worst fixed prior in every cell; no policy receives p* | PASS |
| B1 | Two kernels, A = 100σ, T = 128/256 | Lemma: 0 violations. Clean ratio 1.03 [1.00, 1.07]. Corrupted: 0.11–0.21× HP-GP-TS, 0.69–0.76× HP-RCGP-TS[log], **1.11–1.34× best fixed RCGP-TS (ORACLE)** | PASS; main-branch signal not met |
| B2 | Bank size M = 2/4/8 | 0.15–0.36× HP-GP-TS; 0.65–0.94× log. Gap to the oracle grows with M: ≈ 1.1 / 1.5 / 1.6–1.75. Clean 0.95 [0.92, 0.99] | PASS; signal not met |
| B3 | Magnitude A/σ = 1, 10, 10², 10⁴ | Ratio vs HP-GP-TS 1.02 / 0.94 / 0.26 / 0.19. DPD step ≤ 10.48 nats; log-score jumps 3.9·10³ and 3.8·10⁷ | PASS |
| B4 | Hyperprior-targeted attack | DPD worse than log in several cells (M = 4, C = 3/5, query: 1.53 / 1.44, CI > 1); 1.3–3.7× the oracle | PASS (rule); **negative finding** |
| B5 | Indistinguishable priors (non-stationary pair) | Weights 0.35–0.67, no identification. Clean 16.8–19.2 for all selectors; C = 3: RCGP selectors 21.5–23.6 vs GP 100–109 | PASS (descriptive) |
| B6 | True kernel outside the bank (Matérn-1/2) | ORACLE 47.1; HP-RCGP-TS[log] 58.6 < DPD(0.3) 62.4 < DPD(0.1) 73.9 ≪ HP-GP-TS 171 | PASS (descriptive) |
| B7 | Score ablation, RCGP surrogate fixed | DPD / log = 0.77 [0.65, 0.89] at 10⁴σ. Clipped log (k = 3) 25.4 < DPD 27.1–27.2 < log 35.2; best fixed 19.2 | PASS; bounding is what matters |
| B8 | Posterior ablation | RCGP surrogate 0.18–0.33× the GP surrogate with the same score (all CIs exclude 1). HP-GP-TS[DPD] does not help | PASS; dominant effect |
| B9 | Runtime vs M | M = 8 / M = 2: 1.3–2.2× per step | PASS |

### 5.4 Decision and why

**STOP as stated.** The spec's main-branch criterion has two parts, and both fail:

- the regret theorem does not close;
- DPD-HP-RCGP-TS does not beat the best fixed robust prior.

What remains is "hyperprior stability only", which the spec classes as insufficient for a paper. The ablations show
that the effect is the robust posterior (B8) plus *any* bounded score (B7).

### 5.5 What could reopen B

- A bound on the RCGP predictive shift that decays in t − s. This is unlikely with a fixed centre; it might hold with
  an adaptive centre or forgetting.
- A **windowed or discounted** hyperprior update, with drift loss O(C·window) instead of O(T).
- An analysis of the *clipped-log* score, which is simpler and empirically better.
- An attack-aware analysis: a lower bound showing that Ω(C·ηD_α) nats of steering is unavoidable for any
  bounded-score scheme.

---

## 6. Branch C — trajectory-stable BO

### 6.1 Hypothesis (spec C.1–C.6)

A corruption at round s changes the whole future trajectory. A Gibbs policy softmax(η·a_t) has a TV-Lipschitz
dependence on a_t, so a derived bound should **predict** trajectory sensitivity. With the robust acquisition, the
policy should also give a better robustness / clean-regret trade-off than strong robust baselines.

### 6.2 Wave-0 reasoning

- **Lemma C0, proved with a sharper constant:** TV ≤ min(1, osc(Δz)/4).
  - It is tight to first order: tanh(d/4)/2.
  - A uniform mixture multiplies TV by exactly (1 − ε).
- **The spec's Theorem C1 is false.**
  - The per-step L_{t,s} holds the other observations fixed, so it misses propagation through x_{s+1}, x_{s+2}, ….
  - Markov counterexample: M = 1, η = 20, T = 10 gives LHS 8.998 against RHS 1. The code is in
    `experiments/c0_softmax_tv.py::markov_counterexample`.
- **The corrected coupling form holds:** G Σ_t P(τ ≤ t) ≤ G Σ_t min(1, Σ_{u≤t} q_u). For constant η and C ≥ 1 it is
  O(G·T), i.e. vacuous.
- **FC-RCGP sensitivity is exact and magnitude-free.**
  - Leave-one-out: μ = μ_− + kψ(y) and σ² = S_− − k²φ(y), with ψ bounded for the P-IMQ weights.
  - This gives Λ = |k|ρ_ψ + √β(√S_− − √(S_− − k²/(s² + σ²))).
  - It is **not** derived for A2-RCGP, whose adaptive centre couples the weights.
- **M2 re-analysis (phase-1 data).** Within a session the pairing was valid (random-policy shift 0). For GP-UCB,
  d = 2, the shift was 1.62 (query) and 3.54 (value) support visits per corruption.

**Gate:** INCONCLUSIVE.

### 6.3 Tests and results

| Test | Question | Result | Status |
|---|---|---|---|
| C0 | TV lemma on 1000 cases | Both bounds hold; mixture identity error 2.2·10⁻¹⁶. Max TV/bound (spec form) = 1 | PASS (tolerance changed after a first edge-case FAIL; disclosed) |
| C1 | Single observation, K = 32/64/128, A = 100σ | ‖Δa‖ ≤ Λ in every case. Mean ‖Δa‖ GP 7.99 vs RCGP 0.73. Influence does not decay over dt = 0…40 | PASS (post-hoc rule) |
| C2 | Single observation, A/σ = 1…10⁴ | GP 0.08 → 799 (linear); RCGP saturates at 0.73–0.75. TV at η = 1 and 10⁴: GP 0.97, RCGP 0.093 | PASS (post-hoc rule) |
| C3 | M2 revalidation with CRN, GP-UCB vs random, d = 1/2, T = 128/256/512, budgets 1/2/4, β-smoothness 1/2; 4320 runs | (i) random shift 0 in every run ✓. (ii) direct_N = used ✓. (iii) GP-UCB d = 2 pooled shift_N/used: query 0.40 [−1.22, 1.94], value 3.75 [1.45, 5.96] ✗. T ≤ 256 alone gave 1.83 / 5.29 (a preliminary PASS); T = 512 cells give −3.71 / 0.84 | **FAIL** |
| C4 | Finite policies, bump + gp objectives, REP and FREQ, C = 1/2/4/8; 7560 runs | GP-UCB shift 0.48 (n.s.); GP-TS 2.91, dR ≈ +20. FREQ: non-robust policies dR 80–104, RCGP unaffected. Gibbs η ≤ 1: clean 108–173 vs 23–43. Gibbs η = 32: clean 43–50 / 27–30; lowest rep_value sensitivity on gp (dR 16 vs 22–26) but no Holm-significant win. B̂/(GT) 0.93–0.96 | INCONCLUSIVE |
| C5 | T = 128…1024, C = 4 | GP-TS dR +23 → +45, slope 0.32 [0.13, 0.46] (d = 1); +15…+18 (d = 2). GP-UCB / FC[0] show no trend. Gibbs-RCGP(8) clean 72 → 312 (d = 1), 111 → 624 (d = 2) vs GP-UCB 43 → 78 / 100 → 181 | INCONCLUSIVE |
| C6 | Exploration floor ε ∈ {0, 0.05, 0.1} | ε > 0 raises corrupted regret in 31/32 cells and clean regret in all (ratio 1.03–1.83). Exception: gp, K = 64, Gibbs-RCGP{u}(32), ε = 0.05 (CI includes 0) | INCONCLUSIVE (substantively negative) |
| C7 | Continuous bump with Gibbs-RCGP, same streams as C3; 4320 runs | Stream identity verified in every run. d = 2: Gibbs(32) vs GP-UCB −3.46 [−6.07, −0.95] (value), −1.36 [−2.89, 0.10] (query). Deterministic RCGP-UCB −3.49 [−6.49, −0.83]. Clean ratio 1.00–1.09 | INCONCLUSIVE |

### 6.4 Decision and why

**STOP for the Gibbs method.** The two halves of the criterion behave differently:

- Derived bound predicts sensitivity? The bound is vacuous by construction.
- Gibbs improves the trade-off? It does not:
  - it is near-uniform for small η;
  - it is RCGP-UCB for large η;
  - the ε-floor hurts;
  - C7's reduction is matched by the deterministic policy.

### 6.5 Revised empirical picture of "trajectory shift"

- **Deterministic UCB rules (GP-UCB, FC[0]).**
  - On finite arms they re-find the optimum after a replacement round, with no T-trend (C4, C5).
  - On the continuous bump the shift has a large variance but no stable sign at T = 512 (C3).
  - The SD of shift_N grows 7.1 → 20.5 → 42.8 for T = 128 → 512, d = 2. One corruption can delay *or* advance
    discovery.
- **The randomised GP-TS** is the one with a persistent, growing effect (C4, C5).
- **The value-adaptive attack**, which sees ε_t, still yields a significant positive pooled shift for GP-UCB (3.75).

### 6.6 What could reopen C

- A sensitivity bound that **decays** in t − s, from a forgetting or windowed robust posterior. That would make the
  coupling bound sublinear.
- η_t = o(1/t). This conflicts with sublinear regret, so it is probably a dead end.
- A theory of why **GP-TS** amplifies corruption and UCB does not. This is a new, narrower question; it may relate to
  posterior-sampling variance being driven by the corrupted posterior.

---

## 7. Cross-branch synthesis

| Branch | Add-on | Active ingredient | Evidence |
|---|---|---|---|
| A | budget-free layers | RCGP posterior, T_c := 0 | FC[0] ≈ 22–25 ≪ MS-FRCGP{u} ≈ 97 |
| B | bounded-score prior weights | RCGP per-prior posterior | B8 0.18–0.33×; B7 clipped log ≥ DPD |
| C | Gibbs randomisation | RCGP surrogate | C7 RCGP-UCB −3.49 ≈ Gibbs −3.46 |

Corruptions **inside** the plateau (A ≤ L_T ≈ 5σ) are the unsolved case. Every method loses ≈ 25 regret per such
corruption (A5), and no detector sees them (A3).

---

## 8. Bugs found and fixed during this session

All were found by self-checks before results were reported. No reported number depends on a buggy version.

1. **`finalize()` missing `report_body`.** Some tests wrote reports without their tables. Every call now passes the
   body.
2. **`report_util` could not import `bo_research`.** `../src` was added to `sys.path`.
3. **C2 KeyError.** Surrogate names were upper-case in the raw data; the analysis now lowercases them.
4. **B "Runs: 0 total".** n_runs was read from a missing field; it is now counted from the raw rows.
5. **B pairing across T.** `pair()` merged on seed only, which mixed T = 128 and T = 256 rows after B1/B2 were
   extended. It now merges on seed plus the cell keys.
6. **RGP-PE B̂ = 0 in C4.** RGP-PE's action law is not a function of the acquisition, so q is undefined. It is now
   NaN in both the driver (`qdef`) and the analysis, and excluded from the coverage condition.
7. **C4 FAIL clause compared against the wrong baseline.** It was the best robust baseline; the frozen rule says
   FC[0]. Fixed.
8. **Legends overlapped data in line plots.** Legends were moved outside the axes.
9. **Interpretation texts contradicted the data.** They were corrected against the numbers:
   - A3: false-positive / false-negative pattern;
   - B3: log-score jumps;
   - B7: clipped log beats DPD;
   - B9: ratio 1.3–2.2;
   - B1: clean ratio 1.03 [1.00, 1.07].
10. **C7 had no clean-regret comparator.** The original C3 rows store no clean cumulative regret. Added
    `experiments/c7_gpucb_clean.py`, which recomputes it on the identical streams and verifies that I_clean and
    N_clean equal C3's in every run.
11. **C3 run count wrong in the text.** The interpretation said 3600 runs (the p1-only count); it is 4320. Fixed on
    2026-12-15.
12. **Merged config for sharded tests.** `config.yaml` reported the first shard's grid (C3 said T = 512 only). It now
    reports the T and d grid actually present in the merged data. Fixed on 2026-12-15.
13. **Stale docstring.** `freq_env.py` referenced a non-existent `tests/test_freq_env.py`; it now names the real
    tests.
14. **Junk lines.** Stray lines were removed from `b_experiments.py` and the C6 items list.
15. **Theory follow-up (request "prove T_c := 0 robust").** A re-audit of the first pushed theory report found six
    errors: a hand-estimated width (44 instead of 50.9), a dropped +2B_k√κ·T_c term in Proposition C, an
    over-general "for every T", missing unlock horizons, a misattributed T^{1/4}, and a "0 failures" wording. All are
    fixed and logged in `reports/RCGP_TC0_ROBUSTNESS_THEORY.md` §8.

---

## 9. Deviations from the pre-registration (all disclosed in reports)

| Item | Deviation | Why | Effect |
|---|---|---|---|
| C0 | Tolerance 1e-12 → 1e-12 + η·4·eps·max\|logit\| after the first FAIL | The ±1e6 same-sign edge case rounded osc to 0 while TV = 5.8e-12 | Claim unchanged |
| C1/C2 | Pass rule fixed after the raw data, before the analysis | Config had no rule | Post-hoc; descriptive tests |
| C5 | Slope on mean \|dR\| | dR can be negative | Signed values also reported |
| C4 | η grid + {8, 32} | Smoke run: η ≤ 2 near-uniform at √β′ ≈ 6 | Added before the run |
| B1/B2 | T ∈ {128, 256}; corrupted cells added | Follow the spec smoke grid; the corrupted cells are where the claim lives | T = 128 rows reproduced bit-for-bit |
| C3 | Explicit CRN seeds instead of M2's salted `hash` | M2 was not reproducible across sessions | Sound pairing |
| Literature | Full citation search not done | No citation index in the session | No novelty claims |
| Proof audit | Self-audit only | No independent reviewer available | All theorems "unaudited" |

---

## 10. Infrastructure

- **Smoke rows in raw files (added in the final audit).** For A0–A3, B0, B1, C1, C2 and C4, `raw_results.csv` also contains the smoke-stage rows (column `stage == "smoke"`, seeds 0–4). Examples: A1 has 700 rows, 560 of them screening; C2 has 5600 rows, 4800 screening.
  - `a_analyze.py`, `b_analyze.py` and `c_analyze.py` drop the smoke rows before computing any statistic. `total_runs` and `seeds` in `status.json` count the screening stage only (seeds 100–119 or 100–129).
  - A4, A9 and B9 are smoke-only tests by design.
  - When re-analysing, filter on `stage != "smoke"`.

- **Local container:** 4 CPUs. Ran A0–A9, B0–B9, C0–C2, C4–C6 and the C7 clean helper (220 s).
- **Kaggle:** 3 accounts, CPU kernels with 4 cores, used for the heavy continuous-bump runs.

  | Job | Command | Runtime (s) |
  |---|---|---|
  | C3_p1 | `c3_paired_trajectory.py 4 C3_p1 512 1` | 6473 |
  | C3_p2 | `c3_paired_trajectory.py 4 C3_p2 512 2` | 9604 |
  | C3_p3 | `c3_paired_trajectory.py 4 C3_p3 128,256 1,2` | 4144 |
  | C7_p0/1/2 | `c7_continuous_bump.py 4 C7_pX 128,256 1,2 i/3` | 1603 / 1717 / 1933 |

  - Job scripts are in `jobs/kaggle/spec_v2/`. Each clones the public repo at a pinned commit and runs one command.
  - The launcher and watchdog is `tools/kaggle_ops.py`: push, status, fetch, and watch with a 10-minute queue →
    delete-and-re-push rule. No job queued long enough to trigger it.
- **Credentials** live only outside the repo (a session scratch file read via `BO_KAGGLE_ACCOUNTS`). They are never
  committed. The accounts' pre-existing kernels, unrelated to this project, were not touched.
- **Lesson:** T = 512 continuous runs are the bottleneck (≈ 2.7 h for d = 2 on 4 cores). Any extension to T = 1024
  should be sharded by seed, not only by d.

---

## 11. Open questions (ranked by value)

1. **Why is FC-RCGP-UCB with T_c := 0 robust?** We want a regret bound for an unknown FREQ adversary that uses the
   P-IMQ down-weighting, not Ψ(T_c). This is the single most valuable theory target, and it would subsume A.
   - *Answered in part (2026-12-15, `reports/RCGP_TC0_ROBUSTNESS_THEORY.md`).* It is robust only to far-outlier
     corruptions (Proposition C). It is not worst-case robust: three in-plateau corruptions give linear regret
     (Theorem B).
   - A Ψ-free bound exists for a known count (Theorem A).
   - Open: the unknown-count version, and an independent audit.
2. **In-plateau corruptions.** What is the minimax cost of corruptions with |c| ≤ L_T? This needs a lower-bound
   construction, possibly reusing phase-1 M1/M2 bump packing.
3. **Decaying influence.** Does any robust GP variant (forgetting, windowed, adaptive centre) have an influence that
   decays in t − s? This would make the C coupling bound and the B drift bound sublinear.
4. **GP-TS amplification.** Why does posterior sampling, but not UCB, show a growing corruption effect (C5 slope
   0.32)? This is a cleaner, narrower empirical-plus-theory question.
5. **Steering lower bound.** For any bounded-score hyperprior update, is Ω(C·ηD) nats of steering unavoidable? That
   would formalise B4.
6. **Case-1 E_conf under adversarial selection.** The Bayesian β′ is not justified when the adversary chooses
   which observations stay clean using f. The gap is already in RCGP-UCB's finite-domain theorem; it is worth a short
   note or a fix.

---

## 12. Recommended next steps

> **Update (2026-12-15).** "T_c := 0 is robust" was tested as a theorem: it is **false in the worst case** (three in-plateau corruptions give linear regret at every T; two suffice up to T ≈ 10^14.5). A Ψ-free known-count bound and a far-outlier-only robustness result were proved instead. See `reports/RCGP_TC0_ROBUSTNESS_THEORY.md`.

**Priority 1: write up the negatives.** Done as a draft: `reports/WORKSHOP_PAPER_MERGED.md` merges `reports/WORKSHOP_NOTE_SPEC_V2.md`
with phase 1's `WORKSHOP_NOTE_NEGATIVE_RESULTS.md`; finish its §13 checklist. The message is "the robust surrogate does the work".
Effort is low and the evidence is complete. Before submitting:

- complete the literature search;
- have an independent person audit the C0 proof, the C1 counterexample and the A T^{3/4} argument.

**Priority 2: the theory target in Q1.** Wave-0 style, with no experiments until a proof sketch exists:

- Start from Lemma 3 of RCGP-UCB, which bounds |μ^R − μ_uc| by C_w√(#corrupted)·σ_uc.
- Ask whether, for out-of-plateau corruptions, the bound can use the *actual* weight w(y) ≈ 0 instead of the
  supremum C_1.
- If yes, the T_c penalty only counts in-plateau corruptions, which links directly to Q2.

**Priority 3: a cheap experiment for Q4.**

- Setup: GP-TS vs GP-UCB vs RCGP-TS on the C5 grid, plus the continuous bump. Track the posterior-sample variance
  at the corrupted arm and the time to re-visit it.
- Cost: under 1 CPU-hour locally.
- Pre-register "RCGP-TS has no growing dR". If it holds, the amplification is purely a non-robust-posterior effect.

**Do not pursue:**

- more layering variants (A);
- DPD-specific prior selection (B);
- Gibbs or ε-floor policies (C);
- re-running C3 at larger T to "rescue" the sign. The variance grows with T, so the sign question is answered.

---

## 13. Reviewer checklist (weak points to probe)

1. **A.** Is the comparison fair to MS-FRCGP{u}? It uses the upstream practical β in every layer. A layer-specific
   practical width might do better. No theory guides that choice; it was not tried.
2. **A3.** Is the practical-plateau false-positive count (up to 124) an artefact of the data-dependent centre
   implementation? Compare with upstream `plateau_imq.py`, which our posterior matches to 3.8e-9.
3. **B.** The ORACLE "best fixed in hindsight" is chosen per seed. That is a strong comparator, and the
   1.1–1.76× gap partly reflects selection noise. Check against the per-cell (not per-seed) best fixed prior.
4. **B4.** The attacker's grid search (4001 points) may be suboptimal. A stronger attacker would make DPD look worse,
   not better.
5. **C3.** The pooled frozen rule mixes T = 128/256/512. Per-T, the d = 2, β-smoothness 1, T = 256 value-adaptive
   cell is strongly positive (13.25 [8.65, 18.3]). A reviewer may prefer per-T rules. Either way, the T = 512 cells are not significant.
6. **C4.** Holm is applied over 7 variants × cells. Verified on 2026-12-15: no Gibbs variant has a bootstrap CI
   upper bound below 1 against the best robust baseline, or against FC[0], in **any** cell, even without correction
   (`results/C4/aggregate_results.json`, keys `gibbs_vs_robust` and `gibbs_vs_FC0`). Holm hides nothing.
7. **C7.** Gibbs uses one uniform draw per round over 2112 candidates, with softmax(η·acq/Δ). The normalisation by Δ
   is our choice; another scale changes the effective temperature.
8. **Post-hoc rules (C1/C2)** and the **C0 tolerance change** must be mentioned in any write-up.
9. **Theory** is self-audited only. The T^{3/4} claim relies on Ψ(m) ≍ m κ/σ² being tight, which is an upper-bound
   argument plus a numerical illustration, not a lower bound for MS-FRCGP itself.

---

## 14. File map

| Path | Content |
|---|---|
| `handoff_v2/` | Spec (unchanged) |
| `reports/SPEC_V2_FINAL_REPORT.md` | Decision matrix and findings |
| `reports/WORKSHOP_NOTE_SPEC_V2.md` | Draft workshop note (superseded by `reports/WORKSHOP_PAPER_MERGED.md`) |
| `reports/WORKSHOP_PAPER_MERGED.md`, `reports/paper_figures/`, `experiments/paper_figures.py` | Merged paper (both phases) |
| `reports/RCGP_TC0_ROBUSTNESS_THEORY.md`, `results/TC0_THEORY/`, `experiments/rcgp_tc0_theory_check.py` | T_c := 0 theory: Theorem B counterexample, Lemma 1, Theorem A, Proposition C |
| `reports/MASTER_INDEX_ALL_SESSIONS.md` | Whole-chat entry point |
| `reports/SPEC_V2_RESEARCH_LOG_AND_HANDOFF.md` | This file |
| `reports/{A,B,C}_wave0/` | Wave-0 reports: prior art, proofs, counterexamples |
| `results/A0..A9, B0..B9, C0..C7` | Per-test artefacts |
| `results/C3_p1..p3, C7_p0..p2` | Kaggle shards (merged into C3, C7) |
| `results/C7/gpucb_clean.csv` | GP-UCB clean regret recomputed on C3 streams |
| `results/checks/` | Upstream RCGP cross-check |
| `src/bo_research/{core,corruption,baselines,budget_free,robust_prior,trajectory_stability}` | Engine and methods |
| `experiments/a_*, b_*, c*_*.py`, `report_util.py` | Drivers and analysis |
| `jobs/kaggle/spec_v2/` | Kaggle job scripts and job lists |
| `tools/kaggle_ops.py` | Kaggle launcher / watchdog |
| `tests/test_finite_engine.py` | 10 unit tests |

**Reproduce everything:**

```bash
pytest tests/test_finite_engine.py
for t in A0 A1 A2 A3 A4 A5 A6 A7 A8 A9; do python experiments/a_experiments.py $t 4; done; python experiments/a_analyze.py
for t in B0 B1 B2 B3 B4 B5 B6 B7 B8 B9; do python experiments/b_experiments.py $t 4; done; python experiments/b_analyze.py
python experiments/c0_softmax_tv.py; python experiments/c12_single_observation.py
python experiments/c3_paired_trajectory.py 4 C3_p3 128,256 1,2   # + C3_p1 512 1, C3_p2 512 2 (hours)
python experiments/c456_policy_comparison.py C4; python experiments/c456_policy_comparison.py C5; python experiments/c456_policy_comparison.py C6
python experiments/c7_continuous_bump.py 4 C7_p0 128,256 1,2 0/3   # + 1/3, 2/3
python experiments/c7_gpucb_clean.py
python experiments/c_analyze.py
python experiments/paper_figures.py
python experiments/rcgp_tc0_theory_check.py 4    # T_c := 0 theory checks (~3 min)
```

---

## 15. Other requests in this chat that are not part of this spec

On 2026-12-15 the owner also asked to "re-run GPTQ-1% Qwen in fp32 and with two 4-bit passes". **No GPTQ or Qwen code,
configuration, baseline or result exists in this repository or in this session's history.** The only Qwen-related
item seen was a pre-existing Kaggle kernel name on one of the provided accounts. It belongs to another project and,
per the rules, was not touched.

Nothing was run and no numbers are reported for that request. **The owner then dropped it ("Bỏ qua GPTQ", 2026-12-15).** To run it, a session needs:

- the repository or notebook of that quantisation project;
- the model id;
- the meaning of "1%" (calibration fraction? outlier fraction?);
- the baseline being re-run.
