# FRPE-RCGP — next directions (ready to run in batch in the next session)

**Next batch (priority):** D24 (mechanism control), D25 (sensitive alarm), D26 + D27 (median / CVaR rules and
tail-insurance variants), D22 (variants and other adversaries), then D23 confirmation; theory D12, D15c, D13.

## Status after the batch run of 2026-12-16

| Item | Status | Result / file |
|---|---|---|
| D1 R1 audit | **DONE: CONFIRMED-WITH-CAVEATS** (single independent agent) | `reports/R1_RGPPE_TIGHTENING_NOTE.md`: Cγ·log T holds if RGP-PE eliminates with the grouped width. It also found an error in RGP-PE's Eq. 10/50 (λ where √λ is needed; the bound as printed is violated for λ > 1). No prior Cγ result among 14 citing papers |
| D2 remove H | **PARTIAL** | `FRPE_D2_D5_THEORY.md`. H removed for polynomial γ (Matérn); SE still OPEN. Charging only C_h: NEGATIVE. Adapting to unknown C under FREQ: NEGATIVE (impossible) |
| D3 practical constants | superseded by D10 | — |
| D4 long horizon | F10 SETUP-DEPENDENT (frozen rule: FAIL); continued as F11, F13, F16 | `results/FRPE/F10, F11, F13` |
| D5 γ-dependent lower bound | **PARTIAL (proved for packings)** | R_T ≥ (C/8) sup ε M(ε): Ω(K C B) for independent arms; SE γ-dependence OPEN. Also corrected our wrong Cai–Scarlett transfer claim |
| D6 continuous domain | **PROVED** for SE and Matérn ν > 1; PARTIAL for ν ≤ 1 | `FRPE_D6_D8_THEORY.md` |
| D7 multi-cap | NOT RUN | gated, and pointless under FREQ given D2's impossibility result |
| D8 value-adaptive | P2 as stated: **NEGATIVE** (counterexample); repaired T1: **PROVED** with Z_VA ≤ 2Z | `FRPE_D6_D8_THEORY.md`. FRPE-Med is value-adaptive-proof by construction |
| D9 long-horizon ablations | NOT RUN | low value: F11 already isolates the median and the floor |
| D10 shrink Z_rep | **DONE: FRPE-Med** (median + exact order statistics + cap-tied floor) | `src/bo_research/frpe/median_variant.py`, `FRPE_ROOT_CAUSE_AND_FIX.md`. 1.3–3.2× better than FRPE in corrupted cells (1.2–1.4× clean), coverage 1.0; still 2–4.5× worse than FC[0] at T ≤ 5e4 (ratio falling) |
| D11 hybrid | **DONE (F14, F15). Its own PASS rule below ("ratio ≤ 1.5 on F11 cells") is NOT met: clean cells 3.2–5.6×.** The decaying-share hybrid matches FC[0] in corrupted cells at T = 5e4 (0.78–0.97×, CI includes 1), escapes the lock-out at every T; clean premium ≈ 3.2× | `src/bo_research/frpe/hybrid.py`, FRPE_ROOT_CAUSE_AND_FIX §8 |
| F13 crossover | **PARTIAL**: FRPE-Med beats FC[0] 3.2× at T = 5e5, C = 64 (CI [0.23, 0.46]); borderline at 2e5 | `results/FRPE/F13` |
| F12 lock-out | **PASS** | FC[0] and GP-UCB regret/T = 0.5 (linear); FRPE and FRPE-Med 0.0048–0.0091 at T = 5e4 (n = 3: ≈ 0.005; n = 8: ≈ 0.008–0.009) |
| D15 triggered hybrid | **WEAK-NEG**: clean premium 1.65–2.3× (was 3.2×); F12 PASS for T ≥ 1e4 (still locked out at T = 1e3, n = 8); F16 H2 WEAK-NEG (rbf 2e5 C=8 CI upper 2.84; rbf clean 2.31 > 2). **Disclosure:** D15's own PASS rule below (clean ≤ 1.5, corrupted ≤ 1.0) is stricter than the F16-H2 rule (clean ≤ 2, CI upper ≤ 1.5) that was frozen later; D15 fails its original rule too. Also the alarm almost never fires (F17/F20), so D15 ≈ a plain rc = 1 hybrid | FRPE_ROOT_CAUSE_AND_FIX §9, §9b, §10 |
| D21 full-horizon certifier (F20) | **WEAK-NEG (no gain)**: 1.03–1.14× the same hybrid; finalisation is not the bottleneck. By-product: D15 alarm fired 0/40 | FRPE_ROOT_CAUSE_AND_FIX §11 |
| D17 rc/ra sweep + alarm diagnostic (F17) | **WEAK-NEG**; diagnostic CONFIRMED (alarm 0% at C ≤ 8) | FRPE_ROOT_CAUSE_AND_FIX §12 |
| D18 donation (F17) | **WEAK-NEG / barely exercised**: dn = 4 fired in 2/10 clean seeds at rc = 5 (and hurt there); dn rows are confounded with cf = 1 (round-5 correction) | §12 |
| D19 60 seeds (F18) | **WEAK-NEG**: CI upper 1.63; per-seed median 1.87 → FC[0] heavy tail | §12 |
| D20 d = 2 (F19) | **PASS** (EXPLORATORY). **Deviation:** D20 below says "discretised 16×16" (K = 256); F19 ran K = 64 random arms in [0,1]² for runtime. A 16×16 grid run is still open | §12 |
| D16 30-seed confirmation | **PARTIAL (H1 PASS, H2 WEAK-NEG)**: FRPE-Med/FC[0] at 5e5, C=64 = 0.27 (rbf), 0.38 (Matérn), CIs < 1, also by per-seed median. The constant-schedule hybrid rc = 5 is 0.19–0.80× in corrupted cells by mean, but in rbf C = 8 only by mean (per-seed median ≈ 3), and at C = 64, T ≤ 2e5 the per-seed median is ≈ 1 (0.92–1.07) | `results/FRPE/F16`, FRPE_ROOT_CAUSE_AND_FIX §10 |

## New directions (added 2026-12-16)

### D11 [RUN] Hybrid "FC[0] + certified safety net" — DONE (F14, F15); own rule not met (see status table)

- Run FC[0] restricted to the certified active set A_h. Interleave FRPE-Med certification epochs, using their
  own fixed-design data only, on a fraction ρ_h of the rounds.
- Worst-case regret is ≤ (1 + 1/ρ)·FRPE-Med regret, so it escapes the lock-out.
- Average-case regret is about FC[0] on A plus the certification price.
- Caveat from D5: the certification price Ω(K·C·B) cannot be avoided in the worst case. So the hybrid can only
  beat FRPE-Med, not FC[0], on benign adversaries.
- PASS: F12 escaped AND ratio to FC[0] ≤ 1.5 on F11 cells.

### D15 [RUN + THEORY] Cut the hybrid's clean premium (≈ 3.2×) — (a) DONE: WEAK-NEG; (b) and (c) OPEN

- (a) Make the certification share data-triggered: certify at the minimal rate, and raise ρ only when the
  certified intervals disagree with FC[0]'s posterior.
  - Disagreement is computed on certifier data only, so its validity is untouched.
  - It is a valid one-sided test: in a clean world disagreement is rare.
- (b) Certify only the arms FC[0] actually plays, plus their kernel neighbours, rather than the whole active set.
- (c) A regret theorem for the hybrid: worst case ≤ (1/ρ̄)·FRPE-Med plus the FC[0] terms.
- PASS: clean ratio ≤ 1.5, corrupted cells ≤ 1.0×, and F12 escaped.

### D16 [RUN] Long-horizon confirmation of the hybrid and of FRPE-Med — DONE (F16; d = 2 part done as F19)

- Run 30 seeds at T ∈ {2e5, 5e5}, C ∈ {8, 64}, plus a second kernel family (Matérn-3/2) and d = 2.
- This turns F13 / F15 into a confirmatory result, Wave-4 style.
- About 1 h locally with 4 cores per 100 long runs. Use Kaggle (3 accounts, sharded) for 30 seeds.

## New directions (added after F16, 2026-12-16) — ready for the next batch

### D17 [RUN] Explain why D15 loses to the constant rc = 5 hybrid at long T — DONE (F17): WEAK-NEG, diagnostic confirmed
- Log per run: alarm time, certifier epochs completed, and |A_h| at the end.
- Hypothesis: the alarm fires late or never in a large share of corrupted seeds, so the certifier is starved.
- Grid: rc ∈ {1, 2, 3, 5} × ra ∈ {5, 10} × cells (5e4, 0 / 8 / 64) and (2e5, 8), rbf, 10 seeds.
- PASS: some (rc, ra) gives clean ≤ 2 AND every corrupted cell has CI upper ≤ 1.0.

### D18 [RUN + THEORY] Donate rounds to the certifier once its active set is small — DONE (F17): barely exercised (m = 4 reached only for rc = 5 in 2/10 clean seeds, where it hurt; the dn implementation also turns on cf = 1, so F17 dn rows are confounded with cf — round-5 correction); retry with m = 8 or a width trigger, without cf
- At 5e5 on rbf (F16), pure FRPE-Med (0.27×) beats every hybrid (≥ 0.40×). On Matérn it ties with the rc = 5 hybrid (0.38 vs 0.38).
- Proposal: when |A_h| ≤ m, or the certified width falls below the FC[0] width, raise ρ toward 1.
- Valid because the switch uses certifier data only, as in D15.
- PASS: 5e5, C = 64 ratio ≤ FRPE-Med's, and clean 5e4 ratio ≤ 2.5.

### D19 [RUN] Variance-stabilised baseline comparison for small C — DONE (F18): WEAK-NEG; per-seed reversal found → D26
- The F16 rbf 2e5 C = 8 cell fails H2 only through a heavy-tailed FC[0] baseline (CI [0.32, 2.84]).
- Re-run that cell with 60 seeds, and also report the median ratio and P(policy < FC[0]).
- This is a statistics check, not a method change.

### D20 [RUN, EXPLORATORY] Continuous d = 2 screen — DONE as F19 with K = 64 random arms (deviation), PASS
- D6 proved the continuous extension, so run a d = 2 grid (discretised 16×16) of FRPE-Med and the rc = 5 hybrid
  at T ∈ {5e4, 2e5}, C ∈ {8, 64}.
- Label it EXPLORATORY: Wave 3 stays formally gated by G6.

### D21 [RUN] Full-horizon certifier budget for the hybrid (audit finding, 2026-12-16)
- With budget ≈ 2·rc·√T, the certifier finalises early and freezes its active set (714 of 1414 pulls used at
  T = 2e4).
- Flag `cf=1` builds it with budget T at the same share schedule. Grid F20: DONE, WEAK-NEG (no gain).
- PASS: corrupted regret below the same hybrid without cf (F16 seeds 0–9), clean cost ≤ 1.2×.

### D22 [RUN] Variants required by the graded-verdict rule (OPERATING_RULES §6) for WEAK-NEG directions
- (a) D15 alarm on the played arm only (more sensitive), and (b) an alarm with hysteresis.
- (c) Median-of-means certifier, for a smaller repeat floor.
- (d) Estimated-C floor with doubling on alarms: EXPLORATORY, not valid under FREQ (D2).
- (e) Hybrid and FRPE-Med under oblivious, value-adaptive and ADD adversaries, and K ∈ {64, 128}. A weak result
  may be adversary-specific.
- PASS per variant: corrupted ≤ 1.0× FC[0] with CI upper ≤ 1.2, and clean ≤ 2×.

### D23 [RUN] Confirmation of the best combined hybrid
- Note after batch 3: dn and cf had no effect (F17, F20). So "best combined" means choosing rc per horizon, and
  this item should run after D26/D27 re-state the rules.
- Best (rc, ra, dn, cf) from F17 and F20; 30 seeds; rbf + Matérn; cells as in F16; Kaggle.
- PASS: corrupted ≤ 0.8× FC[0] (CI upper < 1) in ≥ 4 of 6 corrupted cells AND clean ≤ 2×.

### D24 [RUN, HIGH PRIORITY] Control: is the hybrid's gain forced exploration or certification?
- F20 and F17 show the certifier eliminates very little (active 4–32 of 32) and the D15 alarm almost never fires.
- Control policies, same seeds as F16:
  - (a) FC[0] + the same certifier pull schedule, *without* restricting FC[0] to the active set;
  - (b) FC[0] + uniform forced exploration at the same share;
  - (c) the hybrid as is.
- Cells: F16 rbf cells, 10 seeds.
- Rule:
  - if (a) ≈ (c) (CI of the ratio contains 1 in every corrupted cell), the mechanism is forced exploration;
  - if (c) < (a), restriction matters.
- Either outcome is informative: no FAIL possible, only a mechanism verdict.

### D25 [RUN] A sensitive alarm (timing only, so any statistic is allowed)
- The alarm only changes *when* certifier queries happen, so it need not be a valid test.
- Candidates:
  - FC[0]'s own P-IMQ weight deficit on the played arm;
  - disagreement between the per-arm median and the FC[0] mean at a 1σ level;
  - a CUSUM on residuals of the played arm.
- PASS: the alarm fires in ≥ 80% of C = 64 runs and ≤ 10% of clean runs, and the clean ratio is ≤ 2.

### D26 [METHOD] Report mean, median and P(better) in every frozen rule
- Found in round-3 verification: rbf small-C cells have a heavy-tailed FC[0]. There, the ratio of means and the
  per-seed view disagree (mean 0.39 vs median 3.0).
- From now on every hypothesis states its rule on the mean ratio AND on the median per-seed ratio, and reports
  P(policy < baseline) and an upper quantile (CVaR 90%) of regret.
- The robustness story for small C is "tail insurance". This needs its own frozen rule: CVaR_90(policy) <
  CVaR_90(FC[0]).

### D27 [RUN] Variants of the hybrid that keep the tail insurance but cut the typical-case cost at small C
- (a) rc schedule ∝ estimated FC[0] instability, using FC[0]'s P-IMQ weight deficit (timing only, so valid).
- (b) rc = 5 for T < T0 then rc = 1 (front-loaded certification).
- (c) The hybrid with FC[0] replaced by GP-UCB.
- PASS: CVaR_90 ≤ FC[0]'s AND median per-seed ratio ≤ 1.5 in rbf C = 8 cells.

### D12 [THEORY] Gap-proportional sampling inside epochs

- The design would depend only on the previous epoch's fixed estimates, which keeps the fixed-design argument.
- Goal: remove cause C, the uniform play over near-optimal arms.

### D13 [THEORY] Tight bound on the certification price for SE kernels

- D5 is open for SE: Ω(C·B) vs Z·C·γ·H.

### D14 [RUN] Per-arm cumulative-median intervals

- Use the noise-tape argument with a union over n ≤ T, intersected with the epoch-local intervals.
- This is valid; the expected gain is moderate.


Date: 2026-12-15.

Owner rule: the next session runs these in batch, without stopping to ask. Ask the owner only about environment
problems or extra Kaggle accounts.

Ordering:
- Items marked **[RUN]** have an exact command or a ready grid.
- Items marked **[THEORY]** are paper work.
- Every item lists its pass/fail rule up front (spec 05 philosophy).

## D1 [THEORY] Independent audit of R1 (RGP-PE Cγ^{3/2} → Cγ·log T)

- **Why.**
  - If R1 is correct, it improves every corrupted-sample upper bound in Cai–Scarlett's Table 1.
  - We checked that it does not contradict their lower bound (FRPE_THEORY §Literature).
  - It is the highest-value and lowest-cost item.
- **Task.**
  - Re-derive RGP-PE Lemma 2 from the supplement.
  - Replace the per-point Cauchy–Schwarz C√u_h/(λu_min) with the grouped bound
    ‖Φ̃ᵀ(I+Φ̃Φ̃ᵀ)⁻¹ d‖ ≤ ‖d‖₂.
  - Redo the epoch sum, with damaged epochs handled as in T1.
  - Also search 2023–2026 citations of RGP-PE (Semantic Scholar "cited by") for an existing Cγ result.
- **PASS.** A full proof, read line by line by a second agent with no shared context.
- **FAIL.** A concrete counterexample, or a step that needs ψ- or n-dependence that breaks it.
- **Output.** `reports/R1_RGPPE_TIGHTENING_NOTE.md`.

## D2 [THEORY] Remove the H = ⌈log₂T⌉ factor (epoch-adaptive cap)

- T1 charges C_cap in every epoch.
- Idea: charge the observed corrupted mass. Under FREQ it is hidden, but the cumulative out-of-plateau count is
  observable and lower-bounds it.
- Alternative: a doubling trick on C_cap with the elimination certificate.
- **PASS.** R_T = Õ(β√(γT) + Z·C·γ) without H.

## D3 [THEORY + RUN] Practical-constants variant with a theorem

- Negative result (re-measured from F1 by script): the last-epoch theory width is 6.8–10.4 in clean cells and
  21–202 with C = 1–8 at T ≤ 512. Few arms are eliminated (final active 51 of 64 at T = 512 and 36 at T = 2048 in F7; 62 of 64 in F1 at K = 64), so FRPE is close to
  uniform play. An earlier version said "≈ 25–30, nothing is eliminated".
- **Directions.**
  1. Data-dependent widths: an empirical-Bernstein version of P2 using the observed pseudo-variances.
  2. Smaller Z_rep: the sharp bound min(A1√C, σA2·C/√(n−C)) in `replication_dilution.sharp_bound` is far smaller
     once n ≫ C. Prove the epoch confidence with the sharp form.
  3. A tighter δ split: union over arms × epochs instead of log(2H/δ) with RKHS-wide β.
- **RUN.** `python experiments/frpe_finite_screen.py F1 4` with the policy `FRPE[C,practical]` (already in the
  code) versus FC[0]. Report this as EXPLORATORY: no theorem covers it yet.
- **PASS.** Clean ratio ≤ 1.15 and in-plateau gain versus FC[0] in ≥ 2 families.

## D4 [RUN] Long-horizon mechanism check

F10 has been **run: SETUP-DEPENDENT (frozen rule: FAIL)** (FRPE / FC[0] = 5.1–8.5 corrupted, 11.8–12.2 clean, at T ≤ 5e4). Lower priority now. Only rerun after D3 shrinks
Z_rep, because Z ≈ 25 (F10: 25.0–25.4) makes the width 192–330 at C = 64.

- Grid: T ∈ {1e4, 5e4}, K = 32, C ∈ {0, 8, 64}, r = 0.5 in-plateau, 10 seeds.
- Command:

  ```bash
  python experiments/frpe_finite_screen.py F10 4
  ```

- Next step, on Kaggle: T ∈ {1e5, 1e6} with K = 32, which is where T2's cap becomes non-zero (cap = 2 at 1e5, 6 at
  1e6).
- Kaggle: the 3 accounts are in the scratchpad accounts file. Use them in parallel with 1 grid shard per account.
- **PASS.** FRPE[C,KNOWN-CAP] beats FC[0] (paired 95% CI) at C = 64 and clean ratio ≤ 1.15 at some T.

## D5 [THEORY] γ-dependent FREQ lower bound for in-plateau count corruption

- T3 gives only Ω(C·B).
- Construction to try: M-bump packing (Cai–Scarlett §4.6), with the adversary silencing at most C pulls in total
  while any bump is queried. With bounded per-round magnitude it needs C ≥ M pulls to hide all bumps.
- Target: Ω(C · something(γ)) or a proof that Ω(C·B) is tight up to logs for FREQ.
- Harness: `experiments/frpe_lower_bound.py` (extend to an M-bump packing).

## D6 [THEORY] Continuous domain

- Use a covering argument: an ε-net of size N(ε), discretisation error B·Lip·ε, and γ for the net.
- Then Wave 3 (Forrester, Branin, Hartmann6, M1 bumps, T ∈ {300, 1000}) is runnable as generalisation evidence.
- Gated behind the finite-arm empirical gate, which **was not met** this session.

## D7 [RUN] Multi-cap adaptation (T4) / MABO

- Only after D3 or D4 passes.
- Run FRPE copies with caps {0, 1, 2, 4, …, C_max} and a corralling or model-selection master (spec 07).

## D8 [THEORY] Value-adaptive adversary

- The current proofs need a query-adaptive adversary that does not see ε_t (P2's predictable clean indicator).
- Check whether the indicator can be made predictable when c_t depends on ε_t. The adversary class
  `FreqPlateauTargetValue` already exists for tests.

## D9 [RUN] Ablation sweep on long horizons

- Once D4 shows a gain, rerun F5 (ablations: no P-IMQ, equal average, no repeat, no rare switch) at T = 5e4.
- Goal: attribute the gain.

## D10 [THEORY] Shrink Z_rep (the empirical bottleneck)

- In F10 the corruption allowance Z·C/√n dominates the width; Z_rep ≈ 25 in F10 (24.1 at T = 512) comes from √2·A1 with A1 ≈ (L+B)/σ.
- Ideas:
  1. Use the sharp per-arm bound σA2·C/√(n−C) once n ≫ C. Its constant is σA2 ≈ (L+B)/(2σ), smaller by about 2√2.
  2. A smaller plateau L via a per-epoch centre from the previous epoch's μ. This is the A2-style centre; the
     proof must handle centre error.
  3. A median-of-means or trimmed aggregation per arm: each corruption then costs O(σ), not O(L), once n ≥ 4C.
     **This looks most promising.** It needs a new P1 and makes the corruption cost σ·C/n instead of L·C/√n.
- PASS (theory): the allowance constant is ≤ 3σ-units. PASS (empirical): F10 FRPE ≤ FC[0] at C = 64.

## Batch plan for the next session (historical: this was the plan for batch 2, now done)

1. D1 + D2 + D5 + D10 theory, in parallel sub-agents.
2. D4 on 3 Kaggle accounts, in parallel shards.
3. D3 locally.
4. D9, conditional on D4.
5. D6 / D7, only if gates pass.

## Nối tiếp V3 — CR-KPE, known cap trước và unknown-cap frontier sau (2026-12-17)

Nền audit: `0ce5c21f431ff538bc4f765da5d8fd106de02535`. Chi tiết: [Research Execution Specification V3](./BO_CRKPE_RESEARCH_EXECUTION_SPEC_V3.md). **Chưa có verdict benchmark mới của CR-KPE.** Đọc `OPERATING_RULES.md`; không rerun báo cáo cũ. Ghi progress %, logs vào results. Không chỉnh nấc frozen PASS để biến miss thành thắng.

| ID | Wave / phụ thuộc | Việc cần làm | Điều kiện ra wave sau |
|:--|:--|:--|:--|
| CR0-AUDIT | 0, song song | Dùng artifacts đã có, đọc unit tests và audit SHA; xác nhận fixed cap tách khỏi actual; soát F0 ADD không chạy do thiếu distribution | PASS schema/harness; tái dùng F12/F16/F18/F19 raw |
| CR0-NOV | 0, song song | Novelty ledger: Matérn \(\nu>1\), clean noise Gaussian, FREQ-VA; chống collision với RGP-PE, RCGP, Robust Zooming, Clip+CW, Janz et al. | Định danh phần mới hoặc thu hẹp theorem; không claim first |
| CR0-UP | 0, song song | T1–T3 clipped KRR, uniform λ MIG, T5 code audit | Review proof và phản ví dụ |
| CR0-LOW | 0, song song | T4 bump + Gaussian reflection/cap; T6 hậu giao chỉ sau proof cốt lõi | PASS lemmas ở đúng model, không chuyển sang QA |
| CR0-IMPL | 0, đợi config/model thống nhất | Draft exact float64 prototype, count protocol, S1–S14, replay sharded | Không leak, unit tests và audit chạy xong |
| CR1-PILOT | 1, sau CR0 | Benchmark mới chỉ những fixture chưa có (fixed public cap across actual, Matérn λ curve, matched baseline). Kiểm D24 bằng mask/no-mask cùng cadence trước khi tune | Freeze manifest hoặc WEAK-NEG + biến thể |
| CR2-BLIND | 2, sau pilot/freeze | Holdout độc lập, matched Clip-K-CW-OFUL, FRPE-Med và λ=1; only long shards nếu profiling đạt | Kết quả, proof, độ tái lập; verdict theo nội quy |

Nếu WEAK-NEG: **V-A** signed contrast giữ λ, PASS giảm median width ≥15% và coverage đạt S11; **V-B** clipping bằng certified interval từ epoch trước, PASS clean paired regret giảm ≥0,01 trên ít nhất một cap dương và coverage đạt S11; nếu λ là nguyên nhân trực tiếp, **V-C** soft-λ gắn nhãn heuristic, không nhận theorem. Mở thêm một regime có lý do và giữ frozen holdout riêng. Chỉ gắn FAIL sau ratio ≥2 + CI loại 1 ở tất cả regimes nhắm tới, hai variants thất bại, và audit code sạch. Tiếp tục tự động khi dependency cho phép.


### CR-KPE CPU status (2026-12-17)
See [executed pilot](./BO_CRKPE_CPU_PILOT_2026-12-17.md) and [Wave 0 proof audit](./BO_CRKPE_WAVE0_REVIEW.md). Fresh Wave 0/early exploratory pilot: 19 tests pass, 1,344 + 384 rows, no engine failures. Signed widths improve the scalar baseline; CR-KPE still loses to same-cap Clip-K-CW-OFUL. Tested signed archive and soft λ on new seeds, K=32; research grade WEAK-NEG versus full comparator, no FAIL. Do not repeat these pilots or open blind runs yet.
- **CR1-GAP-DESIGN:** before responses, choose from two frozen candidate schedules on the active set (MVR, width-directed contrast design); preserve an MVR fallback and prove no regression of the deterministic conservative width used in T3. Register PASS for median signed width reduction ≥15% at fixed public cap and no worse S11; track CPU overhead separately. Run before allocating long cross-instance grids.
- **CR1-POOLED:** sketch a predictable multi-epoch full-ghost confidence proof with a single global top-C budget; start with exact finite design replay and explicit clipping. Compare per-epoch discard vs pooling, same policy information. PASS only if proof audit and S1–S14 work, then investigate a paired clean penalty reduction ≥0.01 at positive cap without extra coverage failures. No self-normalization on a post-selected clean subset.
- **Compute:** cloud CPU first; use Kaggle long independent shards after proof/nonvacuity gate and measured wall-time benefit. No GPU for the current scalar NumPy pipeline, unless a batched implementation beats CPU on a fair replay.

### CR1-GAP-DESIGN executed (2026-12-17)
[CPU, Kaggle and transfer report](./BO_CR1_GAP_KAGGLE_AND_TRANSFER_2026-12-17.md) and [fixed-design witness modulus](./BO_CR1_FIXED_DESIGN_MODULUS.md). CR1 signed-width frozen gate missed (0% median vs 15%), despite coverage pass and 94/160 regret wins vs MVR. Keep exact hard fallback and do not declare FAIL. The leader-heavy alternative PCCE-R is a stronger cumulative candidate: +13.98% lower mean regret vs same-cap Clip-K-CW on 192 fresh paired cases, but external SGLang terminal choice regresses. Both Kaggle CPU jobs completed privately; one oracle diagnostic and one preassigned replication shard. No blind G3.
- **CR2-CUM:** pre-register PCCE-R on unseen synthetic clusters, explicit near ties and adaptive in-range corruption. Compare same information and charge rates. Separate terminal and cumulative metrics even if a result looks favorable.
- **CR2-TERMINAL:** robust budget-aware final verification/targeted allocations; require certificate shrinkage relative to observed transfer range. Replicate on unused configuration partition seeds and unexamined workloads. Do not retrofit the development dataset.
- **CR2-WITNESS:** audit exact fixed-design dual lower and weighted-count solver; compare optimal-witness/ordinary KRR under identical schedules, then signed-width objective under budget-preserving schedules. A pure clipping-box envelope is not a confidence lower or an actual regret reduction.
- **CR2-COUNT:** certified saturated indices can potentially reduce *remaining* corruption budget and shrink signed support. Use all ghost weights; test no-saturation regime as negative control. Freeze evaluation before expansion.

### CR1 retry V2/V3 executed (2026-12-17)
See [CPU/Kaggle retry and diagnosis](./BO_CR1_GAP_RETRY_CPU_KAGGLE_2026-12-17.md). New matched retry used 576 policy runs and 3,840 blocks across cloud and two private Kaggle CPU shards. V2/V3 equal-profile signed-width gains were 0.03075% and 0%, below the unchanged 15% target. S11 passed; no profile median regret ratio ≥2; **WEAK-NEG, not FAIL**. Do not rerun this matrix for a different verdict.
- **CR1-R-WITNESS:** isolate estimator effect on MVR counts with feasible dual/primal checks, then compare the count designs at equal optimized witnesses; design benefit must remain beyond witness choice. Use nuisance/asymmetric controlled fixtures and new seeds instead of saturated plateau-only.
- **CR1-R-SIGNED-MARGIN:** optimize a predicted one-sided robust LCB using data only from completed blocks. Match oracle-after-the-fact and realizable metrics separately, keep global conservative MVR fallback and predeclare the targeted geometry. Gate on improved useful directional certifications and unchanged coverage, then evaluate regret.
- **CR1-R-IDENTIFIABILITY:** apply the noiseless deletion contrast projection control and exact small-design enumeration to mark when allocation cannot improve the chosen estimator, rather than using one topology as evidence against all designs. Keep the G3 holdout closed until a useful mechanism clears its independently registered gate.

### GAP-VERIFY decision-first roadmap (2026-12-17)
See [the mathematical roadmap and finite fixture](./BO_CR1_GAP_DECISION_ROADMAP_2026-12-17.md). Focus on terminal certification relative to MVR plus the same witness family; this is a new mechanism gate, not a substitute metric for the old width gate.
- **Wave 0:** crossed counts/witness ablation, exact bounded-noise distinguishability reference, and pre-block signed margin with unchanged MVR guard. Alternate variant: sensitivity-penalized margin on previous-data predictive bounds; never give future latent tape to the policy.
- **Wave 1:** fresh paired panels only after the mechanism controls; primary endpoint is certified ε-optimal rate at equal T. Proposed pilot gate: +10 percentage points in the intended geometry with paired CI lower endpoint >0 plus S11, as detailed in the roadmap.
- **Wave 2:** unseen kernel/transfer confirmation after the gate. If the method does not sustain a gain after witness controls, develop the fixed-design modulus and shared-budget rank/witness certificate instead of a new width sweep.

### PCCE-R terminal verification: decision and sealed next wave (2026-12-17)

Two different mechanisms were tested: replacing 128 final actions with targeted reads, and a passive simultaneous sign-test postprocessor with unchanged native PCCE-R trajectory. Neither produced a certified switch in its first development pilot. Keep **WEAK-NEG → VARIANTS**, not FAIL; neither the old cumulative result nor the unsuccessful terminal variants establish a paper-ready Pareto claim.

- **Power-first design:** Before a new policy run, count eligible challenger/default disjoint reads in saved histories and set a finite power target at predeclared (C, gap/σ). Exact one-look calculations apply only to an edge and read count fixed before a fresh block; use anytime simultaneous evidence for a post-selected edge on adaptive histories. Do not compute a pooled fixed-n Binomial p-value when n is driven by observations. Compare predictable one-edge spending vs clipped Gaussian magnitude evidence with one global cap. Require a positive recovery control and a no-power abstention control. For active verification, retain and charge the suffix inside the same horizon; compare to same budget PCCE-R, Clip and same-prefix/no-verification, report terminal and cumulative separately. For a passive method, require exact action hashes unchanged and disclose recommendation abstentions and power; no cumulative gain is possible by construction.
- **Synthetic gate:** New repeated seeds only after controls, same public cap and budget, clean plus late in-range query-aware and value-aware replacements. Paired clustered upper 95% bound for terminal simple-regret difference vs stock below zero; cumulative raw scale must be prospectively declared noninferior, never repurpose a tie/zero-switch row as a win. If future pass is confined to a single design/horizon or cap, report SETUP-DEPENDENT. Do not repeat published grids to seek a better verdict.
- **Sealed transfer after the gate:** Old SGLang signal was panel-driven: PCCE-R beat Clip in 14/54, 5/54, 54/54 cumulative pairs by panel; omitting the last panel reverses the mean cumulative effect to +0.0393245 normalized regret. Old terminal throughput/4096 simple regret .016029 vs .011454; top-1 128 vs 145/162. No causal attribution to panel identity. Exclude original nine workloads and their families before selecting held-out workloads; if <12 disjoint family blocks remain, report finite-table effects only and acquire a second benchmark. Choose 24 metadata-only hash-selected workloads, six independently salted K24 panels (disjoint within workload where feasible; log overlap), four fresh shared seeds 62041–62044 and three declared replacement modes (1,728 pairs per comparison). Lock policy/config/margins and split digest before opening outcomes. Weight workloads equally and cluster inference by family; report leave-one-panel-out. Co-primary: terminal paired upper one-sided 95% endpoint <0 vs stock, cumulative paired upper endpoint ≤+0.005 in T-normalized throughput/4096, plus same-cap Clip secondary. Do not open held-out outcomes before the synthetic gate or tune on them afterward.

### PCCE-ICO: clean opportunity cost of hard-corruption terminal verification
[Proof sketch, Gaussian boundary, analytic indirect-probe control and deployment gates](./BO_PCCE_ICO_INFORMATION_COST_2026-12-17.md). Prioritize exact two-arm KS shared-cap comparator and predictive multi-epoch witness over another tail-budget sweep. Freeze sample-power and protected-opportunity budget before new paired seeds. T1 combines adaptive clean-reference KL and TV constraints; T2 matches order and the separated two-arm fixed-design phase boundary, not general kernel minimax. Holdout stays closed until proof/arithmetic and fresh synthetic gates pass.

### After PCCE-ICO Wave 0: independent follow-up tracks
[Completed experiments and next gates](./BO_PCCE_ICO_WAVE0_2026-12-17.md).
- **ICO-DELETE:** include concentration of Gaussian information as a mandatory no-power check. On a fixed schedule, put d_t=(μ_θ,t−μ_θ',t)/σ. Two budget-C adversaries can replace on disjoint fixed sets, erasing up to 2C slots with largest d_t², and make those marginals agree. The untouched product-Gaussian TV is 2Φ(√Σ_remaining d_t²/2)−1; necessary for δ-correctness against that pair: Σ_remaining d_t²≥4[Φ^-1(1−δ)]². This is a necessary fixed-schedule screen, not a deployable confidence certificate. Both separate expectation gates T1 can pass while this screen fails. Before any larger run, add stealth no-power and distributed-information positive controls, and compare against exact likelihood/finite-hypothesis witnesses when available.
- **ICO-TAILED:** equal total T and same-cap PCCE/MVR/Clip; vary late, early and partial in-range replacements independently. Do not infer larger cap from late error. Tune only on development cases; holdout stays closed until an independent fixed gate. Do not reuse the already reported rows or pool counts between different protocols.
- **ICO-EARLY:** evaluate clipping-vs-tail tradeoff of immutable witness accumulation; freeze weights before reactions, split confidence across witness banks, keep copy of exact reference fallback. Compare at least the last-block fixed-endpoint method and an anytime same-budget method, reporting actual switches separately from merely tighter coverage. Reuse saved pilot traces wherever the claimed estimator can be checked offline without refitting weights from current data.

- **ICO-ADAPTIVE-DELETE:** for any fixed per-arm integer quota k_a with Σk_a≤C, the alternative may output simulated reference draws for its first k_a visits to arm a, then output its own clean draws. The exact clean-reference adaptive KL is Σ_a E_{θ,clean}[(N_a−k_a)_+] KL_a (chain rule on visited prefixes); uniform δ correctness requires ≥kl(1−δ,δ). Do not replace the expected positive part by (EN_a−k_a)_+ or trim the largest *realized* shifts and call it adaptive. Test the resulting occupancy-tail screen against the fixed-design erosion audit and the existing T1 constraints.

### PCCE-DIFF-RANK: compare outcomes, not absolute reward levels
[New proof, controls and power budget](./BO_PCCE_ICO_RETHINK_DIFF_RANK_2026-12-17.md). Run independent next mechanisms together without opening holdout: (A) matched-pair exact sign with d=0 vs prospectively picked cutoff on unchanged PCCE-R trace, preserving shared cap and no-power abstention; (B) same-cap arm-level RESIDUAL-RANK with outward interval inversion vs signed KRR and pre-centered raw clipping; (C) small composite-model oracle on the edited-type graph vs robust exact log-likelihood, only if small feasibility audit passes. Do not reuse terminal outputs to pick thresholds. Use matched realized false-switch budget and counts; only open large holdout after live terminal improvement, not a modest certificate gain in Gaussian replays.

### Matched trajectory follow-through: no passive terminal switches
[Results, exact finite oracle and next gates](./BO_PCCE_ICO_MATCHED_TRAJECTORY_FOLLOWUP_2026-12-17.md). No passive DIFF-RANK terminal switches across 720 fresh trajectories and none from residual/KS intersection in 72 separate fresh cases. Root causes were insufficient paired reads, shortlist omission, and power; keep WEAK-NEG, not FAIL. Next compare feasibility-aware shortlist and read allocation under unchanged T/cost cap, with honest underpowered controls. In parallel calibrate the shared-C KS/residual certificate at matched confidence and validate deterministic graph rules on small composite scenarios; the MILP positive is finite-model, not BO. Uncompressed SHA receipts for raw JSONL can be checked after gunzip inside a fresh output folder. Holdout stays sealed.
