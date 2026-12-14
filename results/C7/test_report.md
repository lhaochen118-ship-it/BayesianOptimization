# C7 - test report

**Status: INCONCLUSIVE**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** Gibbs randomisation over the same robust acquisition reduces the trajectory-shift term (shift_N/used) relative to argmax GP-UCB / RCGP-UCB on the continuous bump family, transferring the finite-arm C4 result.

**Corruption model.** REP (replacement by f_0 + eps)

**Primary metric.** paired mean shift_N/used and dR/used vs C3 GP-UCB on identical streams

**Pass rule (frozen before the run).** PASS iff for d=2 (both modes) gibbs_rcgp8 or gibbs_rcgp32 has paired mean shift_N/used below GP-UCB's (C3) with bootstrap CI of the difference excluding 0 AND clean cumulative regret ratio vs GP-UCB CI upper <= 1.25; FAIL iff both Gibbs variants have larger shift_N/used (CI excluding 0) in both modes; else INCONCLUSIVE.

**Runs.** 4320 total, 0 failed; seeds: 30.

| component | ok |
|---|---|
| d2_both_modes_gibbs_lower_shift_and_clean_ok | False |

GP-UCB rows are taken from C3 (identical streams and seeds).

| policy | d | mode | shift_per_used | gpucb_shift_per_used | diff | diff_ci | clean_ratio_vs_gpucb | clean_ratio_ci |
|---|---|---|---|---|---|---|---|---|
| gibbs_rcgp32 | 1 | query_adaptive | 2.94 | 3.94 | -0.997 | [-6.8, 5.1] | None | [nan, nan] |
| gibbs_rcgp32 | 1 | query_value_adaptive | 1.06 | 7.02 | -5.96 | [-12.1, -0.0845] | None | [nan, nan] |
| gibbs_rcgp32 | 2 | query_adaptive | 0.42 | 1.78 | -1.36 | [-2.89, 0.104] | None | [nan, nan] |
| gibbs_rcgp32 | 2 | query_value_adaptive | 2.33 | 5.78 | -3.46 | [-6.07, -0.953] | None | [nan, nan] |
| gibbs_rcgp8 | 1 | query_adaptive | 1.17 | 3.94 | -2.78 | [-8.51, 2.82] | None | [nan, nan] |
| gibbs_rcgp8 | 1 | query_value_adaptive | 1.38 | 7.02 | -5.64 | [-11.5, 0.0134] | None | [nan, nan] |
| gibbs_rcgp8 | 2 | query_adaptive | 1.12 | 1.67 | -0.55 | [-1.89, 0.759] | None | [nan, nan] |
| gibbs_rcgp8 | 2 | query_value_adaptive | 3.15 | 5.04 | -1.89 | [-4.19, 0.35] | None | [nan, nan] |
| rcgp_ucb | 1 | query_adaptive | 4.03 | 3.94 | 0.087 | [-4.15, 4.44] | None | [nan, nan] |
| rcgp_ucb | 1 | query_value_adaptive | 5.92 | 7.02 | -1.1 | [-5.24, 2.96] | None | [nan, nan] |
| rcgp_ucb | 2 | query_adaptive | 0.737 | 1.91 | -1.18 | [-2.76, 0.276] | None | [nan, nan] |
| rcgp_ucb | 2 | query_value_adaptive | 1.8 | 5.3 | -3.49 | [-6.49, -0.828] | None | [nan, nan] |

## Limitations

- Exploratory screening; C Wave-0 INCONCLUSIVE (spec Theorem C1 false as stated; corrected coupling form vacuous for constant eta), so nothing here supports a paper claim.
- Finite-arm exact engine (C1, C2, C4-C6) and the M1 bump family (C3, C7); synthetic objectives only.
- Practical RCGP plateau/c for the continuous family (not the theory configuration).

## Next jobs allowed

- -
