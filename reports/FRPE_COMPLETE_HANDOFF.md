# FRPE-RCGP: complete handoff of the whole FRPE line (spec v3 → batch 3)

This file is the entry point for an evaluating session. It was written on 2026-12-16 by re-reading the full chat
transcript, not from memory. It collects in one place every hypothesis, piece of reasoning, finding, experiment,
error, deviation, direction and open question from the FRPE part of the chat.

Earlier phases (JARBO / MABO / FRG-BO; spec v2 A/B/C; the T_c = 0 theory) are covered by
`reports/MASTER_INDEX_ALL_SESSIONS.md` and the handoffs it links. They are summarised in §0.

All proofs are **SELF_AUDITED_ONLY** unless marked otherwise. Branch: `claude/dazzling-hawking-e8usvk`. No PR.

---

## 0. Context: how the FRPE line arose

| Phase | Result that led here |
|---|---|
| Phase 1 (JARBO / FRG-BO / MABO) | JARBO and FRG-BO stopped; MABO is theory only. The RCGP surrogate is what does the work |
| Spec v2 (branches A, B, C; 28 tests, 63,214 runs) | A/B/C stopped. FC[0] (RCGP-UCB with T_c = 0) beat every layered or budget-free method empirically, at regret ≈ 22–25 |
| T_c = 0 theory (`RCGP_TC0_ROBUSTNESS_THEORY.md`) | "T_c = 0 is robust" is **false** in the worst case: 3 in-plateau corruptions give linear regret (Theorem B, K = 2, σ = 0.25). Proved instead: a Ψ-free known-count bound (Theorem A) and far-outlier-only robustness (Proposition C). The open hard case is the in-plateau adversary |
| **FRPE spec v3** (`handoff_v3/`) | Target: certify against in-plateau corruption, with regret Cγ·log T instead of Cγ^{3/2} |

## 1. Owner requests in the FRPE line (verbatim intent, translated)

1. "Run the FRPE spec, apply all optimisation rules. Update the rules in the repo:
   - minimal screen output, progress % only;
   - report pos/neg counts when mostly done;
   - write directions to the repo for a later batch run;
   - don't stop to ask;
   - no Kaggle or HF token warnings;
   - ask only about the environment or more Kaggle accounts."

   Done. Rules are in `OPERATING_RULES.md` §5.
2. "Run the directions in FRPE_NEXT_DIRECTIONS in batch." Done: batch 2.
3. Mid-turn: "Reason down to the essence of the problem; can it be fixed?" Done: `FRPE_ROOT_CAUSE_AND_FIX.md`.
4. "Keep going." Then "Run D15 and D16." Done: F12-D15 and F16.
5. Rules re-confirmed, plus the clarification: never end a batch with a question; start the next batch directly.
6. "Lower your FAIL threshold." Done: `OPERATING_RULES.md` §6 (graded verdicts), with re-grading and
   `FRPE_CODE_AUDIT.md`. The owner's points:
   - FAIL only when a direction is truly very negative;
   - audit the code carefully whenever something fails;
   - mildly negative directions get more experiments or modified variants: "an idea can fail in your setup but
     succeed in another setup".
7. "Put ALL results, negative and positive, on the repo: hypotheses, reasoning, directions, next work, findings,
   experiments. Nothing useful may be missing. Re-read your own records, don't rely on memory. So that another
   chat can evaluate and propose next directions." That is this file.
8. "Check again whether anything is missing. Why are you so unreliable? Every check turns up a new error." Asked
   4 times.
   - Rounds 2–4 were done by script (`experiments/frpe_aux/`) and by full re-reading. They are logged in
     `FRPE_CODE_AUDIT.md`.
   - Root cause of the repeated errors: numbers were written from memory or from earlier runs and never
     re-derived from the current data. Statements were also not refreshed when later results superseded them.

## 2. Hypotheses: complete list with outcomes

Each hypothesis was frozen before its run. The texts are in `experiments/frpe_finite_screen.py` (dict `HYP`) and in
each `results/FRPE/<T>/status.json`.

| ID | Hypothesis (short) | Outcome (graded scale §6; frozen-rule outcome in brackets) |
|---|---|---|
| S0–S8 | Smoke: P-IMQ equivalence, Replication-Dilution, aggregation, confidence, elimination, logger isolation | PASS 9/9. S2: 0 violations in 49,770 cases. S0: our FC-RCGP matches upstream RCGP @68bd978 (mean diff 3.4e-13) |
| F0 | Baselines reproduce reference behaviour | PASS |
| F1 | FRPE[KNOWN-CAP] beats FC[0] in ≥ 2 corrupted cells, with clean ratio ≤ 1.15, at T ≤ 512 | SETUP-DEPENDENT [FAIL]. 18,000 runs; FRPE 157.6 / 185.0 vs FC[0] 27.6 / 72.8 (C = 0 / 8). Recovered at long T by FRPE-Med |
| F2 | Same for r ∈ {0.1, 0.9} | SETUP-DEPENDENT [FAIL]. 4,800 runs, same pattern |
| F3 | Magnitude stress r up to 1e8: finite, not worse than FC[0] | **PARTIAL** (re-graded in round 5): finite, no failures (the frozen rule) holds, but 'not worse than FC[0]' is refuted: FRPE is 1.3–8.7× FC[0] in every cell. Earlier versions counted F3 as PASS |
| F4 | Adversary-information matrix | INCONCLUSIVE (descriptive). FRPE insensitive to adversary type (215.4 vs 215.6) |
| F5 | Ablations isolate mechanisms | INCONCLUSIVE (descriptive). Removing P-IMQ at r = 1e4: 215 → 392. Removing repeats or rare switching: 197 → 332 (mean of the two r = 0.5 cells; per cell 179 / 215 → 302–304 / 360–361) |
| F6 | d ∈ {1, 2, 6} scaling | INCONCLUSIVE. d = 6, T = 1000: FRPE[practical] 326 vs FC[0] 343 (mean over C). Per cell: C = 0, 282 vs 341 (practical better, but its width is invalid); C = 4, 371 vs 346. Elsewhere FC[0] better or tied |
| F7 | Budget-free cap keeps coverage in covered cells | PASS, but trivially: cap = 0 for T ≤ 1e4. Uncovered cells lose coverage (0.42–0.48) |
| F8 | FREQ lower bound Ω(CΔ) | PASS (1,440 runs) |
| F9 | Runtime scaling | PASS |
| F10 (extra) | Long horizon: FRPE beats FC[0] once n_min grows | SETUP-DEPENDENT [FAIL]. FRPE / FC[0] = 5.1–8.5 in corrupted cells and 11.8–12.2 in clean cells, at T ≤ 5e4. Practical width ties FC[0] at C = 8 (2010 vs 1911), but its clean-cell coverage is only 0.15, so it is invalid |
| F11 | FRPE-Med (median plus order-statistics width) shrinks Z, keeps coverage and beats FRPE | WEAK-NEG → VARIANTS [FAIL by the F1 rule]. 1.3–3.2× better than FRPE in corrupted cells (2.4–3.2× in 3 of 4; 1.3× at T = 1e4, C = 64) and 1.2–1.4× in clean cells, coverage 1.0, still 2.0–4.5× FC[0] at T ≤ 5e4 |
| F12 | Lock-out: FC[0] linear, FRPE-Med escapes | **PASS** (table in §4) |
| F13 | Crossover: FRPE-Med beats FC[0] at C = 64, T ≥ 2e5 | PARTIAL. 5e5: 0.31 [0.23, 0.46]; 2e5: 0.73 [0.52, 1.04] |
| F14 | Hybrid (constant ρ) within 1.5× FC[0] | INCONCLUSIVE. ρ = 0.1: corrupted 0.94–1.31×, clean 3.3–4.4× |
| F15 | Hybrid with decaying share rc = 5 | INCONCLUSIVE. C = 8: 0.97×; C = 64: 0.78× [0.50, 1.11]; clean 3.2× |
| F16 H1 | FRPE-Med / FC[0] CI < 1 at 5e5, C = 64, on rbf AND Matérn-3/2 (30 seeds) | **PASS**. rbf 0.27 [0.20, 0.38]; Matérn 0.38 [0.28, 0.52] |
| F16 H2 | D15 hybrid: corrupted CI upper ≤ 1.5 at T ≥ 5e4; clean ≤ 2 at 5e4 | WEAK-NEG → VARIANTS [FAIL]. rbf 2e5 C = 8 CI upper 2.84 (heavy-tailed FC[0]); rbf clean 2.31; Matérn clean 1.65 passes |
| F17 | D17/D18: some (rc, ra) or donation variant reaches clean ≤ 2 AND every corrupted CI upper ≤ 1.0 | WEAK-NEG [FAIL]. Best clean 2.06; corrupted CI uppers > 1 at T ≤ 2e5; all variants beat FC[0] at 5e5 C = 64 (0.33–0.65). Diagnostic confirmed: alarm 0% at C ≤ 8, 0–30% at C = 64 (0% at T = 5e4 for rc = 1); donation rarely triggers (2/10 clean seeds at rc = 5, where it hurt), and dn rows also carry the full-horizon certifier (cf = 1); round-5 correction |
| F18 | D19: 60 seeds total, D15 / FC[0] at rbf 2e5 C = 8 has CI upper ≤ 1.5 | WEAK-NEG [FAIL]. 0.92 [0.50, 1.63]. Per-seed: median ratio 1.87, P(better) 0.25. rc = 5: 0.41 by mean but median 2.99 |
| F19 | D20: at d = 2, K = 64, the hybrid with rc = 5 beats FC[0] at 2e5 in corrupted cells; FRPE-Med coverage 1.0 | **PASS**. 0.18–0.44 in all 4 corrupted cells (CI < 1; median 0.29–0.54; P(better) 0.7–0.8); coverage 1.0 |
| F20 | D21: a full-horizon certifier budget (cf = 1) lowers hybrid corrupted regret, at clean cost ≤ 1.2× | WEAK-NEG [FAIL]: no gain (1.03–1.14×). By-product: D15 alarm fired 0/40; certifier final active set 4–32/32 (§5 finding 11) |

Counts on the graded scale: 30 finished tests, verified by script against `results/FRPE/*/status.json`.
- PASS 15: S0–S8, F0, F7 (trivial), F8, F9, F12, F19. The D15 rows of F12 are a re-run of F12, not a separate
  test.
- PARTIAL 3: F3 (finite yes; not-worse-than-FC[0] refuted); F13; F16 (H1 PASS, H2 WEAK-NEG).
- SETUP-DEPENDENT 3: F1, F2, F10.
- WEAK-NEG 4: F11, F17, F18, F20.
- INCONCLUSIVE 5: F4, F5, F6, F14, F15.
- **FAIL 0.**
- Correction: earlier chat replies said "15 PASS" for the first FRPE run (the true count was 14) and "17 PASS" after
  re-grading (the true count at that time was 15; it is 16 now that F19 has passed). Both were counting errors;
  the counts above are recomputed. Round 5 re-graded F3 from PASS to PARTIAL (16 → 15 PASS, 2 → 3 PARTIAL).

## 3. Theory: what is proved and what is open

| Item | Status | File |
|---|---|---|
| P0–P4, T1 (R_T = Õ(β√(γT) + Z·C_cap·γ·H)), T2 budget-free cap, T3 two-point Ω(C·B) | Proved, SELF_AUDITED. T1 constants are vacuous for T ≲ 1e8 | `FRPE_THEORY.md` |
| R1: RGP-PE Cγ^{3/2} → Cγ·log T | CONFIRMED-WITH-CAVEATS by an independent agent: holds if RGP-PE eliminates with the grouped width. The agent also found an error in RGP-PE Eq. 10/50 (λ should be √λ; the bound as printed is violated for λ > 1). No prior Cγ result among 14 citing papers | `R1_RGPPE_TIGHTENING_NOTE.md` |
| D2: remove the H factor | PARTIAL. Removed for polynomial γ (Matérn); SE open. Charging only C_h: impossible. Adapting to unknown C under FREQ: impossible | `FRPE_D2_D5_THEORY.md` |
| D5: γ-dependent lower bound | PARTIAL. R_T ≥ (C/8)·sup_ε ε·M(ε), i.e. Ω(K·C·B) for independent arms; SE open. **Corrected our earlier wrong claim** that Cai–Scarlett's ADD lower bound transfers to count-FREQ: neither model contains the other | same; fixed in `FRPE_THEORY.md` and `FRPE_PRIOR_ART.md` |
| D6: continuous domain | PROVED for SE and Matérn ν > 1; PARTIAL for ν ≤ 1 | `FRPE_D6_D8_THEORY.md` |
| D8: value-adaptive adversary | P2 as stated is FALSE (counterexample). Repaired T1 holds with Z_VA = Z + 2√log(4T/δ) ≤ 2Z. FRPE-Med is value-adaptive-proof by construction (rank argument) | same |
| FRPE-Med confidence statement | Derived in the docstring of `median_variant.py` (SELF_AUDITED). Pieces: Beta(m, m) sub-Gaussian proxy 1/(4(2m+1)) (Marchal & Arbel 2017) with a cosh comparison for the clipped odd transform; uniform-spacing bias bound Beta(c, n−c+1); knapsack worst case D_h; reward-independent inclusion threshold; δ split three ways | `src/bo_research/frpe/median_variant.py` |
| Hybrid validity | Argued, not proved as a theorem. The certifier only sees its own predeclared queries; the alarm (D15), donation (D18) and full budget (D21) change only query timing or horizon, so its guarantee is unchanged. A regret theorem for the hybrid is open (D15c) | `hybrid.py` docstring |

## 4. Reasoning chain: why FRPE lost and what fixed it

Full text: `FRPE_ROOT_CAUSE_AND_FIX.md` §1–§12.

1. **Cause A: the robustness constant is in plateau units.**
   - The P-IMQ influence of an in-plateau value is bounded by the plateau L ≈ B + σ√(2 log(4T/δ)), not by σ.
   - So Z_rep ≈ √2(L+B)/σ ≈ 25, and the width β + Z·C/√n_min reaches 190–330 (up to 1598) at C = 64. Nothing gets
     eliminated.
   - **Fix (D10, FRPE-Med):** use the per-arm median. c replacements move it by at most c ranks, about
     2c/√n in σ units, so Z ≈ 2.
2. **Cause B: the early epochs cannot certify anything.**
   - With ψ = ln η/(2γ) tiny (0.0049–0.0061), n ≈ 0.005·l repeats per arm.
   - An arm with ≤ 2C samples can be fully hijacked, so for arbitrary magnitudes no estimator can certify it.
   - **Fix:** a repeat floor, the smallest odd n with ½ + τ_n + sp_{C,n} ≤ 0.9. It costs O(Cγ log T), the same
     order as T1.
3. **Cause C: phased elimination is structurally wasteful.**
   - It plays 4–7 near-optimal arms uniformly, so even clean regret is about 7× GP-UCB (single seed, T = 1e4:
     631 vs ≈ 90). The F10 10-seed means give 12× (1099 vs 90).
   - **Not fixed.** Partial answer: the hybrid (D11), where FC[0] exploits inside the certified set.
   - D12 (gap-proportional design) is open.
4. **Unavoidable price.** D5 shows a certification price Ω(K·C·B) in the worst case. So no certified method can
   match FC[0] in a clean world. The hybrid can only shrink the premium.
5. **Empirical consequence.** FRPE-Med regret grows sublinearly (×2.1 from 1e4 to 5e4; nearly flat from 2e5 to
   5e5: 15221 → 16510), while FC[0] grows about linearly under the plateau-target attack (≈ 0.105 per round at
   C = 64). Predicted crossover (∝ T^{-1/2} extrapolation, frozen before F13) ≈ 2e5 at C = 64; observed: confirmed at 5e5 (F13, F16), borderline at 2e5 (F13: 0.73 [0.52, 1.04]). An earlier version wrote the prediction as "≈ 2e5–5e5", which widened it after the fact.

### Key tables

**F11 (K = 32 rbf, 10 seeds)**

| T | C | FRPE-Med | FC[0] |
|---|---|---|---|
| 1e4 | 0 | 893 | 93 |
| 1e4 | 8 | 2743 | 777 |
| 1e4 | 64 | 5158 | 1146 |
| 5e4 | 0 | 1572 | 179 |
| 5e4 | 8 | 4843 | 1911 |
| 5e4 | 64 | 10708 | 5371 |

Coverage was 1.0 in every cell.

**F12 lock-out** (K = 2, f = (1, 0.5), σ = 0.25; the first n pulls of the best arm are set to −L; regret/T)

| policy | n=0, 1e3 / 1e4 / 5e4 | n=3 | n=8 |
|---|---|---|---|
| FC[0] | .0033 / .0005 / .0001 | .4995 / .5 / .5 | .4995 / .5 / .5 |
| GP-UCB | .0040 / .0005 / .0001 | .4995 / .5 / .5 | .4995 / .5 / .5 |
| FRPE[KNOWN-CAP] | .0384 / .0045 / .0010 | .1240 / .0175 / .0048 | .1240 / .0456 / .0091 |
| FRPE-Med[KNOWN-CAP] | .0182 / .0027 / .0004 | .1642 / .0199 / .0050 | .2375 / .0409 / .0082 |
| HYB ρ = 0.25 | .0122 / .0020 / .0004 | .0962 / .0229 / .0053 | .1536 / .0501 / .0101 |
| HYB ρ = 0.1 | .0134 / .0016 / .0005 | .4995 / .0265 / .0063 | .4995 / .0533 / .0141 |
| HYB rc = 5 | .0122 / .0020 / .0004 | .0866 / .0176 / .0051 | .1536 / .0320 / .0104 |
| HYB rc = 1, ra = 5 (D15) | .0126 / .0023 / .0004 | .0714 / .0118 / .0035 | .4694 / .0609 / .0117 |

**F16** (30 seeds; ratio vs FC[0] with 95% CI): see `FRPE_ROOT_CAUSE_AND_FIX.md` §10 and
`results/FRPE/F16/paired_ratios.csv`.
- FRPE-Med wins at 5e5 / C = 64 on both kernels (0.27, 0.38).
- It loses at 5e4: clean 4.7–10.2×, corrupted 1.1–2.4×.
- The rc = 5 hybrid is 0.19–0.80× FC[0] in every corrupted cell by mean. It is not the best everywhere: at 5e5,
  C = 64, FRPE-Med is better on rbf (0.27 vs 0.40) and equal on Matérn (0.38 vs 0.38). In rbf C = 8 cells the
  hybrid's advantage holds only by mean (per-seed median ≈ 3; finding 12).

## 5. Findings worth keeping (positive and negative)

1. **First certified method to beat FC[0]** under the F-series standard adversary: FRPE-Med at T = 5e5, C = 64,
   on 2 kernels with 30 seeds. Coverage was 1.0 in every FRPE-Med cell of every test.
2. **Lock-out immunity.** FC[0] and GP-UCB are linear (regret/T = 0.5) after 3 in-plateau corruptions. Every
   certified variant escapes for T ≥ 1e4.
3. **The hybrid is the practical sweet spot when corruption is present (by mean; see finding 12 for the per-seed
   caveat).**
   - rc = 5 gives 0.19–0.80× FC[0] in corrupted cells.
   - Its clean premium is 2.4–3.8×.
   - D15 cuts the clean premium to 1.65–2.3× but loses corrupted-cell performance at long T.
4. **D15's alarm often never fires** (seed 0, rbf, 5e4, C = 8: alarm_t = −1). The certifier then stays at the slow
   rc = 1 share. This is the main suspect for D15 < rc = 5 (D17).
5. **Audit finding (D21).** With budget ≈ 2·rc·√T, the hybrid certifier finalises early and freezes its active set,
   leaving about half its budget unused (714 / 1414 at T = 2e4). A full-horizon budget improved one seed
   (2164 → 1553) but **not** the 10-seed grid F20 (1.03–1.14×). So finalisation is not the bottleneck.
6. **The FC[0] baseline is heavy-tailed at small C** (rbf 2e5 C = 8: CI [0.32, 2.84] for the D15 / FC[0] ratio, 30 seeds). Small-C cells
   need more seeds or median-based summaries (D19).
7. **Practical (non-theory) widths are not valid confidence sets.** Clean coverage was 0.15 (F10, pooled). A "near tie" with
   an invalid width is not a result.
8. **T1's constants are vacuous for T ≲ 1e8.** The Cγ rate advantage is asymptotic only. The empirical crossover
   comes from the median and floor fix, not from T1's constants.
9. **Budget-free cap = 0 for T ≤ 1e4.** T2 is a valid statement that is useless at feasible T.
10. **Phased-elimination methods (FRPE, RGP-PE) both lose at short T.** RGP-PE is the worst (F10: 2865–25674).
11. **Inside the hybrids, the certifier barely eliminates** (F20: final active set 4–32 of 32 arms, at most 10 certifier epochs). The
    D15 alarm almost never fires: 0/40 in F20; in the full F17 (400 runs), 0% at C ≤ 8 and 0–30% at C = 64.
    - Hypothesis H-FX: the hybrid's corrupted-cell gains come from forced exploration data feeding FC[0], not from
      certified restriction. Control D24 is the top priority.
    - D15 is effectively a plain rc = 1 hybrid.

12. **Ratio of means vs per-seed view (found 2026-12-16).** In rbf C = 8 cells, FC[0]'s regret is extremely
    heavy-tailed (CV 1.8–2.7).
    - There, the hybrid's mean advantage (0.39–0.68) coexists with a median per-seed ratio of about 3 and
      P(better) of only 0.30–0.40.
    - FRPE-Med is worse still: median 6.8–7.8.
    - So at small C in rbf, the certified methods are tail-risk insurance, not typical-case improvements.
    - F16-H1 (FRPE-Med at 5e5, C = 64) holds by every measure (median 0.33 / 0.43; P(better) 0.9 / 0.8).
    - The rc = 5 hybrid wins seed by seed in Matérn C = 8, at 5e5 C = 64, and at d = 2 (medians 0.19–0.56).
    - It does **not** win seed by seed at C = 64, T ≤ 2e5. There the mean ratio is 0.63–0.80, but the median is 0.92–1.07 and P(better) is 0.20–0.50.
    - D15's mean gains are almost never seed-wise: median 0.97–2.14, P(better) 0.10–0.63.
    - An earlier version said "so do the Matérn and d = 2 hybrid wins"; that was too broad (round-5 correction).
    - Table: `FRPE_ROOT_CAUSE_AND_FIX.md` §12.
13. **d = 2 (F19):** the rc = 5 hybrid beats FC[0] in every corrupted cell, already at T = 5e4, by mean and by
    median.

### Adversary definitions (code: `src/bo_research/corruption/freq_env.py`)
- `plateau_target` (primary, query-adaptive). It sees the past and x_t, not ε_t.
  - On top-decile arms, while budget remains, it sets y_t = −r·L + ε_t.
  - r = 0.5 puts the value inside the P-IMQ plateau, where RCGP cannot see it.
- `plateau_target_oblivious`: C rounds fixed in advance.
- `plateau_target_value` (stress test, sees ε_t): corrupts only when ε_t > 0.
- `add`: Fast-Slow distribution-aware ADD model.
- The lock-out test (F12) uses y = −L_fc on the first n pulls of the best arm.

## 6. Errors made and fixed (complete list for the FRPE line)

1. The first median bias bound included noise spread, giving Δ = ∞. Replaced by the uniform-spacing bound.
2. With small ψ and C = 64, every arm was hijackable. Fixed by the adaptive repeat floor.
3. The automatic F13/F16 labels applied the F1 rule, which needs clean cells, and so said FAIL. Overridden
   manually with paired bootstrap, documented in `status_note`.
4. The claim that the Cai–Scarlett lower bound transfers to FREQ was wrong (caught by the D5 agent) and has been
   corrected.
5. Changing `progress.txt` files kept tripping the stop hook. They are now gitignored.
6. BLAS oversubscription (load ≈ 13 on 4 cores) slowed the first screen; it was killed and re-run with 1 thread.
   No results came from the killed run.
7. A stray line in `frpe_lockout.py` was removed.
8. The hybrid name parser broke with more than 2 options. Replaced by a key=value parser; F16 rows reproduce
   exactly.
9. The F16 `status.json` said 20 seeds; corrected to 30.
10. A single-seed audit check (D21: 2164 → 1553) was reported before the 10-seed grid; F20 refuted it.
11. Round-3 verification (2026-12-16) found 7 more errors and 1 analysis gap (list in `FRPE_CODE_AUDIT.md`,
    round 3).
12. Report-vs-data verification by script (2026-12-16) found and fixed 8 more errors: wrong FRPE-Med-vs-FRPE
    ratio, incomplete F10 ratio, three wrong PASS counts, seed counts hard-coded to 20, F20 diagnostic range, and
    the practical coverage figure. Full list: `FRPE_CODE_AUDIT.md`, round 2. Re-check with
    `python experiments/frpe_aux/verify.py`.
13. Round 4 (full re-read) fixed 10 more groups of errors: stale "running" text, undisclosed rule misses for D11/D15, the D20 deviation, wrong F1 width/n_min, overbroad claims, wrong ranges, F16 rounding, and a stale "d = 1, T ≤ 1000" limitation in 18 status files (`FRPE_CODE_AUDIT.md`, round 4).
14. Round 5 (claim-by-claim check of every status_note and report table against raw rows) found: F3 wrongly counted PASS (its hypothesis part "not worse than FC[0]" is refuted, so it is now PARTIAL: 15 PASS / 3 PARTIAL); the F17 dn rows are confounded with cf = 1, and donation did fire in 2/10 clean seeds; an overbroad per-seed claim; the F20 note "8-32"; F7 coverage 0.42–0.48; F10 coverage "0.1–0.2" and "Z ≈ 24" left over; "44 of 64" being an average of two horizons; a widened crossover prediction; missing F14/F15 notes; and one cross-machine reproducibility mismatch (`FRPE_CODE_AUDIT.md`, round 5).
15. Counts reported in chat that were wrong, for the record: "15 PASS / 3 FAIL / 3 INCONCLUSIVE" after the first FRPE run (true: 14 PASS); "16 PASS, 4 FAIL, 1 PARTIAL, 5 INCONCLUSIVE" after batch 2 (true at that time: 15 PASS = S0–S8, F0, F3, F7, F8, F9, F12; 4 FAIL = F1, F2, F10, F11; 1 PARTIAL = F13; 5 INCONCLUSIVE = F4–F6, F14, F15); "17 PASS" after re-grading (true: 15); "16 PASS" after batch 3 (true after the F3 re-grade: 15). Partial-data statements that were later superseded: D15 alarm "0–14%" (local shard only; full F17: 0–30% at C = 64); D11 first quick check "lock-out regret/T 0.033 vs 0.5" (one configuration, before F12; the 10-seed F12 values are in §4); F12 was first run with 540 runs (two constant-ρ hybrids) and then re-run with 720 runs (adding rc = 5 and D15); the old ρ = 0.1 row 0.0225 / 0.0067 came from the first run.
16. F7's first pooled coverage of 0.64 looked suspicious. It is the average over covered (C = 0: 1.0) and uncovered (C > 0: 0.42–0.48, mean 0.45) cells, which is consistent with T2: the cap is 0, so C > 0 cells are outside the guarantee.
17. Completeness pass 3: F12 had no `config.json` or `aggregate_results.json`, because `frpe_lockout.py` only wrote raw, status and report. Both are now generated from `raw_results.csv` with `--meta-only`, so no re-run was needed, and the script writes them on every full run. A fact found in the raw rows that had not been written down: FC[0] and GP-UCB spend only **1 of n** corruptions in every F12 seed. A single in-plateau replacement locks them out, so the lock-out does not depend on n. HYB ρ = 0.1 also spends 1 of n at T = 1e3, which is its locked-out cell (see `results/FRPE/F12/test_report.md`).
18. Completeness pass 4: the sub-agent paper-reading reports were compared with the repo. The details not yet recorded are now in `reports/PRIOR_ART_READING_NOTES_DETAIL.md`. They are: RGP-PE's practical width b = 0.1 with ψ = 0.5 and η = 2; RCGP-UCB's oracle rates α < 1/2 and 1/3, and its summary-level remark that T_c = 0 worked in practice; Cai–Scarlett's ruling-out of Õ(R⁽⁰⁾ + C) for deterministic algorithms; FITR's own Table 2, where it loses on 3 of 9 problems; and the 14 papers citing RGP-PE, two of which (unbounded or erroneous feedback, randomly corrupted attacks) must be read before any novelty claim. Two of the three "[exact title to verify]" references in the merged paper are now verified. The logs also showed a pandas-4 deprecation: a positional `.min(1)` / `.max(1)`. It is now `axis=1` with the same result (FRPE_REPRODUCE §1).

## 7. Experiments and infrastructure (how to reproduce)

Full guide, with environment, commands per test, the grid table, seeds, output schema and the cross-machine check: `reports/FRPE_REPRODUCE.md`. Summary:

- **Engine.** `experiments/frpe_finite_screen.py <TID> <nproc>`. Sharded:
  `... <TID> 4 shard=i/n`, which writes `results/FRPE/<TID>/shards/`. Merge: `... <TID> merge`.
- **Lock-out.** `experiments/frpe_lockout.py`. **Smoke.** `experiments/frpe_smoke.py S#`.
- **Code.**
  - `src/bo_research/frpe/`: FRPE; `median_variant.py` = FRPE-Med; `hybrid.py` = D11/D15/D18/D21.
  - `src/bo_research/corruption/freq_env.py`: FREQ environment and in-plateau adversaries.
- **Kaggle.** `tools/kaggle_ops.py push|status|fetch|watch`. Credentials come from env `BO_KAGGLE_ACCOUNTS`, a
  file outside the repo; they are never committed.
  - Job scripts: `jobs/kaggle/frpe_d16/`, `jobs/kaggle/frpe_b3/`.
  - The template clones this public repo at a pinned commit.
  - The F16 shards took 4,084–6,979 s each on 4 cores (~206 runs each). The local shard took 1,818 s.
  - The batch-3 shards (F17 + F18 + F19 in one job) took 1,842–2,891 s each. The local shard 6/7 took
    570 + 131 + 62 s. F20 ran locally in 273 s.
- **Runs in this line.** F1 18,000; F2 4,800; F16 1,440; F12 720; plus smaller tests. Every test's run count is in
  its `status.json`.
- **Statistics.** Paired seeds; ratio of means with paired bootstrap 95% CI (2000 resamples).

## 8. Status of batch 3 (complete)

| Test | Direction | Where it runs | Status |
|---|---|---|---|
| F17 (400 runs) | D17 rc/ra sweep plus alarm diagnostics; D18 donation | 6 Kaggle shards + local shard 6/7 | **done**: WEAK-NEG |
| F18 (120 runs) | D19 60 seeds | same | **done**: WEAK-NEG |
| F19 (120 runs) | D20 d = 2 | same | **done**: PASS |
| F20 (80 runs) | D21 full-horizon certifier | local | **done**: WEAK-NEG (no gain) |

Verdicts are recorded in `FRPE_ROOT_CAUSE_AND_FIX.md` §11–§12, `FRPE_NEXT_DIRECTIONS.md`, the scoreboard in
`FRPE_RESEARCH_LOG_AND_HANDOFF.md` and §2 above.

## 9. Next directions (ready to run; details and frozen rules in `FRPE_NEXT_DIRECTIONS.md`)

Priority order, as I judge it:

0. **D24 control: forced exploration vs certification** (decides what the hybrid really is). Then D25, a
   sensitive timing-only alarm.
1. **D26 + D27.** Re-state the hybrid's frozen rules on mean, median and CVaR_90. Test variants that keep the tail
   insurance but cut the typical-case cost at small C.
   - The earlier plan "D21 + D17 + D18 combined" is dropped: D21 gave no gain (F20), and D18 rarely triggers (2/10 clean seeds at rc = 5, where it hurt; F17 dn rows are confounded with cf = 1).
   - The best schedule so far depends on the horizon: rc = 1–2 for clean cost (2.1–2.5×), rc = 5 for long-T
     gains (0.33× for rc = 5 with dn + cf on seeds 0–9; plain rc = 5 gives 0.40 over 30 seeds, F16).
2. **D12 gap-proportional design inside epochs** (attacks cause C). Theory plus run.
3. **D15c: a regret theorem for the hybrid.** Worst case ≤ (1/ρ̄)·FRPE-Med + FC[0] terms. Needed for any paper
   claim.
4. **Continuous domain** (Wave 3, exploratory). The d = 2 finite screen D20 / F19 PASSED. D6 has the proof.
5. **D13 SE lower bound; D2 H-removal for SE.**
6. **D14 cumulative-median intervals** (moderate gain).
7. **New variant ideas** (WEAK-NEG rule: ≥ 2 variants per mildly negative direction):
   - (a) alarm threshold on the *played* arm only, more sensitive than any-arm;
   - (b) an alarm with hysteresis that can switch back to rc;
   - (c) a median-of-means certifier, for a smaller floor;
   - (d) FRPE-Med with the floor scaled by an *estimated* C, using a doubling trick on alarms. Not valid under
     FREQ by D2, but possibly useful empirically: label it EXPLORATORY;
   - (e) other adversaries (oblivious, value-adaptive, ADD) and other K (64, 128) for the hybrid. Some weak
     results may be adversary-specific.

## 10. Questions for the evaluating session

1. Is the paper claim "certified robustness to in-plateau corruption with crossover vs RCGP-UCB at long
   horizons" strong enough, given the clean premium (D5 says it is unavoidable)?
2. Is the FRPE-Med confidence derivation (docstring) correct? In particular, the Beta(m, m) sub-Gaussian step for
   the clipped transform, and the threshold search being reward-independent.
3. Is the plateau-target adversary representative, or tailored against FC[0]? Should the main comparison
   include ADD and oblivious adversaries?
4. Should the hybrid be presented as the main method and FRPE-Med as its certifier, with a regret theorem (D15c)?
5. The R1 note (RGP-PE tightening plus the error in Eq. 10/50) stands alone: is it worth a short note or a
   comment to the authors? Needs the owner's consent before contacting anyone.

## 11. File map (FRPE line)

- `reports/FRPE_COMPLETE_HANDOFF.md`: this file.
- `reports/FRPE_REPRODUCE.md`: environment (`requirements.txt`), commands to re-run or verify every test, grid, seeds, output schema, cross-machine reproducibility.
- `reports/FRPE_PAPER_CLAIMS_LEDGER.md`: claims supported / not supported, with evidence and caveats; paper outline; FRPE figures (`reports/paper_figures/frpe_fig1..3`).
- `reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md`: gate decisions, scoreboard, code mapping, deviations.
- `reports/FRPE_ROOT_CAUSE_AND_FIX.md`: diagnosis, fixes, F11–F20 tables, per-seed caveat.
- `reports/FRPE_NEXT_DIRECTIONS.md`: D1–D27 status and frozen rules.
- `reports/FRPE_THEORY.md`, `FRPE_PRIOR_ART.md`, `PRIOR_ART_READING_NOTES_DETAIL.md`, `FRPE_D2_D5_THEORY.md`, `FRPE_D6_D8_THEORY.md`,
  `R1_RGPPE_TIGHTENING_NOTE.md`: theory.
- `reports/FRPE_CODE_AUDIT.md`: audit under the graded-verdict rule.
- `OPERATING_RULES.md` §5–§6: owner rules.
- `results/FRPE/S0..S8, F0..F20`: per-test artifacts (raw, aggregate, status, report).
- Derived files: `results/FRPE/F16/paired_ratios.csv`, `F20/paired_ratios.csv`, `batch3_paired_ratios.csv`, `per_seed_view.csv`, `T1_vacuity_check.txt`, `D15_sanity_3seeds.txt`, `F16_local_rerun_check.csv`.
- Scripts: `experiments/frpe_finite_screen.py`, `frpe_smoke.py`, `frpe_lockout.py`, `frpe_lower_bound.py`, and `experiments/frpe_aux/` (evaluation, audit, verification, figures, T1 vacuity, reproducibility check).
