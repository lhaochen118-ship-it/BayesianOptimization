# Master index — everything produced in this chat (phase 1 + spec v2 + T_c=0 theory + FRPE line)

**FRPE line (latest work): start at `reports/FRPE_COMPLETE_HANDOFF.md`.** Reproduce: `reports/FRPE_REPRODUCE.md`. Paper claims: `reports/FRPE_PAPER_CLAIMS_LEDGER.md`.

This is the entry point for an evaluating session. It lists every owner request and what happened to it, where each
result lives, how the two phases connect, and what the combined evidence says to do next.

The detailed handoffs are:

- **Phase 1:** `reports/RESEARCH_LOG_AND_HANDOFF.md` (JARBO / MABO / FRG-BO).
- **Spec v2:** `reports/SPEC_V2_RESEARCH_LOG_AND_HANDOFF.md` (branches A / B / C).

Branch: `claude/dazzling-hawking-e8usvk`. The default branch is untouched. No PR was opened.

---

## 1. Owner requests and their status

The owner writes in Vietnamese; the requests below are paraphrased and translated. Credentials pasted in chat are
**not** reproduced anywhere in the repository.

| # | Request | Status | Where |
|---|---|---|---|
| 1 | Read the operating and optimisation rules in the handoff zip; say how many Kaggle accounts are needed. New rules: minimal logging; report only progress, results, or help needed; delete and re-push a Kaggle session queued > 10 min | Done; rules recorded | `OPERATING_RULES.md`, `handoff/` |
| 2 | Three Kaggle accounts supplied: "run it" | Done; credentials kept outside the repo | — |
| 3 | "Keep running" / "Is everything done? Put all results on the repo" | Done: phase-1 tests J0–J5, F1–F3R and M1–M4 complete | `results/J*`, `F*`, `M*`; `reports/FINAL_RESEARCH_REPORT.md` |
| 4 | Workshop note from the negative results; all results on the repo; a handoff another chat can evaluate | Done (phase 1) | `reports/WORKSHOP_NOTE_NEGATIVE_RESULTS.md`, `reports/RESEARCH_LOG_AND_HANDOFF.md` |
| 5 | Run **all** test cases in `BO_NeurIPS_Research_Execution_Spec_v1.zip`, with exact and optimal code | **Done: 28/28 tests, 63,214 runs, 0 failed** | `handoff_v2/`, `results/A0–A9, B0–B9, C0–C7`, `reports/SPEC_V2_FINAL_REPORT.md` |
| 6 | Workshop note from the spec-v2 results | Done | `reports/WORKSHOP_NOTE_SPEC_V2.md` |
| 7 | "Re-run GPTQ-1% Qwen in fp32 and two 4-bit passes" | **Dropped by the owner on 2026-12-15 ("Bỏ qua GPTQ"); not run.** No GPTQ / Qwen code, config, baseline or prior run exists in this repository or this chat. A Qwen-named Kaggle kernel on one account belongs to another project and was not touched. Needs the project repo or notebook, model id, the meaning of "1%", and the baseline | §5 below |
| 8 | Put all results on the repo (hypotheses, reasoning, directions, next work, findings, experiments) for another chat to evaluate | Done: this index, both handoffs, both workshop notes, all raw results | this file |
| 9 | Merge the two workshop notes into one complete paper | Done: 8 figures; the 4 missing phase-1 figures drawn from raw data; source notes kept, marked superseded | `reports/WORKSHOP_PAPER_MERGED.md`, `reports/paper_figures/`, `experiments/paper_figures.py` |
| 10 | "Prove RCGP-UCB with T_c = 0 is robust" | **Not provable: the claim is false in the worst case.** Theorem B (proved): with K = 2, σ = 0.25, three in-plateau corruptions give regret ≥ Δ(T − 3) for every T; two suffice up to T ≈ 10^14.5; one suffices up to 10¹³⁶ with the theory's B. Confirmed in 30/30 seeds (regret 499.5 / 4999.5 at T = 10³ / 10⁴). Proved instead: Lemma 1 (magnitude-free confidence), Theorem A (Ψ-free known-count bound, linear in C; known C needed), and Proposition C (T_c := 0 is robust only to far-outlier corruptions; its slack is ≈ 0.2–0.45 σ-units). After a re-audit, six corrections were made to the first pushed version (theory report §8) | `reports/RCGP_TC0_ROBUSTNESS_THEORY.md`, `results/TC0_THEORY/`, `experiments/rcgp_tc0_theory_check.py` |
| 11 | Run `BO_FRPE_RCGP_Research_Execution_Spec_v2.zip` (FRPE-RCGP); new rules: progress % only, report pos/neg counts, write directions to repo, do not ask | **Done (finite-arm waves).** Theory P0–P4, T1 (Cγ·log T, SELF_AUDITED_ONLY, constants vacuous for T ≲ 10⁸), T2, T3. Tests: 14 PASS (S0–S8, F0, F3 [re-graded PARTIAL in round 5, row 16], F7 trivial, F8, F9; an earlier version said 15, a counting error), 2 FAIL (F1, F2: main empirical gate; FC[0] dominates at T ≤ 2048), 3 INCONCLUSIVE (F4–F6), F10 long-horizon diagnostic FAIL (FRPE/FC[0] = 5.1–8.5 corrupted, 11.8–12.2 clean, at T ≤ 5e4). Wave 3/4 and M1–M5 NOT RUN (gated) | `reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md`, `FRPE_THEORY.md`, `FRPE_PRIOR_ART.md`, `FRPE_NEXT_DIRECTIONS.md`, `results/FRPE/`, `handoff_v3/` |
| 12 | "Run all directions in FRPE_NEXT_DIRECTIONS in batch" + "reason to the essence of the problem; can it be fixed?" | **Done.** Root cause = (A) robustness constant in plateau units (Z≈25), (B) uncertifiable early epochs (ψ tiny; n ≤ 2C arms hijackable), (C) structural phased-elimination waste. Fixes: FRPE-Med (median + exact order statistics + cap-tied floor; 1.3–3.2× better than FRPE in corrupted cells, coverage 1.0); crossover vs FC[0] at T = 5e5 (3.2× better, F13); lock-out immunity where FC[0]/GP-UCB are linear (F12 PASS); decaying-share hybrid matches FC[0] in corrupted cells at T = 5e4 with a 3.2× clean premium (F15). Theory: R1 independently confirmed-with-caveats; D2/D5 partial (corrected a wrong Cai–Scarlett transfer claim); D6 proved; D8 negative-then-repaired | `reports/FRPE_ROOT_CAUSE_AND_FIX.md`, `R1_RGPPE_TIGHTENING_NOTE.md`, `FRPE_D2_D5_THEORY.md`, `FRPE_D6_D8_THEORY.md`, `results/FRPE/F11–F15` |
| 13 | "Run D15 and D16" | **Done.** D15 triggered hybrid: clean premium 3.2× → 1.65–2.3×; F12 PASS. F16 (30 seeds, rbf + Matérn, 1440 runs, Kaggle): PARTIAL. H1 PASS (FRPE-Med beats FC[0] 2.6–3.7× at T = 5e5, C = 64 on both kernels); H2 FAIL. New directions D17–D20 | `reports/FRPE_ROOT_CAUSE_AND_FIX.md` §9b–10, `results/FRPE/F16`, `FRPE_NEXT_DIRECTIONS.md` |
| 14 | "Lower the FAIL threshold; FAIL only if very negative; audit code on fail; try variants for mildly negative results" + "Put ALL results on the repo for another chat" | **Done.** Graded-verdict rule in `OPERATING_RULES.md` §6; F1/F2/F10 re-graded SETUP-DEPENDENT, F11 and F16-H2 WEAK-NEG → VARIANTS (frozen-rule outcome kept as `frozen_rule_status`); code audit found no correctness bug but a performance issue (certifier finalises early) → D21 (F20, later: no gain). Batch 3 (F17–F20) was running at the time; finished, see row 15. Complete FRPE handoff written from the transcript | `reports/FRPE_COMPLETE_HANDOFF.md`, `FRPE_CODE_AUDIT.md`, `OPERATING_RULES.md` |
| 15 | "Check again for anything missing; why so unreliable" (asked twice) | **Done, by script.** Round 2 fixed 8 errors; round 3 fixed 7 more (FRPE-Med-vs-FRPE "3–4×", "2–8×" cost, F12 ρ = 0.1 row, F5/F6 wording, single-seed "3–4×"/"1.8×", the stale diag.py note) and re-ran all single-seed diagnostics (exact). Batch 3 finished: F17 WEAK-NEG, F18 WEAK-NEG, F19 PASS. New caveat: in rbf small-C cells the certified methods win by mean only (FC[0] heavy tail; median ratio ≈ 3) → D26/D27. Totals (after round 5, see row 16): 30 tests, 15 PASS, 3 PARTIAL, 3 SETUP-DEPENDENT, 4 WEAK-NEG, 5 INCONCLUSIVE, 0 FAIL | `reports/FRPE_CODE_AUDIT.md` (rounds 2–3), `FRPE_ROOT_CAUSE_AND_FIX.md` §12, `results/FRPE/per_seed_view.csv` |
| 16 | "Check again for anything missing; why so unreliable" (rounds 4 and 5) | **Done, by script.** Round 4: 10 groups of errors (stale text, undisclosed rule misses, F1 width/n_min, a stale limitation in 18 status files). Round 5 (hypothesis-vs-outcome and table-by-table recomputation): F3 re-graded PASS → PARTIAL (its "not worse than FC[0]" claim is refuted, 1.3–8.7×); the F17 dn rows are confounded with cf = 1; an overbroad per-seed claim; several leftover numbers; one cross-machine reproducibility mismatch disclosed. Totals now: 30 tests, 15 PASS, 3 PARTIAL, 3 SETUP-DEPENDENT, 4 WEAK-NEG, 5 INCONCLUSIVE, 0 FAIL | `reports/FRPE_CODE_AUDIT.md` (rounds 4–5) |
| 17 | "Put everything needed on the repo so another chat can evaluate, reproduce, verify the code and write a paper; leave out unrelated info" | **Done.** Added `requirements.txt`, `reports/FRPE_REPRODUCE.md` (every command, grid, seeds, schema, measured cross-machine check: 3 of 82 Kaggle runs differ 0.7–1.3% locally), `reports/FRPE_PAPER_CLAIMS_LEDGER.md` (supported vs forbidden claims, outline), 3 FRPE figures, the missing T1-vacuity script. Removed progress files, dangling artifact entries and personal account names | `reports/FRPE_REPRODUCE.md`, `reports/FRPE_PAPER_CLAIMS_LEDGER.md`, `reports/paper_figures/frpe_fig*` |
| 18 | "Put ALL results on the repo (re-read your own history); check once more for anything missed" (asked twice) | **Done, by script over the whole transcript.** (1) Every number in all 202 assistant replies and all 7 compaction summaries was matched against the repo; the only gaps were a superseded D11 quick check (0.033) and a pre-F1 trial run, both now recorded. (2) Recovered from scratch files: 4 per-epoch diagnostic traces (`results/FRPE/diagnostics/`, regenerated byte-identical), the R1 and D8 numerical-check scripts (re-run, identical output). (3) Added the history of superseded partial-data statements and wrong counts. (4) Disclosed that 9 spec-v2 raw files include smoke rows, which the analysis scripts drop. (5) Added environment versions for earlier phases | `reports/FRPE_COMPLETE_HANDOFF.md` §6, `results/FRPE/diagnostics/`, `experiments/frpe_aux/`, `SPEC_V2_RESEARCH_LOG_AND_HANDOFF.md` §10 |
| 19 | "Check once more for anything useful missed" (twice more) | **Done.** Pass 3: F12 had no `config.json` or `aggregate_results.json`; both are now built from raw rows, and FC[0]/GP-UCB are locked out after 1 of n corruptions. Pass 4: the sub-agent paper-reading reports were compared with the repo, and the missing details are in `reports/PRIOR_ART_READING_NOTES_DETAIL.md`: RGP-PE practical defaults, RCGP-UCB oracle rates and the "T_c = 0 worked in practice" remark, the Cai–Scarlett additive-form impossibility and an internal inconsistency, FITR's own Table 2 (loses on 3/9), the 14 papers citing RGP-PE, and two verified reference titles. All scratch data, diagnostics and backups were confirmed byte-identical to repo copies | `results/FRPE/F12/`, `reports/PRIOR_ART_READING_NOTES_DETAIL.md` |

---

## 2. What was tested (both phases)

| Phase | Direction | Tests | Verdict |
|---|---|---|---|
| 1 | JARBO: influence-geometry robust BO | J0–J5 (+ J2R, J4R) | **STOP.** Scalar influence anti-correlated with damage (ρ ≈ −0.75); certificate 27× wider than trimming; acquisitions lose to RCGP / A2RCGP |
| 1 | FRG-BO: Fisher trust regions | F1–F3 (+ F3R) | **STOP.** Metric already published (FITR); rank ≤ 2; collapses under corruption |
| 1 | MABO: minimax / adaptive BO under corruption | M1–M4, M3C | Continue as theory. **N6 since weakened by spec-v2 C3, see §3** |
| 2 | A: budget-free RCGP-BO (layering) | A0–A9 | **STOP.** FC[0] (T_c := 0) dominates; A7 FAIL; layering costs Θ̃(T^{3/4}) through Ψ |
| 2 | B: robust prior selection (DPD weights) | B0–B9 | **STOP as stated.** Never beats the best fixed robust prior (1.1–1.76×); the gain is the RCGP surrogate (B8); clipped log ≥ DPD (B7); prior attack exploits the bound (B4) |
| 2 | C: trajectory-stable BO (Gibbs) | C0–C7 | **STOP for Gibbs.** Spec Theorem C1 false; coupling bound vacuous; C3 FAIL; Gibbs = RCGP-UCB, or pays clean regret |

Totals: phase 1 has 33,380 runs and spec v2 has 63,214 runs, with 0 failed runs in either.

---

## 3. Cross-phase findings: how the phases inform each other

1. **The robust surrogate does the work, in both phases.**
   - Phase 1: influence-aware acquisitions (J5) lose to plain RCGP-UCB / A2RCGP.
   - Spec v2: layering (A), DPD prior weights (B) and Gibbs randomisation (C) add nothing measurable over the RCGP
     posterior with T_c := 0.
   - Five different wrappers around RCGP have now failed.
   - **Caveat (theory, request 10).** "FC[0] dominates" is an empirical statement about the adversaries tested,
     which mostly corrupted far outside the plateau. In the worst case FC[0] is *not* robust: three in-plateau
     corruptions give linear regret (`reports/RCGP_TC0_ROBUSTNESS_THEORY.md`, Theorem B). FC[0] is provably robust
     only to far-outlier corruptions (Proposition C).
2. **The phase-1 amplification claim N6 ("GP-UCB loses ≈ 3.3 informative observations per corruption") does not
   survive spec-v2 C3.**
   - With explicit CRN seeds and T up to 512, GP-UCB's extra loss has no reproducible sign for a query-adaptive
     adversary (d = 2 pooled: 0.40 [−1.22, 1.94]).
   - It is significant only for a value-adaptive one (3.75 [1.45, 5.96]), which is consistent with phase-1 N7.
   - The persistent, growing effect belongs to GP-TS (C5: dR +23 → +45).
   - Phase-1 next step P1 ("turn N6 into a theorem") is therefore re-scoped. Its own gate ("κ must grow with T") fails
     for GP-UCB. The update is recorded in the phase-1 handoff §0 and §10.
3. **Clipped log scores keep winning.**
   - Phase-1 N8: clipped log-score aggregation identifies the corruption budget C.
   - Spec-v2 B7: clipped log beats DPD for prior selection.
   - The bounded-score idea is useful; the specific divergence is not.
4. **Unsolved in both phases: corruptions inside the RCGP plateau (|c| ≤ L_T ≈ 5σ).**
   - They cost every method ≈ 25 regret each (A5).
   - They are invisible to any data-only detector (A3; phase-1 J3/J4 found detection easy only at large magnitudes).
   - The theory now says why (request 10):
     - inside the plateau RCGP = GP, so each corruption contributes the full z = (L + B)/σ to the confidence error;
     - with T_c := 0 a constant number of them locks out the optimum (Theorem B).
   - Upstream RCGP's Forrester configuration flags ≈ 46% of clean points (phase-1 N3). The practical plateau's
     false positives at A = 10⁴σ (A3: up to 124 per run) are the same phenomenon from the other side.

---

## 4. Combined recommended next steps (ranked)

1. **Write up.** The merged draft exists (`reports/WORKSHOP_PAPER_MERGED.md`); finish its §13 checklist. Its title is "The Robust Surrogate Does the Work".
   Before submitting:
   - complete the literature search;
   - get an independent audit of three results: the C0 sharp TV lemma, the C1 counterexample, and the A T^{3/4}
     Ψ-penalty.
2. **Main theory target. Partly done (request 10).**
   - The "charge only in-plateau corruptions" bound now exists:
     - Lemma 1 / Proposition C: each corruption costs z_j, which → 0 far outside the plateau;
     - Theorem A: Ψ-free, but needs a known count C.
   - The same work proved that T_c := 0 itself is **not** worst-case robust (Theorem B).
   - Open:
     - an unknown-C version of Theorem A (doubling, or elimination with fast/slow instances);
     - a data-driven plateau that makes in-plateau corruptions costly to the adversary;
     - an independent audit of Lemma 1 and Theorem B.
3. **Lower bound for in-plateau corruptions.** Reuse the phase-1 M1 bump packing with |c| ≤ L_T to get the
   matching hardness, i.e. the minimax cost per in-plateau corruption.
4. **Narrow empirical question (cheap).** Why does GP-TS amplify corruption and UCB not?
   - Run RCGP-TS vs GP-TS vs GP-UCB on the C5 grid.
   - Pre-register "RCGP-TS has no growing dR".
   - Under 1 CPU-hour.
5. **Phase-1 P2** (budget-adaptive aggregation over C, β known) remains open and is consistent with point 3 of §3.

**Do not do:**

- more wrappers around RCGP (layers, prior weights, Gibbs, ε-floors);
- re-running C3 at larger T;
- reopening JARBO or FRG-BO without a new idea;
- claiming N6 for GP-UCB.

---

## 5. Not done, and why

| Item | Reason | What is needed |
|---|---|---|
| GPTQ-1% Qwen, fp32 + 2× 4-bit | **Dropped by the owner (2026-12-15).** Not part of this repository or chat. No code, baseline or result to "re-run". Fabricating it is forbidden by the protocol | Project repo or notebook, model id, the definition of "1%", and the baseline numbers |
| Full citation search (both phases) | No citation index available in the session | A literature pass before any novelty claim |
| Independent proof audit | No second reviewer available | A human or separate-session audit of C0, the C1 counterexample, A1′, lemmas B-S / B-L, and (request 10) Lemma 1, Theorem A and Theorem B of `RCGP_TC0_ROBUSTNESS_THEORY.md` |
| A2-RCGP sensitivity bound (C) | The adaptive centre couples the weights; not derived | Theory work |
| FRG-BO F4, JARBO J6 | Gates blocked in phase 1 | Only with a new idea |

---

## 6. Questions for the evaluating session

1. Do the five "wrapper" STOP decisions (JARBO, FRG-BO, A, B, C) stand, given the reviewer checklists?
   - Phase-1 handoff §9.
   - Spec-v2 handoff §13.
2. Is the theory target in §4.2 novel and tractable? What is the closest existing result on RCGP-UCB with unknown
   T_c? Specifically:
   - Is Theorem A (`reports/RCGP_TC0_ROBUSTNESS_THEORY.md`) more than Bogunovic, Krause & Scarlett 2020 with a
     count instead of a magnitude budget?
   - Do Lemma 1 step 3 (self-normalised bound with adversary-chosen weights, η = 0 on corrupted rounds) and the
     Theorem B lock-out proof survive an audit?
3. Should C3 be judged per-T instead of pooled? The d = 2, T = 256 value-adaptive cell is 13.25 [8.65, 18.3]. Does
   that change the N6 verdict for value-adaptive adversaries?
4. Where should the merged negative-results note be submitted, and which figures does it need? Candidates:
   `results/A7`, `B2`, `B8`, `C3`, `C5`, `C7` figures.
5. Is the GP-TS amplification (C5) worth a short separate study, or is it known?

---

## 7. File map (both phases)

| Path | Content |
|---|---|
| `OPERATING_RULES.md` | Owner rules added in chat |
| `handoff/`, `handoff_v2/` | The two specs, unchanged |
| `reports/RESEARCH_LOG_AND_HANDOFF.md` | Phase-1 handoff (with the spec-v2 update box) |
| `reports/FINAL_RESEARCH_REPORT.md`, `EXPERIMENTAL_SUMMARY.md`, `MATHEMATICAL_VERIFICATION.md`, `PAPER_RECOMMENDATION.md`, `PRIOR_ART_NOTES.md`, `WORKSHOP_NOTE_NEGATIVE_RESULTS.md` | Phase-1 reports |
| `reports/PRIOR_ART_READING_NOTES_DETAIL.md` | Details from the sub-agent paper reads (Cai–Scarlett, RGP-PE, RCGP-UCB, FITR), the RGP-PE citation list, and verified reference titles |
| `reports/SPEC_V2_RESEARCH_LOG_AND_HANDOFF.md` | Spec-v2 handoff |
| `reports/SPEC_V2_FINAL_REPORT.md` | Spec-v2 decision matrix |
| `reports/WORKSHOP_PAPER_MERGED.md`, `reports/paper_figures/` | Merged workshop paper (supersedes both workshop notes) |
| `reports/WORKSHOP_NOTE_SPEC_V2.md` | Spec-v2 workshop note |
| `reports/{A,B,C}_wave0/` | Spec-v2 Wave-0 theory reports |
| `reports/RCGP_TC0_ROBUSTNESS_THEORY.md` | Request 10: Theorem B (T_c := 0 not robust), Lemma 1, Theorem A, Proposition C, corrections log |
| `results/TC0_THEORY/`, `experiments/rcgp_tc0_theory_check.py` | Numerical checks for that report: 900 bandit runs, 270 coverage runs, `extras.json`. These are not counted in the 96,594 test runs |
| `results/<TEST>/` | Per-test config, raw rows, aggregate, report, status, figures |
| `src/bo_research/` | All method and engine code |
| `experiments/` | Drivers and analysis scripts |
| `jobs/kaggle/` | Kaggle job templates and the spec-v2 job scripts |
| `tools/kaggle_ops.py` | Kaggle launcher and watchdog |
| `tests/` | Unit tests (10 pass) |

---

## 8. Completeness audit (2026-12-15, after request 10)

The owner asked for a check that nothing is missing. This was done systematically rather than by re-reading.

| Check | Result |
|---|---|
| Run counts recomputed from every `results/*/status.json` | Spec v2: A 15,064 + B 16,310 + C 31,840 = 63,214. Phase 1: 33,380. Total 96,594. 0 failed. All match the reports |
| Every backticked path in `reports/*.md`, `README` and `results/*/test_report.md` | All exist. The only exceptions are paths relative to `src/bo_research/`, upstream-repo paths quoted in J0, the branch name, and the intentional mention of the removed `tests/test_freq_env.py` |
| Re-running `experiments/rcgp_tc0_theory_check.py` | All 7 output files identical byte for byte |
| `pytest tests/test_finite_engine.py` | 10 passed |
| Theory report re-audited line by line against the CSVs | Six errors found and fixed (§8 of that report). One unchecked number was replaced by a computed one |
| Propagation of the request-10 result | Added to: README, this index (§1 row 10, §3, §4, §5, §6, §7), spec-v2 handoff (§8 item 15, §11 Q1, §12, §14 and the reproduce block), spec-v2 final report, and the merged paper (§9 lesson 1, §10) |
| Secrets | `git grep` for Kaggle tokens finds nothing. Credentials exist only outside the repository |

**Known remaining weak points.** These are not errors, but the evaluator should know them:

- All proofs (C0, C1, A1′, B-S / B-L, Lemma 1, Theorem A, Theorem B) are self-audited only.
- Novelty has not been checked against the 2021–2026 literature.
- The merged paper has three references marked "[exact title to verify]". Two have since been verified (RCGP-UCB and FITR); the corrected titles are in `PRIOR_ART_READING_NOTES_DETAIL.md` §6. Sandberg et al. is still unverified.
