# FRPE / FRPE-Med / hybrid — code audit (2026-12-16; graded-verdict rule, OPERATING_RULES §6)

Purpose: before keeping any FAIL, check that the negative results are not caused by bugs.
Status: SELF_AUDITED_ONLY. This is one agent's audit; no independent second audit has been run.

## Checks run

Script: scratchpad `audit.py`, reproducible from this description.

| # | Check | Result |
|---|---|---|
| 1 | `_knapsack_max` vs brute-force enumeration (300 random instances, k ≤ 3 arms, C ≤ 4, with inf entries) | 0 mismatches |
| 2 | `_bias_table` Monte Carlo (n = 41, c = 3, worst-case replacement of the c lowest values by +50; 20 000 draws; nominal levels 0.05 + 0.05) | violation rate 0.027 ≤ 0.10: bound valid and not vacuous |
| 3 | Reproducibility: re-running two F16 rows (rbf, 5e4, C = 8, seed 0, two hybrids) after the D17/D18 code changes | identical to the last digit |
| 4 | Pairing: the objective f for a seed is identical across policies (`stream(seed, 11)`) | yes |
| 5 | FRPE-Med coverage counter (ucb/lcb, intersected intervals) | 1.0 in every cell of F11, F13 and F16 |
| 6 | Line-by-line read of `median_variant.py`: odd-n median, τ quantile, s², bias table, threshold search (reward-independent: depends on n and sd only), elimination, finalise | no correctness bug |
| 7 | Hybrid accounting: certifier pulls ≤ certifier budget | yes (714 ≤ 1414) |

## Finding: a performance issue, not a correctness bug → D21

The hybrid's certifier is built with budget ≈ 2·rc·√T. Once its next epoch, enlarged by the repeat floor, no longer
fits that budget, it **finalises**. From then on its active set is frozen, even though about half of the budget
is still unused.

Example: rc = 5, T = 2e4. The certifier used 714 of its 1414 pulls.

Fix (D21, flag `cf=1`): build the certifier with the full horizon T as budget, keeping the same share schedule.
This is valid because the guarantee holds for any horizon ≥ its pulls.
- Single-seed quick check at T = 2e4, C = 8: regret 2164 → 1553.
- **F20 (80 runs, 10 seeds) did NOT confirm this.** cf = 1 is neutral to slightly worse (1.03–1.14× the same
  hybrid). The single-seed number does not generalise.
- The finalisation issue is real, but it is not what limits performance.
- The real limit: within the hybrid's budget the certifier eliminates very little. Its final active set is 4–32
  of 32 arms, after at most 10 certifier epochs (F20).

## Conclusion for the earlier frozen-rule FAILs (F1, F2, F10, F11)

- No bug was found that could explain them.
- They are explained by the width constants and by the short horizon (`FRPE_ROOT_CAUSE_AND_FIX.md`).
- The direction succeeds at long horizon (F13, F16 H1). Under the graded scale they are therefore
  SETUP-DEPENDENT or WEAK-NEG, not FAIL.

## Report-vs-data verification (2026-12-16, script `experiments/frpe_aux/verify.py`)

The owner asked again whether anything was missing or wrong. Every number in the FRPE reports was compared
against `results/FRPE/*/raw_results.csv` and `status.json` **by script**, not by reading. Errors found and fixed:

1. **FRPE-Med vs FRPE improvement** was stated as "2.4–3.2×".
   - True values: 1.3–3.2× in corrupted cells (only 1.3× at T = 1e4, C = 64) and 1.2–1.4× in clean cells.
   - Fixed in the root-cause report, the next-directions file, the handoff and the master index.
2. **F10 ratio "5–8.5"** omitted the clean cells. Corrupted cells are 5.1–8.5; clean cells are **11.8–12.2**.
3. **Test counts.**
   - The first FRPE report said 15 PASS; the true count is 14.
   - The handoff scoreboard said 16 PASS; the true count is 15.
   - The complete handoff said 17 PASS, double-counting F12's D15 rows and the F16-H1 hypothesis; the true count is
     15.
4. **`seeds` in status.json and test_report.md** was hard-coded to 20 by the script.
   - True values: F7 30; F9, F10, F11, F13, F14 and F15 10. F12 lacked the fields.
   - Fixed in the files and in the script, which now uses `d.seed.nunique()`.
5. **F20 diagnostic** said "active 8–32, ≤ 5 epochs". True values: active 4–32, up to 10 certifier epochs.
6. **Practical-width coverage** said "0.1–0.2". The true pooled clean value is 0.15 (1.0 in corrupted cells).
7. **F16 table, rbf 5e4 clean cell**: rounding (10.2 [8.9, 11.7]). Exact values: 10.23 [8.95, 11.69].
8. The **D15 sanity table** (§9 of the root-cause report) had no saved raw output. It was re-run and reproduced
   exactly; the output is saved.

Verified correct:
- F1 means (157.6 / 185.0 / 27.6 / 72.8);
- the F10, F11, F13, F14 and F15 tables and ratios;
- all F12 lock-out numbers;
- the F16 table (35 of 36 entries exact to 0.01, 1 rounding);
- F16 coverage 1.0, F11 coverage 1.0;
- the run counts of every test.

Not verifiable from saved data: the per-epoch diagnostic numbers in §1 of the root-cause report (Z ≈ 25, width
190–1598). They came from `experiments/frpe_aux/diag.py`, which is now in the repo.

## Round 3 (2026-12-16, second "check again" request)

Scope: every remaining numeric claim. That covers the F0–F9 scoreboard, root-cause §1–§8, the theory-constant
claims and the batch-3 results. Single-seed diagnostics were re-run, not trusted.

Errors found and fixed:
1. Root-cause §2, Fix 2: "about 3–4× better than FRPE, about 1.8× worse than FC[0]" (single seed). True: 2.8–4.3×
   and 1.8–1.9×.
2. Root-cause §3 bottom line: "about 3–4× lower regret" contradicted F11. True (10 seeds): 1.3–3.2× in corrupted
   cells, 1.2–1.4× in clean cells.
3. Root-cause §3: certification costs "2–8×". True (F11): 2.0–4.5× in corrupted cells and **8.8–9.6× in clean
   cells**.
4. Root-cause §8, F12 hybrid ρ = 0.1 row: 0.0225 / 0.0067 / 0.053 / 0.014 did not match the data.
   - True: 0.0265 / 0.0063 / 0.0533 / 0.0141.
   - The old numbers came from the first F12 run, before F12 was re-run with the D15 variant.
5. Root-cause header said `diag.py` is not in the repo. It is now, and its numbers were re-run exactly.
6. Scoreboard F5 "197 → 332" did not say it is the mean of the two r = 0.5 cells. Now stated, with per-cell
   values.
7. Scoreboard F6 "only near-tie 326 vs 343" hid the per-cell picture. At d = 6, T = 1000, C = 0, FRPE[practical]
   is better than FC[0] (282 vs 341); at C = 4 it is worse (371 vs 346). Now stated.

Analysis gap found and fixed:
- The ratio of means hides a per-seed reversal in rbf small-C cells, caused by FC[0]'s heavy tail. Added
  `median_check.py` and the per-seed table (root-cause §12), plus D26.

Verified correct in round 3:
- F3 (FC[0] 27 vs GP-UCB 503; FRPE > FC[0] in 100% of cells), F4 (215.4 / 215.6 / 215.6), F7 (0.475, 0.433),
  F0 (600).
- KNOWN-CAP coverage 1.0 in F0–F10.
- Root-cause §4 growth factors (×4.69, ×2.08), §6 (≈ 0.105 per round), §8 table (re-bootstrapped; CI ends differ
  by ≤ 0.02 from RNG).
- §9 D15 sanity, the T2 cap table (0, 0, 0, 2, 6, 15 for T ≤ 1e7).
- T1 vacuity, checked for T ≤ 1e7: clean bound R/T = 385 → 8.4 > 2B = 3.
- T = 1e8 row (finished later): γ = 146.5, R/T = 3.17 > 3, so the bound is still vacuous, and C_cap = 42 matches
  the T2 table.
- "Vacuous for T ≲ 1e8" is therefore **confirmed**: the bound is vacuous through T = 1e8 and only just
  (3.17 vs 3). Output: `results/FRPE/T1_vacuity_check.txt`.

## Round 4 (2026-12-16): full re-read and cross-document consistency check

Every FRPE report was re-read line by line, and each number was checked against `results/FRPE/*` by script. Errors found and fixed:

1. **Stale "running" statements** after batch 3 had finished: handoff, NEXT_DIRECTIONS (F20), ROOT_CAUSE ("being screened/tested"), MASTER row 14. Fixed.
2. **D11's own success rule was never compared with its outcome.** The rule was not met (clean premium 3.2–5.6×). This is now disclosed in NEXT_DIRECTIONS.
3. **D15's original rule** (clean ≤ 1.5, corrupted ≤ 1.0) was stricter than the rule frozen later for F16-H2. This is now disclosed.
4. **Unrecorded D20 deviation:** it used K = 64 random arms, not the 16×16 grid in the plan. Now disclosed.
5. **F1 confidence width and n_min were wrong.** The text said "width ≈ 9–30 / 25–30, n_min ≤ 3–6". Measured values:
   - clean width 6.8–10.4;
   - median width 31.5 / 55 / 103 / 198 for C = 1 / 2 / 4 / 8;
   - n_min median 1, 90th percentile 2, max 63.
   
   Fixed in RESEARCH_LOG, THEORY and NEXT_DIRECTIONS D3.
6. **ROOT_CAUSE:**
   - "CI below 1 in 8 of 10 cells" → 7 of 10.
   - "FRPE-Med best at T ≥ 2e5" → only at T = 5e5 (Matérn 2e5 C = 64: FRPE-Med 0.90 vs hybrid 0.63).
   - "Hybrid best all-round" qualified as "by mean".
7. **Handoff:**
   - "rc = 5 best in corrupted cells" was not true at 5e5, and holds only by mean in rbf C = 8.
   - The Cause-C "7×" was a single seed; the 10-seed value is 12×.
   - Alarm rate is 0–30% across the full F17 sweep.
8. **Wrong ranges:**
   - F20 active set "8–32" → 4–32.
   - F12 ranges → 0.0035–0.0141 / 0.0048–0.0091.
   - A leftover F11 "2.4–3.2" removed.
   - F16 status_note CI uppers → 0.80–1.21.
9. **F16 headline rounding:** "2.6–3.6×" → 2.6–3.7×. 1/0.380 = 2.63 and 1/0.274 = 3.65. Fixed in README, MASTER row 13 and ROOT_CAUSE.
10. **Stale template limitation in 18 `status.json` / `test_report.md` files** (F0–F7, F9–F11, F13–F15, F17–F20). They said "d = 1 unless stated; T ≤ 1000", but the runs used T up to 5e5 and d = 2 (F6, F19). The line is now generated from the run rows in `frpe_finite_screen.py` and was rewritten in the existing files with a correction marker.

**Root cause of rounds 2–4.** Numbers were written from memory or from earlier partial runs, not re-derived from the final CSVs. A template string in the finalizer was never updated when the horizon grew. Status text was not refreshed when jobs finished. From now on, every number in a report is re-derived by script before each push.
