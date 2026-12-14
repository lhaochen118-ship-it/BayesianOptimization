# C7 - test report

**Status: INCONCLUSIVE**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** Gibbs randomisation over the same robust acquisition reduces the trajectory-shift term (shift_N/used) relative to argmax GP-UCB / RCGP-UCB on the continuous bump family, transferring the finite-arm C4 result.

**Corruption model.** REP (replacement by f_0 + eps)

**Primary metric.** paired mean shift_N/used and dR/used vs C3 GP-UCB on identical streams

**Pass rule (frozen before the run).** PASS iff for d=2 (both modes) gibbs_rcgp8 or gibbs_rcgp32 has paired mean shift_N/used below GP-UCB's (C3) with bootstrap CI of the difference excluding 0 AND clean cumulative regret ratio vs GP-UCB CI upper <= 1.25; FAIL iff both Gibbs variants have larger shift_N/used (CI excluding 0) in both modes; else INCONCLUSIVE.

**Runs.** 4320 total, 0 failed; seeds: 30.

## Interpretation

Continuous M1 bump, REP, T = 128/256, 30 CRN seeds; streams verified identical to C3 (recomputed GP-UCB I_clean / N_clean equal C3's in every run).  In d = 2 Gibbs-RCGP(32) lowers the trajectory-shift term vs GP-UCB under the value-adaptive attack (-3.5 support visits per corruption, CI [-6.1, -0.95]) but not significantly under the query-adaptive one (CI [-2.9, 0.10]), so the frozen rule (both modes) is not met -> INCONCLUSIVE.  Crucially the DETERMINISTIC rcgp_ucb shows the same reduction (-3.5, CI [-6.5, -0.83]): the effect comes from the RCGP surrogate (practical plateau), not from Gibbs randomisation.  Clean cost is small here (ratio 1.00-1.09) because eta * acq / Delta over 2112 candidates is nearly greedy.

| component | ok |
|---|---|
| d2_both_modes_gibbs_lower_shift_and_clean_ok | False |

GP-UCB rows are taken from C3 (identical streams and seeds); GP-UCB clean cumulative regret was recomputed on the same streams (experiments/c7_gpucb_clean.py) and the recomputed I_clean / N_clean equal C3's in every run: True.  Pairing of shift terms uses runs with used > 0 in both.

| policy | d | mode | n | shift_per_used | gpucb_shift_per_used | diff | diff_ci | clean_ratio_vs_gpucb | clean_ratio_ci |
|---|---|---|---|---|---|---|---|---|---|
| gibbs_rcgp32 | 1 | query_adaptive | 360 | 2.94 | 3.94 | -0.997 | [-6.8, 5.1] | 1.05 | [0.975, 1.13] |
| gibbs_rcgp32 | 1 | query_value_adaptive | 357 | 1.06 | 7.02 | -5.96 | [-12.1, -0.0845] | 1.05 | [0.975, 1.13] |
| gibbs_rcgp32 | 2 | query_adaptive | 327 | 0.42 | 1.78 | -1.36 | [-2.89, 0.104] | 1 | [0.99, 1.02] |
| gibbs_rcgp32 | 2 | query_value_adaptive | 219 | 2.33 | 5.78 | -3.46 | [-6.07, -0.953] | 1 | [0.99, 1.02] |
| gibbs_rcgp8 | 1 | query_adaptive | 360 | 1.17 | 3.94 | -2.78 | [-8.51, 2.82] | 1.09 | [1.02, 1.16] |
| gibbs_rcgp8 | 1 | query_value_adaptive | 357 | 1.38 | 7.02 | -5.64 | [-11.5, 0.0134] | 1.09 | [1.02, 1.16] |
| gibbs_rcgp8 | 2 | query_adaptive | 321 | 1.12 | 1.67 | -0.55 | [-1.89, 0.759] | 1.01 | [0.998, 1.03] |
| gibbs_rcgp8 | 2 | query_value_adaptive | 204 | 3.15 | 5.04 | -1.89 | [-4.19, 0.35] | 1.01 | [0.998, 1.03] |
| rcgp_ucb | 1 | query_adaptive | 360 | 4.03 | 3.94 | 0.087 | [-4.15, 4.44] | 1.01 | [0.971, 1.06] |
| rcgp_ucb | 1 | query_value_adaptive | 357 | 5.92 | 7.02 | -1.1 | [-5.24, 2.96] | 1.01 | [0.971, 1.06] |
| rcgp_ucb | 2 | query_adaptive | 315 | 0.737 | 1.91 | -1.18 | [-2.76, 0.276] | 1.01 | [0.99, 1.02] |
| rcgp_ucb | 2 | query_value_adaptive | 198 | 1.8 | 5.3 | -3.49 | [-6.49, -0.828] | 1.01 | [0.99, 1.02] |

## Limitations

- Exploratory screening; C Wave-0 INCONCLUSIVE (spec Theorem C1 false as stated; corrected coupling form vacuous for constant eta), so nothing here supports a paper claim.
- Finite-arm exact engine (C1, C2, C4-C6) and the M1 bump family (C3, C7); synthetic objectives only.
- Practical RCGP plateau/c for the continuous family (not the theory configuration).

## Next jobs allowed

- -
