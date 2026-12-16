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
