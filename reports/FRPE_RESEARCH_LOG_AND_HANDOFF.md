# FRPE-RCGP — research log and handoff (spec `handoff_v3/`, run 2026-12-15, extended to 2026-12-16)

**Start with `reports/FRPE_COMPLETE_HANDOFF.md`**: the whole FRPE line in one file. This log keeps the gate
decisions, the scoreboard, the code mapping and the deviations.

Branch: `claude/dazzling-hawking-e8usvk`.

Related reports:
- `reports/FRPE_THEORY.md`: proofs, SELF_AUDITED_ONLY.
- `reports/FRPE_PRIOR_ART.md`
- `reports/FRPE_NEXT_DIRECTIONS.md`

Labels used:
- **ORACLE**: the policy is given the true C.
- **KNOWN-CAP**: FRPE is given C_cap = C_true, which is the theorem's assumption.
- **EXPLORATORY**: not covered by a theorem.

## Gate decisions and results (G0–G10)

All numbers come from `results/FRPE/<test>/`, each with `config.json`, `raw_results.csv`, `status.json`,
`test_report.md` and figures. The theorems are **SELF_AUDITED_ONLY**.

### Scoreboard

| Test | Status | Key evidence |
|---|---|---|
| S0 upstream equivalence | PASS | mean diff 3.4e-13, variance diff 4.6e-15 vs EZZERG/RCGP @68bd978 |
| S1 A1/A2 envelopes | PASS | closed form dominates a 2e5-point grid on [1e-12c, 1e12c] |
| S2 Replication-Dilution | PASS | 49,770 cases, 0 violations, 6,400 all-corrupted; max ratio 0.70 |
| S3 precision aggregation | PASS | grouped = individual posterior to ≤ 1e-9 |
| S4 clean coverage | PASS | 0/60 misses; max ratio/β = 0.50 |
| S5 in-plateau dilution | PASS | normalised bias slope −0.5 in n (= C/√n envelope) |
| S6 far outliers | PASS | slope ≈ −0.58…−0.60; no numerical failures up to 1e8·L |
| S7 rare-switching invariants | PASS | n_min, determinant-switch and active-set invariants; plan independent of rewards |
| S8 logger leakage | PASS | replay bit-identical; logger unreachable |
| F0 harness | PASS | 600 runs |
| **F1 main screen r = 0.5** | **SETUP-DEPENDENT** (frozen rule: FAIL at T ≤ 512; recovered at T ≥ 2e5 by FRPE-Med) | 18,000 runs. FRPE[C,KNOWN-CAP] mean regret over all cells: C=0 157.6, C=8 185.0. FC[0]: 27.6 and 72.8. Clean ratio ≫ 1.15 |
| **F2 r ∈ {0.1, 0.9}** | **SETUP-DEPENDENT** (frozen rule: FAIL) | 4,800 runs; same pattern |
| F3 magnitude stress (r = 1.1…1e8) | PARTIAL (frozen rule "finite, no failures": PASS; hypothesis part "not worse than FC[0]": refuted, 1.3–8.7×) | FRPE stays finite but is **worse than FC[0]** at every magnitude. FC[0] neutralises huge outliers (e.g. K=64 rbf r=1e4: FC[0] 27, GP-UCB 503) |
| F4 adversary information | INCONCLUSIVE (descriptive) | FRPE is insensitive to adversary type (215.4 vs 215.6), as the predeclared plan predicts. Still worse than FC[0] |
| F5 ablations | INCONCLUSIVE (descriptive) | **Mechanisms behave as designed, inside an algorithm that loses:** (a) removing P-IMQ = equal averaging = base at r = 0.5 (in-plateau weights are flat), but at r = 1e4 regret goes 215 → 392; (b) removing repeats or rare switching: 197 → 332 (mean of the two r = 0.5 cells; per cell 179/215 → 302–304/360–361) |
| F6 dimension / horizon | INCONCLUSIVE (descriptive) | d = 6, T = 1000: FRPE[C,practical] 326 vs FC[0] 343 (mean over C ∈ {0, 4}; per cell: C = 0 282 vs 341, practical better; C = 4 371 vs 346, FC[0] better). Elsewhere FC[0] better or tied. RGP-PE worst at d = 2 (730) |
| F7 budget-free cap | PASS (**trivially**) | cap = 0 at T ∈ {512, 2048}, so only C = 0 cells are covered; coverage there = 1.0. **Uncovered cells (C_true > cap) lose coverage: 0.42–0.48**, so the in-plateau adversary does break the confidence set once the Δ term is missing (the theory predicts this; it is not a theorem violation) |
| F8 FREQ lower bound | PASS | count ≤ C always; first-C actions identical across instances; max_j regret ≥ CΔ/2 in every cell (1,440 runs) |
| F9 runtime | PASS | no failures as K grows |
| F10 long horizon (extra) | **SETUP-DEPENDENT** (frozen rule: FAIL) | FRPE / FC[0] = 5.1–8.5 in corrupted cells, 11.8–12.2 in clean cells, at T = 1e4 and 5e4 (see below) |
| **F11** FRPE-Med screen (batch 2026-12-16) | WEAK-NEG → VARIANTS (frozen F1 rule: FAIL) | FRPE-Med / FC[0] = 3.5, 4.5 (T = 1e4); 2.5, 2.0 (T = 5e4). 1.3–3.2× better than FRPE in corrupted cells, 1.2–1.4× in clean cells; coverage 1.0 |
| **F12** lock-out stress | **PASS** | FC[0] and GP-UCB regret/T = 0.5; FRPE, FRPE-Med and the hybrids 0.0035–0.0141 at T = 5e4 (n ∈ {3, 8}) |
| **F13** crossover | **PARTIAL** | C = 64: FRPE-Med / FC[0] = 0.73 [0.52, 1.04] at T = 2e5; **0.31 [0.23, 0.46] at T = 5e5** |
| **F14** hybrid, constant ρ | INCONCLUSIVE | ρ = 0.1: corrupted cells 0.94–1.31× FC[0] (CI includes 1); clean 3.3–4.4× |
| **F15** hybrid, decaying ρ (rc = 5) | INCONCLUSIVE | T = 5e4: C = 8 0.97×, C = 64 0.78× [0.50, 1.11]; clean 3.2× |
| **F16** 30-seed confirmation (rbf + Matérn-3/2, 1440 runs) | **PARTIAL** | H1 PASS: FRPE-Med / FC[0] at 5e5, C = 64 = 0.27 [0.20, 0.38] (rbf), 0.38 [0.28, 0.52] (Matérn). H2 WEAK-NEG → variants F17/F18/F20: D15 rbf clean 2.31 > 2, rbf 2e5 C = 8 CI upper 2.84. Hybrid rc = 5: 0.19–0.80× in corrupted cells |
| **F20** D21 full-horizon certifier (80 runs) | WEAK-NEG (no gain) | 1.03–1.14× the same hybrid; D15 alarm fired 0/40; certifier active set 4–32/32 → control D24 |
| **F17** D17 sweep + D18 donation (400 runs) | WEAK-NEG | No variant meets clean ≤ 2 AND corrupted CI upper ≤ 1; all beat FC[0] at 5e5 (0.33–0.65); alarm 0% at C ≤ 8 |
| **F18** D19, 60 seeds (120 + 120 runs) | WEAK-NEG | D15 0.92 [0.50, 1.63]; per-seed median 1.87, P(better) 0.25 (FC[0] heavy tail) |
| **F19** d = 2, K = 64 (120 runs) | **PASS** | hybrid rc = 5: 0.18–0.44 in every corrupted cell (CI < 1, median < 1); FRPE-Med coverage 1.0 |

**Coverage under KNOWN-CAP is 1.0 in every F1 cell.** The theorem's confidence statement is not contradicted
anywhere. The failure is purely **statistical efficiency at T ≤ 2048**:
- the theory width β_h + Δ_h at the last epoch is 6.8–10.4 in clean cells and grows with C: median 31.5 (C = 1),
  55 (C = 2), 103 (C = 4), 198 (C = 8). An earlier version said "≈ 9–30", which was wrong for C ≥ 2;
- n_min has median 1 and 90th percentile 2. The maximum is 63, reached only in clean T = 512 runs after the active
  set shrank. An earlier version said "≤ ~6";
- so few arms are eliminated (final active ≈ 44 of K = 64 in F7), and FRPE plays near-uniformly over a large set.
- The ORACLE variants of FC / A2 collapse the same way once C ≥ 1: their Ψ(C) inflation gives regret ≈ 220.

### Gate decisions

| Gate | Decision | Reason |
|---|---|---|
| G0 repo / spec audit | PASS | handoff_v3 copied; upstream pinned |
| G1 prior art | PASS (bounded) | `FRPE_PRIOR_ART.md`; no "first" claim |
| G2 P0–P1 | PASS | proofs + S1, S2 |
| G3 P2–P3 | PASS (self-audited) | proofs + S4–S6 |
| G4 T1 known cap | PASS (self-audited); **constants vacuous for T ≲ 10⁸** | FRPE_THEORY |
| G5 smoke S0–S8 | PASS | 9/9 |
| G6 finite screen (empirical gate) | **FAIL** under the frozen rule; SETUP-DEPENDENT on the graded scale (§6 of OPERATING_RULES): the certified variant wins at T = 5e5 (F13, F16) | F1, F2 fail the frozen rule; stop rule "dominated by FC[0] and RGP-PE in every intended regime" is met against FC[0]. FRPE ≈ RGP-PE (both phase-elimination methods lose at short T) |
| G7 continuous (Wave 3) | **NOT RUN** (a finite d = 2 screen, F19, ran as EXPLORATORY and passed) | gated on G6 |
| G8 budget-free (Wave 5) | PASS as a statement; vacuous | cap = 0 for T ≤ 10⁴ |
| G9 lower bound | PASS (two-point Ω(C·B)); γ-dependent version open | T3 + F8 |
| G10 confirmation (Wave 4), multi-cap T4, MABO M1–M5 | **NOT RUN** | gated on G6 (spec stop rules) |

### Count (all executed tests)

30 executed tests, recounted by script from `results/FRPE/*/status.json`:
- **PASS: 15**: S0–S8, F0, F7 (trivial), F8, F9, F12, F19. (F3 was counted PASS until round 5; now PARTIAL.)
  - History: before batch 2 the true count was 14 (an earlier version said 15). Before F19 it was 15 (versions said
    16 and 17).
  - The theory gates G2, G3 and G4 are counted separately.
- **PARTIAL: 3**: F3, F13, F16 (H1 PASS, H2 WEAK-NEG).
- **SETUP-DEPENDENT: 3**: F1, F2, F10. They are negative at T ≤ 5e4 and recovered at T = 5e5 by FRPE-Med.
- **WEAK-NEG: 4**: F11, F17, F18, F20.
- **INCONCLUSIVE: 5**: F4, F5, F6, F14, F15.
- **FAIL (graded scale, OPERATING_RULES §6): 0.**
  - Under the frozen rules these missed: F1, F2, F10, F11, F16-H2, F17, F18 and F20.
  - The frozen-rule outcome is kept in each `status.json` as `frozen_rule_status`.
  - Code audit: `reports/FRPE_CODE_AUDIT.md`.
- The batch-2 theory items (D1, D2, D5, D6, D8) are listed in `FRPE_NEXT_DIRECTIONS.md`.
- The root-cause analysis is in `FRPE_ROOT_CAUSE_AND_FIX.md`.
- **NOT RUN: 3 groups**: Wave 3, Wave 4, M1–M5.

### Interpretation (what was learned)

Pre-screen expectation, recorded before F1 ran: a single trial run at K = 128, T = 512, C = 4, r = 0.5 gave FRPE 248, FC[0] 129, GP-UCB 125, FC{u}[0] 82 and RGP-PE 311. So F1 was expected to FAIL with theory constants, and it did. That run is not part of any results file.

1. **Positive.** The ingredients are sound:
   - exact P-IMQ equivalence;
   - Replication-Dilution with zero violations;
   - P-IMQ removes huge outliers (FC[0] and F5);
   - repeats and rare switching each matter inside the FRPE design (F5);
   - KNOWN-CAP coverage holds everywhere.
2. **Negative.** At T ≤ 2048 the theory-constant phased elimination is far too conservative. FC[0] (RCGP-UCB
   with T_c = 0) dominates in **every** regime tested, including in-plateau. Its in-plateau corruption damage is
   modest (27.6 → 72.8 at C = 8).
3. **Negative.** The improved Cγ rate (T1) is an asymptotic statement only; it cannot be observed at
   feasible T with these constants.
4. F10: FRPE does not win at long horizons either, up to T = 5·10⁴.

### F10 — long-horizon diagnostic (extra, 360 runs, K = 32 rbf, r = 0.5 plateau-target, 10 seeds) — **FAIL under the frozen rule; SETUP-DEPENDENT on the graded scale**

Mean cumulative regret:

| policy | T=1e4 C=0 | C=8 | C=64 | T=5e4 C=0 | C=8 | C=64 |
|---|---|---|---|---|---|---|
| FC[0] | 93 | 777 | 1146 | 179 | 1911 | 5371 |
| GP-UCB | 90 | 896 | 1173 | 168 | 3222 | 5490 |
| FRPE[C,KNOWN-CAP] | 1099 | 6640 | 6751 | 2179 | 15680 | 27333 |
| FRPE[C,practical] (EXPLORATORY) | 195 | 1490 | 5935 | 347 | **2010** | 11079 |
| RGP-PE[C,practical] | 2865 | 3372 | 5625 | 12049 | 15413 | 25674 |

- Paired ratio FRPE[KNOWN-CAP] / FC[0] = 5.1–8.5 in corrupted cells, with 95% CI entirely > 1. Clean cells: 11.8–12.2.
- KNOWN-CAP coverage = 1.0 everywhere. The confidence statement holds again; efficiency fails.
- Why it fails even at T = 5e4:
  - the clean final width stays ≈ 8 (median 7.7–7.8);
  - with C = 64 the Δ term Z·C/√n_min pushes the final width to 192 (5e4) – 330 (1e4), so nothing is eliminated.
- Z_rep ≈ 25 (25.0 at T = 1e4, 25.4 at 5e4; 24.1 at T = 512) is the bottleneck: the corruption allowance is Z·C, not C.
- FRPE[C,practical] nearly ties FC[0] at C = 8, T = 5e4 (2010 vs 1911). Its coverage, however, is only 0.15 in clean cells
  (pooled; 0.2 at T = 1e4, 0.1 at T = 5e4): the practical width is **not** a valid confidence set.
- Conclusion: the long-horizon hope (hypothesis H-F10) is **refuted** up to T = 5e4. The asymptotic Cγ advantage
  does not show at any feasible T with these constants.
- FC[0] also degrades sharply under in-plateau corruption (179 → 5371 at C = 64). The problem FRPE targets is
  real; FRPE just does not solve it in practice.



## Pseudocode-to-code mapping (spec 03 §5)

| Pseudocode step | Module / function | In → out | Proof obligation | Test |
|---|---|---|---|---|
| Inputs L, c, Z_rep | `frpe/p_imq_constants.py: compute_pimq_constants, best_shape`; `algorithm.plateau` | (B, σ, T, δ) → L, c, A1, A2, Z_rep | P0 | S1 |
| 1–2 Design phase (input-only, det-switch) | `frpe/design_schedule.py: rare_switching_design` | (K, active, l_h, σ², η, ψ) → seq, S, n, n_min, switches, design_logdet | P4 | S7 |
| 3 Repeat allocation n = max(count, ⌈lψ⌉) | `rare_switching_design` (n field) | → n_h(x), n_min | P4 | S7 |
| Final-epoch rule (no partial epoch) | `FRPERCGP._start_epoch / _finalise` | if Σn > remaining → play argmax LCB of last completed epoch | T1 (final term 4(3+ψ)B) | S7, F-tests |
| 4 Observation in predeclared order, fixed-centre P-IMQ | `FRPERCGP.select / observe`; `frpe/epoch_posterior.py: EpochPosterior.add` (pimq_terms) | y → (ỹ, v, flag, w) | P1, P2 | S0, S8 |
| 5 Precision aggregation | `frpe/precision_aggregation.py: precision_aggregate`; `EpochPosterior.posterior` | (ỹ, v) per arm → a_x, b_x, v̄, ȳ | P3 | S3 |
| 6 Robust confidence β_h + Δ_h | `frpe/confidence.py: epoch_logdet, beta_h, delta_h` | logdet, n_min → width | P2, P3 | S4, S5, S6 |
| 7 Phased elimination (assert ⊂, non-empty) | `frpe/elimination.py: eliminate` | (active, μ, sd, width) → new active | T1 | S4, F* coverage |
| 8 Diagnostics | `FRPERCGP._end_epoch, diagnostics`; `frpe/diagnostics.py: epoch_coverage` | per-epoch dict (μ, sd, active_prev, n_min, width) | — | F* |
| Budget-free cap | `frpe/budget_cap.py: t1_terms, c_cap` | (T, γ, Z, B, B_k, σ) → C_cap | T2 | F3 |
| Logger isolation | `corruption/freq_env.py` (env-side logging only) | — | — | S8 |

## Deviations (all disclosed)

1. **One smoke driver.** `experiments/frpe_smoke.py S#` replaces separate per-test files. The outputs are the
   same as the spec's.
2. **FC-RCGP baseline.** FC-RCGP-UCB is our finite-arm re-implementation, not upstream code. S0 validates it
   against upstream EZZERG/RCGP @68bd978: mean difference 3.4e-13, variance difference 4.6e-15. Upstream was not
   modified.
3. **FC uses FRPE's plateau and shape (L, c) with Case-1 M**, so that both use the same P-IMQ.
4. **RGP-PE** runs under its own ADD model with count-C as its budget. It uses that paper's practical defaults:
   β = 4, b = 0.1, ψ = 0.5, η = 2 and a fixed 10 steps per epoch. Its row is not relabelled FREQ.
   `FRPE[C,practical]` (EXPLORATORY) uses width β_p + b·Δ_h, with β_p = 2 and b = 0.1.
5. **Finite grids are d = 1** (K ∈ {32, 64, 128} on [0, 1]). **F6** (second family) uses finite arms in d = 2
   and d = 6, not continuous benchmarks.
6. **Seeds.** Spec 05 asks for 20–30 paired seeds at screening. The heavier cells use fewer; the exact count per
   test is in each `results/FRPE/F#/config.json`.
7. **F10 is extra.** It is a long-horizon mechanism diagnostic beyond the spec grid. It is labelled diagnostic
   and does not count towards the gate.
8. **`freq_env.py` extended** with the in-plateau adversaries `plateau_target`, `plateau_target_oblivious` and
   `plateau_target_value`. This is our code, not upstream. Existing adversaries are unchanged.
9. **BLAS threads.** All runs pin OMP/OPENBLAS/MKL threads to 1. The first attempt oversubscribed and was killed
   and restarted; no results came from it.
