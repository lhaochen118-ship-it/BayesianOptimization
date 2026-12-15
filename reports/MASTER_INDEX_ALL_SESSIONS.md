# Master index — everything produced in this chat (phase 1 + spec v2)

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
| 10 | "Prove RCGP-UCB with T_c = 0 is robust" | **Claim false in the worst case** (Theorem B: 2 in-plateau corruptions, or 3 asymptotically, give linear regret, confirmed in 30/30 seeds). Proved instead: a Ψ-free, magnitude-free known-count bound (Theorem A, linear in C) and robustness of T_c := 0 to far-outlier corruptions only (Proposition C) | `reports/RCGP_TC0_ROBUSTNESS_THEORY.md`, `results/TC0_THEORY/`, `experiments/rcgp_tc0_theory_check.py` |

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
   - Upstream RCGP's Forrester configuration flags ≈ 46% of clean points (phase-1 N3). The practical plateau's
     false positives at A = 10⁴σ (A3: up to 124 per run) are the same phenomenon from the other side.

---

## 4. Combined recommended next steps (ranked)

1. **Write up.** The merged draft exists (`reports/WORKSHOP_PAPER_MERGED.md`); finish its §13 checklist. Its title is "The Robust Surrogate Does the Work".
   Before submitting:
   - complete the literature search;
   - get an independent audit of three results: the C0 sharp TV lemma, the C1 counterexample, and the A T^{3/4}
     Ψ-penalty.
2. **Main theory target.** Find a regret bound for **FC-RCGP-UCB with T_c := 0** against an unknown FREQ adversary,
   with a width that charges only **in-plateau** corruptions. The idea is to use the actual weight w(y) ≈ 0 for
   out-of-plateau values instead of the supremum C_1 in RCGP Lemma 3. This explains A, B8, C7 and phase-1 J5 at once.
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
| Independent proof audit | No second reviewer available | A human or separate-session audit of C0, the C1 counterexample, A1′, and lemmas B-S / B-L |
| A2-RCGP sensitivity bound (C) | The adaptive centre couples the weights; not derived | Theory work |
| FRG-BO F4, JARBO J6 | Gates blocked in phase 1 | Only with a new idea |

---

## 6. Questions for the evaluating session

1. Do the five "wrapper" STOP decisions (JARBO, FRG-BO, A, B, C) stand, given the reviewer checklists?
   - Phase-1 handoff §9.
   - Spec-v2 handoff §13.
2. Is the theory target in §4.2 novel and tractable? What is the closest existing result on RCGP-UCB with unknown
   T_c?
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
| `reports/SPEC_V2_RESEARCH_LOG_AND_HANDOFF.md` | Spec-v2 handoff |
| `reports/SPEC_V2_FINAL_REPORT.md` | Spec-v2 decision matrix |
| `reports/WORKSHOP_PAPER_MERGED.md`, `reports/paper_figures/` | Merged workshop paper (supersedes both workshop notes) |
| `reports/WORKSHOP_NOTE_SPEC_V2.md` | Spec-v2 workshop note |
| `reports/{A,B,C}_wave0/` | Spec-v2 Wave-0 theory reports |
| `results/<TEST>/` | Per-test config, raw rows, aggregate, report, status, figures |
| `src/bo_research/` | All method and engine code |
| `experiments/` | Drivers and analysis scripts |
| `jobs/kaggle/` | Kaggle job templates and the spec-v2 job scripts |
| `tools/kaggle_ops.py` | Kaggle launcher and watchdog |
| `tests/` | Unit tests (10 pass) |
