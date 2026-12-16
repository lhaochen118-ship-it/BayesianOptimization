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
- The real limit: within the hybrid's budget the certifier eliminates very little. Its final active set is 8–32
  of 32 arms after ≤ 5 epochs.

## Conclusion for the earlier frozen-rule FAILs (F1, F2, F10, F11)

- No bug was found that could explain them.
- They are explained by the width constants and by the short horizon (`FRPE_ROOT_CAUSE_AND_FIX.md`).
- The direction succeeds at long horizon (F13, F16 H1). Under the graded scale they are therefore
  SETUP-DEPENDENT or WEAK-NEG, not FAIL.
