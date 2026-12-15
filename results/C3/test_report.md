# C3 - test report

**Status: FAIL**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** Under paired counterfactuals, GP-UCB's loss of informative observations per corruption exceeds the direct erasure (1 per corruption) by a reproducible, positive trajectory-shift term; the random policy has zero shift.

**Corruption model.** REP (replacement by f_0 + eps)

**Primary metric.** shift_N/used and direct_N/used (paired), and the I-decomposition

**Pass rule (frozen before the run).** PASS iff (i) random policy: shift_N == 0 and shift_I == 0 in every run (pairing check); (ii) direct_N == used in every run; (iii) GP-UCB d=2: paired mean shift_N/used has a 95% bootstrap CI excluding 0 for both modes; the sign of the shift term is reported, not assumed.

**Runs.** 4320 total, 0 failed; seeds: 30.

## Interpretation

Full grid (T = 128/256/512, d = 1/2, beta 1/2, 2 modes, 30 CRN seeds, 4320 runs incl. the random policy).  Pairing checks hold in every run: the random policy has zero shift and direct_N == used.  The frozen condition (iii) fails: pooled over T, GP-UCB d = 2 shift_N/used is 0.40, CI [-1.22, 1.94] (query-adaptive) and 3.75, CI [1.45, 5.96] (value-adaptive) -> FAIL.  The preliminary PASS on T <= 256 alone (1.83 / 5.29) does not survive T = 512, where the per-cell means are -3.71 / 0.84 with CIs spanning 0.  Mechanism: only ~2 corruptions are used per run, but the SD of shift_N grows with T (d = 2: 7.1 -> 20.5 -> 42.8 support visits), because one corruption can delay or advance discovery of the bump.  The shift term is therefore large in magnitude but not of a reproducible sign, which contradicts the 'reproducible positive term' in the hypothesis.  The value-adaptive attack does produce a significant positive shift when pooled.

## Pass-rule components

| component | ok |
|---|---|
| i_random_shift_zero_every_run | True |
| ii_direct_N_equals_used_every_run | True |
| iii_gpucb_d2_shift_ci_excludes_0_both_modes | False |

(ii) direct_N == N_cf - N_obs in every run: True (identity); direct_N == used (every corrupted round is in-support by construction): True.

GP-UCB d = 2, shift_N/used per mode: {"query_adaptive": {"mean": 0.39852941176470597, "ci": [-1.2227573529411764, 1.9428267973856206]}, "query_value_adaptive": {"mean": 3.752450980392157, "ci": [1.4507250816993462, 5.95594362745098]}}

## Decomposition per corruption (paired, explicit CRN)

| policy | d | beta | T | mode | n | shift_N/used | ci_shift | direct_N/used | total_N/used | shift_I/used | ci_shiftI | direct_I/used |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gp_ucb | 1 | 1 | 128 | query_adaptive | 90 | 4.02 | [0.2, 7.85] | 1 | 5.02 | 0.095 | [-0.0126, 0.202] | 0.0155 |
| gp_ucb | 1 | 1 | 128 | query_value_adaptive | 87 | 6.46 | [1.97, 10.8] | 1 | 7.46 | 0.175 | [0.0493, 0.299] | 0.0279 |
| gp_ucb | 1 | 1 | 256 | query_adaptive | 90 | 3.64 | [-7.1, 14.3] | 1 | 4.64 | 0.0953 | [-0.106, 0.293] | 0.0132 |
| gp_ucb | 1 | 1 | 256 | query_value_adaptive | 90 | 3.85 | [-5.92, 14] | 1 | 4.85 | 0.127 | [-0.0508, 0.31] | 0.018 |
| gp_ucb | 1 | 1 | 512 | query_adaptive | 90 | 11.3 | [-3.17, 25.6] | 1 | 12.3 | 0.119 | [-0.0647, 0.305] | 0.00635 |
| gp_ucb | 1 | 1 | 512 | query_value_adaptive | 90 | 22.1 | [3.12, 40.9] | 1 | 23.1 | 0.252 | [0.0187, 0.486] | 0.0118 |
| gp_ucb | 1 | 2 | 128 | query_adaptive | 90 | 2.7 | [-2.21, 7.37] | 1 | 3.7 | 0.0158 | [-0.117, 0.138] | 0.013 |
| gp_ucb | 1 | 2 | 128 | query_value_adaptive | 90 | 5.32 | [0.166, 10.1] | 1 | 6.32 | 0.0733 | [-0.0573, 0.193] | 0.0252 |
| gp_ucb | 1 | 2 | 256 | query_adaptive | 90 | 5.4 | [-5.42, 16.4] | 1 | 6.4 | 0.0781 | [-0.0804, 0.241] | 0.00966 |
| gp_ucb | 1 | 2 | 256 | query_value_adaptive | 90 | 12.4 | [0.894, 24.1] | 1 | 13.4 | 0.19 | [0.0238, 0.364] | 0.0152 |
| gp_ucb | 1 | 2 | 512 | query_adaptive | 90 | -8.65 | [-28.5, 11.6] | 1 | -7.65 | -0.0744 | [-0.249, 0.105] | 0.00564 |
| gp_ucb | 1 | 2 | 512 | query_value_adaptive | 90 | -7.36 | [-29.5, 14.8] | 1 | -6.36 | -0.0437 | [-0.228, 0.14] | 0.00855 |
| gp_ucb | 2 | 1 | 128 | query_adaptive | 81 | 0.64 | [-0.602, 2.04] | 1 | 1.64 | 0.176 | [-0.11, 0.544] | 0.111 |
| gp_ucb | 2 | 1 | 128 | query_value_adaptive | 66 | 1.95 | [0.717, 3.49] | 1 | 2.95 | 0.465 | [0.155, 0.893] | 0.22 |
| gp_ucb | 2 | 1 | 256 | query_adaptive | 87 | 6.26 | [3.27, 9.48] | 1 | 7.26 | 0.881 | [0.425, 1.37] | 0.0523 |
| gp_ucb | 2 | 1 | 256 | query_value_adaptive | 66 | 13.2 | [8.65, 18.3] | 1 | 14.2 | 2.01 | [1.22, 2.91] | 0.148 |
| gp_ucb | 2 | 1 | 512 | query_adaptive | 87 | -0.832 | [-4.86, 2.89] | 1 | 0.168 | -0.156 | [-0.593, 0.239] | 0.0475 |
| gp_ucb | 2 | 1 | 512 | query_value_adaptive | 72 | 1.59 | [-4.65, 7.1] | 1 | 2.59 | 0.0566 | [-0.737, 0.708] | 0.103 |
| gp_ucb | 2 | 2 | 128 | query_adaptive | 78 | 0.672 | [-0.427, 1.84] | 1 | 1.67 | 0.0999 | [-0.0847, 0.304] | 0.102 |
| gp_ucb | 2 | 2 | 128 | query_value_adaptive | 66 | 2.5 | [1.35, 3.77] | 1 | 3.5 | 0.355 | [0.153, 0.585] | 0.2 |
| gp_ucb | 2 | 2 | 256 | query_adaptive | 87 | -0.452 | [-2.52, 1.83] | 1 | 0.548 | -0.0279 | [-0.306, 0.291] | 0.0413 |
| gp_ucb | 2 | 2 | 256 | query_value_adaptive | 57 | 3.16 | [-0.56, 7.26] | 1 | 4.16 | 0.369 | [-0.119, 0.906] | 0.114 |
| gp_ucb | 2 | 2 | 512 | query_adaptive | 90 | -3.71 | [-10.9, 3.09] | 1 | -2.71 | -0.298 | [-0.866, 0.215] | 0.0362 |
| gp_ucb | 2 | 2 | 512 | query_value_adaptive | 81 | 0.84 | [-7.88, 9.06] | 1 | 1.84 | 0.0364 | [-0.643, 0.659] | 0.0845 |
| random | 1 | 1 | 128 | query_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0173 |
| random | 1 | 1 | 128 | query_value_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0282 |
| random | 1 | 1 | 256 | query_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0136 |
| random | 1 | 1 | 256 | query_value_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.019 |
| random | 1 | 1 | 512 | query_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.00748 |
| random | 1 | 1 | 512 | query_value_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0112 |
| random | 1 | 2 | 128 | query_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0159 |
| random | 1 | 2 | 128 | query_value_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0259 |
| random | 1 | 2 | 256 | query_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0101 |
| random | 1 | 2 | 256 | query_value_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0151 |
| random | 1 | 2 | 512 | query_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.00519 |
| random | 1 | 2 | 512 | query_value_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.00841 |
| random | 2 | 1 | 128 | query_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0876 |
| random | 2 | 1 | 128 | query_value_adaptive | 78 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.211 |
| random | 2 | 1 | 256 | query_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0634 |
| random | 2 | 1 | 256 | query_value_adaptive | 75 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.141 |
| random | 2 | 1 | 512 | query_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0467 |
| random | 2 | 1 | 512 | query_value_adaptive | 87 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.109 |
| random | 2 | 2 | 128 | query_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0748 |
| random | 2 | 2 | 128 | query_value_adaptive | 69 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.178 |
| random | 2 | 2 | 256 | query_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0568 |
| random | 2 | 2 | 256 | query_value_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.127 |
| random | 2 | 2 | 512 | query_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0473 |
| random | 2 | 2 | 512 | query_value_adaptive | 90 | 0 | [0, 0] | 1 | 1 | 0 | [0, 0] | 0.0803 |

M2 re-analysis for comparison (same-session pairing): GP-UCB d=2 total 2.62 (query) / 4.54 (value) per corruption, i.e. shift 1.62 / 3.54, direct 1.0; random: shift 0.

## Limitations

- Exploratory screening; C Wave-0 INCONCLUSIVE (spec Theorem C1 false as stated; corrected coupling form vacuous for constant eta), so nothing here supports a paper claim.
- Finite-arm exact engine (C1, C2, C4-C6) and the M1 bump family (C3, C7); synthetic objectives only.
- d = 4 excluded (spec: rare-hit resolution problems).

## Next jobs allowed

- C4-C7
