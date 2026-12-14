# C4 - test report

**Status: INCONCLUSIVE**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** The trajectory-shift amplification (regret change per corruption beyond the direct erased information) is not specific to GP-UCB, and the Gibbsized robust policy (Gibbs-RCGP) has a better robustness/regret trade-off than strong robust baselines.

**Corruption model.** REP (bump: rep_in_support; gp: rep_value) and FREQ query-adaptive (A = 100 sigma)

**Primary metric.** paired cumulative regret; shift_I/used; coupling proxy

**Pass rule (frozen before the run).** C main-branch PASS iff ALL of: (i) under REP the paired mean shift_I (bump) has 95% CI > 0 for GP-UCB[d/3] AND for at least one other policy; (ii) some Gibbs-RCGP variant (eta in {0.1,0.5,1,8,32}, theory or {u} schedule; Holm-corrected over the 7 variants) has corrupted cumulative regret below the best of {FC[0], FC{u}[0], RGP-PE[oracle]} with paired ratio CI upper < 1 in at least one corrupted cell and in no cell CI lower > 1; (iii) its clean ratio vs GP-UCB{u} has CI upper <= 1.25; (iv) the path-wise coupling proxy covers the mean |dR| (mean dR <= mean Bhat) in every cell for every policy with defined q.  FAIL iff (ii) fails with Gibbs-RCGP strictly worse (ratio CI lower > 1) than FC[0] in every corrupted cell, or shift_I CI includes 0 for all policies.  Else INCONCLUSIVE.

**Runs.** 7560 total, 0 failed; seeds: 30.

## Interpretation

(1) Trajectory shift is policy-specific.  Under REP on the finite bump, GP-UCB's shift is small and not significant (shift_N/used 0.48, shift_I CI includes 0), while GP-TS shows a large positive shift (2.91 support visits lost per corruption beyond the 1 erased, dR about +20).  So the M2 'amplification' is not a generic GP-UCB property in this finite setting; it appears for the randomised GP-TS.  Under FREQ (A = 100 sigma) every non-robust policy loses the bump region after one corruption (dR about 80-104), every RCGP policy is unaffected.
(2) Gibbs-RCGP with the spec grid eta in {0.1, 0.5, 1} is close to uniform sampling: clean regret 108-173 vs 23-43 for the UCB/TS baselines.  Larger eta (32) approaches RCGP-UCB: clean 43-50 (bump), 27-30 (gp), and the lowest sensitivity among competitive policies under rep_value on the GP objective (dR 16 vs 22-26 for FC[0] / FC{u}[0]), but no Gibbs variant beats the best robust baseline with Holm-significance in any cell and none meets the clean-cost bound (ratio vs GP-UCB{u} <= 1.25).
(3) The coupling proxy B_hat covers mean dR in every cell but is vacuous (B_hat / (G T) about 0.93-0.96 except for near-uniform Gibbs policies), confirming the Wave-0 analysis.
Verdict INCONCLUSIVE by the frozen rule (the FAIL clause 'strictly worse than FC[0] in every corrupted cell' is not met).  Substantively negative for the Gibbs method: randomisation lowers sensitivity only by paying clean regret.

## Pass-rule components

| component | ok |
|---|---|
| i_shift_I_ci_gt0_gpucb_and_another | False |
| ii_gibbs_beats_best_robust_somewhere_never_worse | False |
| iii_clean_ratio_vs_GP-UCB{u}_le_1.25 | False |
| iv_coupling_proxy_covers_mean_dR | True |

(i) is evaluated per corruption (shift_I/used pooled over C in {1,2,4,8}) on the bump objective under REP.

## Trajectory-shift term under REP (bump)

| policy | n | mean | ci | shiftN_per_used |
|---|---|---|---|---|
| FC[0] | 120 | -0.222 | [-4.21, 3.74] | 0.477 |
| FC{u}[0] | 120 | 3.34 | [-2.04, 8.51] | 0.758 |
| GP-TS | 120 | 50.4 | [40.3, 61.4] | 2.91 |
| GP-UCB[d/3] | 120 | -0.222 | [-4.21, 3.74] | 0.477 |
| GP-UCB{u} | 120 | 3.34 | [-2.04, 8.51] | 0.758 |
| Gibbs-GP(32) | 120 | -2.65 | [-6.35, 0.857] | 0.298 |
| Gibbs-RCGP(0.1) | 120 | 0.714 | [0.554, 0.888] | 0.049 |
| Gibbs-RCGP(0.5) | 120 | 2.02 | [1.6, 2.43] | 0.372 |
| Gibbs-RCGP(1) | 120 | 4.16 | [3.25, 5.07] | 0.852 |
| Gibbs-RCGP(32) | 120 | -2.65 | [-6.35, 0.857] | 0.298 |
| Gibbs-RCGP(8) | 120 | 7.58 | [5, 10.2] | 1.2 |
| Gibbs-RCGP{u}(32) | 120 | 0.541 | [-3.83, 4.89] | 0.908 |
| Gibbs-RCGP{u}(8) | 120 | 6.53 | [3.6, 9.52] | 1.37 |
| RGP-PE[oracle] | 120 | -0.188 | [-0.531, 0.104] | 0.0573 |

## Gibbs-RCGP variants vs best robust baseline per cell (Holm over all variant x cell tests)

| variant | objective | adversary | C | best_robust | ratio | ci | p_holm |
|---|---|---|---|---|---|---|---|
| Gibbs-RCGP(0.1) | bump | query_adaptive | 1 | FC{u}[0] | 3.13 | [3.03, 3.24] | 2.09e-07 |
| Gibbs-RCGP(0.5) | bump | query_adaptive | 1 | FC{u}[0] | 3.04 | [2.94, 3.14] | 2.09e-07 |
| Gibbs-RCGP(1) | bump | query_adaptive | 1 | FC{u}[0] | 2.94 | [2.84, 3.04] | 2.09e-07 |
| Gibbs-RCGP(8) | bump | query_adaptive | 1 | FC{u}[0] | 1.96 | [1.9, 2.04] | 2.09e-07 |
| Gibbs-RCGP(32) | bump | query_adaptive | 1 | FC{u}[0] | 1.34 | [1.29, 1.39] | 2.09e-07 |
| Gibbs-RCGP{u}(8) | bump | query_adaptive | 1 | FC{u}[0] | 1.85 | [1.78, 1.92] | 2.09e-07 |
| Gibbs-RCGP{u}(32) | bump | query_adaptive | 1 | FC{u}[0] | 1.17 | [1.13, 1.22] | 1.03e-06 |
| Gibbs-RCGP(0.1) | bump | query_adaptive | 2 | FC{u}[0] | 3.08 | [2.99, 3.17] | 2.09e-07 |
| Gibbs-RCGP(0.5) | bump | query_adaptive | 2 | FC{u}[0] | 2.98 | [2.89, 3.07] | 2.09e-07 |
| Gibbs-RCGP(1) | bump | query_adaptive | 2 | FC{u}[0] | 2.88 | [2.8, 2.97] | 2.09e-07 |
| Gibbs-RCGP(8) | bump | query_adaptive | 2 | FC{u}[0] | 1.92 | [1.87, 1.98] | 2.09e-07 |
| Gibbs-RCGP(32) | bump | query_adaptive | 2 | FC{u}[0] | 1.34 | [1.29, 1.38] | 2.09e-07 |
| Gibbs-RCGP{u}(8) | bump | query_adaptive | 2 | FC{u}[0] | 1.8 | [1.75, 1.85] | 2.09e-07 |
| Gibbs-RCGP{u}(32) | bump | query_adaptive | 2 | FC{u}[0] | 1.16 | [1.12, 1.21] | 3.65e-06 |
| Gibbs-RCGP(0.1) | bump | query_adaptive | 4 | FC{u}[0] | 3.02 | [2.92, 3.12] | 2.09e-07 |
| Gibbs-RCGP(0.5) | bump | query_adaptive | 4 | FC{u}[0] | 2.9 | [2.81, 3] | 2.09e-07 |
| Gibbs-RCGP(1) | bump | query_adaptive | 4 | FC{u}[0] | 2.79 | [2.7, 2.89] | 2.09e-07 |
| Gibbs-RCGP(8) | bump | query_adaptive | 4 | FC{u}[0] | 1.88 | [1.82, 1.95] | 2.09e-07 |
| Gibbs-RCGP(32) | bump | query_adaptive | 4 | FC{u}[0] | 1.31 | [1.27, 1.35] | 2.09e-07 |
| Gibbs-RCGP{u}(8) | bump | query_adaptive | 4 | FC{u}[0] | 1.75 | [1.69, 1.8] | 2.09e-07 |
| Gibbs-RCGP{u}(32) | bump | query_adaptive | 4 | FC{u}[0] | 1.16 | [1.12, 1.2] | 3.65e-06 |
| Gibbs-RCGP(0.1) | bump | query_adaptive | 8 | FC{u}[0] | 3.05 | [2.96, 3.15] | 2.09e-07 |
| Gibbs-RCGP(0.5) | bump | query_adaptive | 8 | FC{u}[0] | 2.9 | [2.81, 2.99] | 2.09e-07 |
| Gibbs-RCGP(1) | bump | query_adaptive | 8 | FC{u}[0] | 2.78 | [2.69, 2.87] | 2.09e-07 |
| Gibbs-RCGP(8) | bump | query_adaptive | 8 | FC{u}[0] | 1.89 | [1.83, 1.95] | 2.09e-07 |
| Gibbs-RCGP(32) | bump | query_adaptive | 8 | FC{u}[0] | 1.32 | [1.28, 1.37] | 2.09e-07 |
| Gibbs-RCGP{u}(8) | bump | query_adaptive | 8 | FC{u}[0] | 1.76 | [1.7, 1.82] | 2.09e-07 |
| Gibbs-RCGP{u}(32) | bump | query_adaptive | 8 | FC{u}[0] | 1.16 | [1.11, 1.22] | 4.1e-06 |
| Gibbs-RCGP(0.1) | bump | rep_in_support | 1 | FC{u}[0] | 3 | [2.92, 3.1] | 2.09e-07 |
| Gibbs-RCGP(0.5) | bump | rep_in_support | 1 | FC{u}[0] | 2.93 | [2.84, 3.03] | 2.09e-07 |
| Gibbs-RCGP(1) | bump | rep_in_support | 1 | FC{u}[0] | 2.84 | [2.75, 2.94] | 2.09e-07 |
| Gibbs-RCGP(8) | bump | rep_in_support | 1 | FC{u}[0] | 1.91 | [1.86, 1.97] | 2.09e-07 |
| Gibbs-RCGP(32) | bump | rep_in_support | 1 | FC{u}[0] | 1.28 | [1.24, 1.32] | 2.09e-07 |
| Gibbs-RCGP{u}(8) | bump | rep_in_support | 1 | FC{u}[0] | 1.77 | [1.72, 1.83] | 2.09e-07 |
| Gibbs-RCGP{u}(32) | bump | rep_in_support | 1 | FC{u}[0] | 1.14 | [1.1, 1.19] | 1.66e-05 |
| Gibbs-RCGP(0.1) | bump | rep_in_support | 2 | FC{u}[0] | 3.1 | [2.98, 3.23] | 2.09e-07 |
| Gibbs-RCGP(0.5) | bump | rep_in_support | 2 | FC{u}[0] | 3.03 | [2.91, 3.16] | 2.09e-07 |
| Gibbs-RCGP(1) | bump | rep_in_support | 2 | FC{u}[0] | 2.94 | [2.82, 3.07] | 2.09e-07 |
| Gibbs-RCGP(8) | bump | rep_in_support | 2 | FC{u}[0] | 1.98 | [1.91, 2.06] | 2.09e-07 |
| Gibbs-RCGP(32) | bump | rep_in_support | 2 | FC{u}[0] | 1.32 | [1.27, 1.38] | 2.09e-07 |
| Gibbs-RCGP{u}(8) | bump | rep_in_support | 2 | FC{u}[0] | 1.83 | [1.76, 1.9] | 2.09e-07 |
| Gibbs-RCGP{u}(32) | bump | rep_in_support | 2 | FC{u}[0] | 1.17 | [1.11, 1.22] | 1.91e-05 |
| Gibbs-RCGP(0.1) | bump | rep_in_support | 4 | FC{u}[0] | 2.89 | [2.73, 3.05] | 2.09e-07 |
| Gibbs-RCGP(0.5) | bump | rep_in_support | 4 | FC{u}[0] | 2.85 | [2.69, 3.01] | 2.09e-07 |
| Gibbs-RCGP(1) | bump | rep_in_support | 4 | FC{u}[0] | 2.77 | [2.62, 2.92] | 2.09e-07 |
| Gibbs-RCGP(8) | bump | rep_in_support | 4 | FC{u}[0] | 1.91 | [1.82, 2.01] | 2.09e-07 |
| Gibbs-RCGP(32) | bump | rep_in_support | 4 | FC{u}[0] | 1.25 | [1.2, 1.31] | 8.08e-07 |
| Gibbs-RCGP{u}(8) | bump | rep_in_support | 4 | FC{u}[0] | 1.77 | [1.67, 1.87] | 2.09e-07 |
| Gibbs-RCGP{u}(32) | bump | rep_in_support | 4 | FC{u}[0] | 1.08 | [1.01, 1.15] | 0.449 |
| Gibbs-RCGP(0.1) | bump | rep_in_support | 8 | FC{u}[0] | 2.23 | [2.09, 2.4] | 2.09e-07 |
| Gibbs-RCGP(0.5) | bump | rep_in_support | 8 | FC{u}[0] | 2.21 | [2.07, 2.38] | 2.09e-07 |
| Gibbs-RCGP(1) | bump | rep_in_support | 8 | FC{u}[0] | 2.18 | [2.04, 2.34] | 2.09e-07 |
| Gibbs-RCGP(8) | bump | rep_in_support | 8 | FC{u}[0] | 1.6 | [1.49, 1.72] | 2.09e-07 |
| Gibbs-RCGP(32) | bump | rep_in_support | 8 | FC{u}[0] | 1.05 | [0.972, 1.14] | 1 |
| Gibbs-RCGP{u}(8) | bump | rep_in_support | 8 | FC{u}[0] | 1.5 | [1.4, 1.61] | 2.09e-07 |
| Gibbs-RCGP{u}(32) | bump | rep_in_support | 8 | FC{u}[0] | 1.06 | [0.947, 1.19] | 1 |
| Gibbs-RCGP(0.1) | gp | query_adaptive | 1 | FC{u}[0] | 7.52 | [6.7, 8.35] | 2.09e-07 |
| Gibbs-RCGP(0.5) | gp | query_adaptive | 1 | FC{u}[0] | 6.16 | [5.53, 6.81] | 2.09e-07 |
| Gibbs-RCGP(1) | gp | query_adaptive | 1 | FC{u}[0] | 4.96 | [4.5, 5.43] | 2.09e-07 |
| Gibbs-RCGP(8) | gp | query_adaptive | 1 | FC{u}[0] | 1.81 | [1.71, 1.93] | 2.09e-07 |
| Gibbs-RCGP(32) | gp | query_adaptive | 1 | FC{u}[0] | 1.31 | [1.26, 1.35] | 2.09e-07 |
| Gibbs-RCGP{u}(8) | gp | query_adaptive | 1 | FC{u}[0] | 1.71 | [1.61, 1.81] | 2.09e-07 |
| Gibbs-RCGP{u}(32) | gp | query_adaptive | 1 | FC{u}[0] | 1.19 | [1.13, 1.25] | 2.98e-05 |
| Gibbs-RCGP(0.1) | gp | query_adaptive | 2 | FC{u}[0] | 7.51 | [6.69, 8.35] | 2.09e-07 |
| Gibbs-RCGP(0.5) | gp | query_adaptive | 2 | FC{u}[0] | 6.13 | [5.53, 6.75] | 2.09e-07 |
| Gibbs-RCGP(1) | gp | query_adaptive | 2 | FC{u}[0] | 4.94 | [4.5, 5.4] | 2.09e-07 |
| Gibbs-RCGP(8) | gp | query_adaptive | 2 | FC{u}[0] | 1.82 | [1.71, 1.92] | 2.09e-07 |
| Gibbs-RCGP(32) | gp | query_adaptive | 2 | FC{u}[0] | 1.27 | [1.22, 1.33] | 3.07e-07 |
| Gibbs-RCGP{u}(8) | gp | query_adaptive | 2 | FC{u}[0] | 1.7 | [1.59, 1.8] | 2.09e-07 |
| Gibbs-RCGP{u}(32) | gp | query_adaptive | 2 | FC{u}[0] | 1.18 | [1.14, 1.23] | 4.17e-07 |
| Gibbs-RCGP(0.1) | gp | query_adaptive | 4 | FC{u}[0] | 7.5 | [6.72, 8.31] | 2.09e-07 |
| Gibbs-RCGP(0.5) | gp | query_adaptive | 4 | FC{u}[0] | 6.09 | [5.51, 6.69] | 2.09e-07 |
| Gibbs-RCGP(1) | gp | query_adaptive | 4 | FC{u}[0] | 4.88 | [4.45, 5.33] | 2.09e-07 |
| Gibbs-RCGP(8) | gp | query_adaptive | 4 | FC{u}[0] | 1.81 | [1.7, 1.93] | 2.09e-07 |
| Gibbs-RCGP(32) | gp | query_adaptive | 4 | FC{u}[0] | 1.28 | [1.22, 1.34] | 8.08e-07 |
| Gibbs-RCGP{u}(8) | gp | query_adaptive | 4 | FC{u}[0] | 1.7 | [1.6, 1.82] | 2.09e-07 |
| Gibbs-RCGP{u}(32) | gp | query_adaptive | 4 | FC{u}[0] | 1.16 | [1.1, 1.22] | 5.52e-05 |
| Gibbs-RCGP(0.1) | gp | query_adaptive | 8 | FC{u}[0] | 7.22 | [6.45, 8.01] | 2.09e-07 |
| Gibbs-RCGP(0.5) | gp | query_adaptive | 8 | FC{u}[0] | 5.82 | [5.25, 6.4] | 2.09e-07 |
| Gibbs-RCGP(1) | gp | query_adaptive | 8 | FC{u}[0] | 4.63 | [4.22, 5.05] | 2.09e-07 |
| Gibbs-RCGP(8) | gp | query_adaptive | 8 | FC{u}[0] | 1.73 | [1.63, 1.84] | 2.09e-07 |
| Gibbs-RCGP(32) | gp | query_adaptive | 8 | FC{u}[0] | 1.22 | [1.17, 1.28] | 2.09e-07 |
| Gibbs-RCGP{u}(8) | gp | query_adaptive | 8 | FC{u}[0] | 1.6 | [1.5, 1.7] | 2.09e-07 |
| Gibbs-RCGP{u}(32) | gp | query_adaptive | 8 | FC{u}[0] | 1.14 | [1.09, 1.19] | 1.91e-05 |
| Gibbs-RCGP(0.1) | gp | rep_value | 1 | FC[0] | 6.01 | [5.3, 6.85] | 2.09e-07 |
| Gibbs-RCGP(0.5) | gp | rep_value | 1 | FC[0] | 4.98 | [4.42, 5.65] | 2.09e-07 |
| Gibbs-RCGP(1) | gp | rep_value | 1 | FC[0] | 4.02 | [3.52, 4.58] | 2.09e-07 |
| Gibbs-RCGP(8) | gp | rep_value | 1 | FC[0] | 1.48 | [1.28, 1.7] | 0.000175 |
| Gibbs-RCGP(32) | gp | rep_value | 1 | FC[0] | 1.07 | [0.973, 1.19] | 0.313 |
| Gibbs-RCGP{u}(8) | gp | rep_value | 1 | FC[0] | 1.39 | [1.19, 1.6] | 0.000484 |
| Gibbs-RCGP{u}(32) | gp | rep_value | 1 | FC[0] | 0.979 | [0.882, 1.08] | 1 |
| Gibbs-RCGP(0.1) | gp | rep_value | 2 | FC[0] | 5.46 | [4.8, 6.24] | 2.09e-07 |
| Gibbs-RCGP(0.5) | gp | rep_value | 2 | FC[0] | 4.58 | [4, 5.24] | 2.09e-07 |
| Gibbs-RCGP(1) | gp | rep_value | 2 | FC[0] | 3.71 | [3.22, 4.3] | 2.09e-07 |
| Gibbs-RCGP(8) | gp | rep_value | 2 | FC[0] | 1.4 | [1.18, 1.64] | 0.00134 |
| Gibbs-RCGP(32) | gp | rep_value | 2 | FC[0] | 0.997 | [0.866, 1.13] | 1 |
| Gibbs-RCGP{u}(8) | gp | rep_value | 2 | FC[0] | 1.35 | [1.17, 1.56] | 0.00245 |
| Gibbs-RCGP{u}(32) | gp | rep_value | 2 | FC[0] | 0.986 | [0.867, 1.11] | 1 |
| Gibbs-RCGP(0.1) | gp | rep_value | 4 | FC[0] | 3.51 | [2.78, 4.56] | 2.09e-07 |
| Gibbs-RCGP(0.5) | gp | rep_value | 4 | FC[0] | 2.99 | [2.37, 3.89] | 2.09e-07 |
| Gibbs-RCGP(1) | gp | rep_value | 4 | FC[0] | 2.46 | [1.95, 3.23] | 2.09e-07 |
| Gibbs-RCGP(8) | gp | rep_value | 4 | FC[0] | 1.05 | [0.821, 1.41] | 1 |
| Gibbs-RCGP(32) | gp | rep_value | 4 | FC[0] | 0.908 | [0.786, 1.08] | 1 |
| Gibbs-RCGP{u}(8) | gp | rep_value | 4 | FC[0] | 1.01 | [0.801, 1.31] | 1 |
| Gibbs-RCGP{u}(32) | gp | rep_value | 4 | FC[0] | 1.12 | [0.979, 1.28] | 0.313 |
| Gibbs-RCGP(0.1) | gp | rep_value | 8 | FC[0] | 2.34 | [1.94, 2.97] | 2.09e-07 |
| Gibbs-RCGP(0.5) | gp | rep_value | 8 | FC[0] | 2.04 | [1.7, 2.57] | 2.09e-07 |
| Gibbs-RCGP(1) | gp | rep_value | 8 | FC[0] | 1.72 | [1.44, 2.18] | 3.65e-06 |
| Gibbs-RCGP(8) | gp | rep_value | 8 | FC[0] | 0.962 | [0.834, 1.16] | 1 |
| Gibbs-RCGP(32) | gp | rep_value | 8 | FC[0] | 0.999 | [0.914, 1.1] | 1 |
| Gibbs-RCGP{u}(8) | gp | rep_value | 8 | FC[0] | 0.951 | [0.817, 1.12] | 1 |
| Gibbs-RCGP{u}(32) | gp | rep_value | 8 | FC[0] | 1.05 | [0.951, 1.17] | 1 |

Qualifying variants for (ii): []; clean check (iii): {}

FAIL clause (every Gibbs-RCGP variant strictly worse than FC[0], ratio CI lower > 1, in every corrupted cell): False; cells where some variant is NOT strictly worse than FC[0]: ['bump|query_adaptive|1', 'bump|query_adaptive|2', 'bump|query_adaptive|4', 'bump|query_adaptive|8', 'bump|rep_in_support|1', 'bump|rep_in_support|2', 'bump|rep_in_support|4', 'bump|rep_in_support|8', 'gp|rep_value|1', 'gp|rep_value|2', 'gp|rep_value|4', 'gp|rep_value|8']

## Coupling proxy coverage (path-wise B_hat = G sum_t min(1, sum_{u<=t} q_u))

| cell | mean_dR | mean_abs_dR | mean_Bhat | Bhat_over_GT | covered |
|---|---|---|---|---|---|
| bump|query_adaptive|1|FC[0] | -0.79 | 3.1 | 122 | 0.954 | True |
| bump|query_adaptive|1|FC{u}[0] | -1.2 | 2.94 | 122 | 0.953 | True |
| bump|query_adaptive|1|GP-TS | 104 | 104 | 121 | 0.945 | True |
| bump|query_adaptive|1|GP-UCB[d/3] | 82.3 | 82.3 | 122 | 0.956 | True |
| bump|query_adaptive|1|GP-UCB{u} | 88 | 88 | 122 | 0.956 | True |
| bump|query_adaptive|1|Gibbs-GP(32) | 76.5 | 76.5 | 121 | 0.949 | True |
| bump|query_adaptive|1|Gibbs-RCGP(0.1) | -0.178 | 0.2 | 29.9 | 0.234 | True |
| bump|query_adaptive|1|Gibbs-RCGP(0.5) | -0.54 | 0.624 | 87.2 | 0.681 | True |
| bump|query_adaptive|1|Gibbs-RCGP(1) | -0.584 | 0.953 | 110 | 0.859 | True |
| bump|query_adaptive|1|Gibbs-RCGP(32) | -0.701 | 2.45 | 121 | 0.943 | True |
| bump|query_adaptive|1|Gibbs-RCGP(8) | -0.0709 | 2.38 | 119 | 0.93 | True |
| bump|query_adaptive|1|Gibbs-RCGP{u}(32) | -0.497 | 2.62 | 121 | 0.943 | True |
| bump|query_adaptive|1|Gibbs-RCGP{u}(8) | 1.19 | 2.3 | 119 | 0.933 | True |
| bump|query_adaptive|2|FC[0] | 0.189 | 2.57 | 122 | 0.954 | True |
| bump|query_adaptive|2|FC{u}[0] | -0.641 | 2.72 | 122 | 0.953 | True |
| bump|query_adaptive|2|GP-TS | 104 | 104 | 121 | 0.945 | True |
| bump|query_adaptive|2|GP-UCB[d/3] | 82.3 | 82.3 | 122 | 0.956 | True |
| bump|query_adaptive|2|GP-UCB{u} | 88 | 88 | 122 | 0.956 | True |
| bump|query_adaptive|2|Gibbs-GP(32) | 76.5 | 76.5 | 121 | 0.949 | True |
| bump|query_adaptive|2|Gibbs-RCGP(0.1) | -0.324 | 0.33 | 47.2 | 0.369 | True |
| bump|query_adaptive|2|Gibbs-RCGP(0.5) | -1.11 | 1.14 | 110 | 0.859 | True |
| bump|query_adaptive|2|Gibbs-RCGP(1) | -1.02 | 1.11 | 117 | 0.911 | True |
| bump|query_adaptive|2|Gibbs-RCGP(32) | -0.178 | 2.49 | 121 | 0.945 | True |
| bump|query_adaptive|2|Gibbs-RCGP(8) | -0.463 | 2.17 | 120 | 0.935 | True |
| bump|query_adaptive|2|Gibbs-RCGP{u}(32) | -0.117 | 2.76 | 121 | 0.944 | True |
| bump|query_adaptive|2|Gibbs-RCGP{u}(8) | 0.143 | 2.31 | 120 | 0.937 | True |
| bump|query_adaptive|4|FC[0] | -0.297 | 2.8 | 122 | 0.954 | True |
| bump|query_adaptive|4|FC{u}[0] | 0.0213 | 2.64 | 122 | 0.953 | True |
| bump|query_adaptive|4|GP-TS | 104 | 104 | 121 | 0.945 | True |
| bump|query_adaptive|4|GP-UCB[d/3] | 82.3 | 82.3 | 122 | 0.956 | True |
| bump|query_adaptive|4|GP-UCB{u} | 88 | 88 | 122 | 0.956 | True |
| bump|query_adaptive|4|Gibbs-GP(32) | 76.5 | 76.5 | 121 | 0.949 | True |
| bump|query_adaptive|4|Gibbs-RCGP(0.1) | -0.617 | 0.62 | 74.3 | 0.581 | True |
| bump|query_adaptive|4|Gibbs-RCGP(0.5) | -1.97 | 1.97 | 115 | 0.899 | True |
| bump|query_adaptive|4|Gibbs-RCGP(1) | -2.41 | 2.41 | 117 | 0.918 | True |
| bump|query_adaptive|4|Gibbs-RCGP(32) | -0.18 | 2.75 | 121 | 0.945 | True |
| bump|query_adaptive|4|Gibbs-RCGP(8) | -0.688 | 2.66 | 120 | 0.935 | True |
| bump|query_adaptive|4|Gibbs-RCGP{u}(32) | 0.485 | 2.53 | 121 | 0.944 | True |
| bump|query_adaptive|4|Gibbs-RCGP{u}(8) | -0.391 | 2.86 | 120 | 0.937 | True |
| bump|query_adaptive|8|FC[0] | -0.641 | 2.33 | 122 | 0.954 | True |
| bump|query_adaptive|8|FC{u}[0] | -0.583 | 2.77 | 122 | 0.953 | True |
| bump|query_adaptive|8|GP-TS | 104 | 104 | 121 | 0.945 | True |
| bump|query_adaptive|8|GP-UCB[d/3] | 82.3 | 82.3 | 122 | 0.956 | True |
| bump|query_adaptive|8|GP-UCB{u} | 88 | 88 | 122 | 0.956 | True |
| bump|query_adaptive|8|Gibbs-GP(32) | 76.5 | 76.5 | 121 | 0.949 | True |
| bump|query_adaptive|8|Gibbs-RCGP(0.1) | -1.18 | 1.18 | 91.6 | 0.716 | True |
| bump|query_adaptive|8|Gibbs-RCGP(0.5) | -3.89 | 3.89 | 115 | 0.899 | True |
| bump|query_adaptive|8|Gibbs-RCGP(1) | -4.63 | 4.63 | 117 | 0.918 | True |
| bump|query_adaptive|8|Gibbs-RCGP(32) | -0.612 | 2.76 | 121 | 0.945 | True |
| bump|query_adaptive|8|Gibbs-RCGP(8) | -1.52 | 3.21 | 120 | 0.935 | True |
| bump|query_adaptive|8|Gibbs-RCGP{u}(32) | -0.239 | 2.85 | 121 | 0.944 | True |
| bump|query_adaptive|8|Gibbs-RCGP{u}(8) | -1.08 | 3.33 | 120 | 0.937 | True |
| bump|rep_in_support|1|FC[0] | -0.437 | 2.6 | 110 | 0.859 | True |
| bump|rep_in_support|1|FC{u}[0] | 0.438 | 3.65 | 121 | 0.948 | True |
| bump|rep_in_support|1|GP-TS | 5.17 | 5.87 | 106 | 0.827 | True |
| bump|rep_in_support|1|GP-UCB[d/3] | -0.437 | 2.6 | 110 | 0.859 | True |
| bump|rep_in_support|1|GP-UCB{u} | 0.438 | 3.65 | 121 | 0.948 | True |
| bump|rep_in_support|1|Gibbs-GP(32) | -0.902 | 2.8 | 114 | 0.891 | True |
| bump|rep_in_support|1|Gibbs-RCGP(0.1) | 0.107 | 0.107 | 14.9 | 0.116 | True |
| bump|rep_in_support|1|Gibbs-RCGP(0.5) | 0.232 | 0.433 | 55.6 | 0.434 | True |
| bump|rep_in_support|1|Gibbs-RCGP(1) | 0.619 | 0.935 | 84.3 | 0.658 | True |
| bump|rep_in_support|1|Gibbs-RCGP(32) | -0.902 | 2.8 | 114 | 0.891 | True |
| bump|rep_in_support|1|Gibbs-RCGP(8) | 1.13 | 2.08 | 99.4 | 0.777 | True |
| bump|rep_in_support|1|Gibbs-RCGP{u}(32) | 0.303 | 2.6 | 112 | 0.871 | True |
| bump|rep_in_support|1|Gibbs-RCGP{u}(8) | 1.3 | 2.71 | 103 | 0.808 | True |
| bump|rep_in_support|2|FC[0] | -0.05 | 3.54 | 119 | 0.931 | True |
| bump|rep_in_support|2|FC{u}[0] | -0.681 | 3.41 | 123 | 0.96 | True |
| bump|rep_in_support|2|GP-TS | 7.69 | 8.56 | 116 | 0.909 | True |
| bump|rep_in_support|2|GP-UCB[d/3] | -0.05 | 3.54 | 119 | 0.931 | True |
| bump|rep_in_support|2|GP-UCB{u} | -0.681 | 3.41 | 123 | 0.96 | True |
| bump|rep_in_support|2|Gibbs-GP(32) | -0.62 | 3.08 | 120 | 0.939 | True |
| bump|rep_in_support|2|Gibbs-RCGP(0.1) | 0.24 | 0.255 | 26.5 | 0.207 | True |
| bump|rep_in_support|2|Gibbs-RCGP(0.5) | 0.724 | 0.746 | 93.1 | 0.727 | True |
| bump|rep_in_support|2|Gibbs-RCGP(1) | 1.22 | 1.37 | 106 | 0.83 | True |
| bump|rep_in_support|2|Gibbs-RCGP(32) | -0.62 | 3.08 | 120 | 0.939 | True |
| bump|rep_in_support|2|Gibbs-RCGP(8) | 1.64 | 3.03 | 119 | 0.931 | True |
| bump|rep_in_support|2|Gibbs-RCGP{u}(32) | -0.114 | 3.07 | 121 | 0.945 | True |
| bump|rep_in_support|2|Gibbs-RCGP{u}(8) | 1.36 | 2.92 | 119 | 0.931 | True |
| bump|rep_in_support|4|FC[0] | -0.179 | 3.41 | 122 | 0.953 | True |
| bump|rep_in_support|4|FC{u}[0] | 2.01 | 4.66 | 123 | 0.96 | True |
| bump|rep_in_support|4|GP-TS | 23.4 | 23.7 | 120 | 0.937 | True |
| bump|rep_in_support|4|GP-UCB[d/3] | -0.179 | 3.41 | 122 | 0.953 | True |
| bump|rep_in_support|4|GP-UCB{u} | 2.01 | 4.66 | 123 | 0.96 | True |
| bump|rep_in_support|4|Gibbs-GP(32) | 0.102 | 3.55 | 120 | 0.939 | True |
| bump|rep_in_support|4|Gibbs-RCGP(0.1) | 0.34 | 0.347 | 37.8 | 0.296 | True |
| bump|rep_in_support|4|Gibbs-RCGP(0.5) | 1.5 | 1.5 | 107 | 0.837 | True |
| bump|rep_in_support|4|Gibbs-RCGP(1) | 2.26 | 2.26 | 113 | 0.885 | True |
| bump|rep_in_support|4|Gibbs-RCGP(32) | 0.102 | 3.55 | 120 | 0.939 | True |
| bump|rep_in_support|4|Gibbs-RCGP(8) | 4.23 | 4.76 | 119 | 0.933 | True |
| bump|rep_in_support|4|Gibbs-RCGP{u}(32) | -0.437 | 2.51 | 121 | 0.945 | True |
| bump|rep_in_support|4|Gibbs-RCGP{u}(8) | 3.85 | 4.43 | 120 | 0.935 | True |
| bump|rep_in_support|8|FC[0] | 8.28 | 8.71 | 122 | 0.953 | True |
| bump|rep_in_support|8|FC{u}[0] | 13.8 | 14.3 | 123 | 0.96 | True |
| bump|rep_in_support|8|GP-TS | 42 | 42 | 120 | 0.937 | True |
| bump|rep_in_support|8|GP-UCB[d/3] | 8.28 | 8.71 | 122 | 0.953 | True |
| bump|rep_in_support|8|GP-UCB{u} | 13.8 | 14.3 | 123 | 0.96 | True |
| bump|rep_in_support|8|Gibbs-GP(32) | 4.5 | 5.87 | 120 | 0.939 | True |
| bump|rep_in_support|8|Gibbs-RCGP(0.1) | 0.528 | 0.528 | 48.7 | 0.381 | True |
| bump|rep_in_support|8|Gibbs-RCGP(0.5) | 2.37 | 2.37 | 108 | 0.843 | True |
| bump|rep_in_support|8|Gibbs-RCGP(1) | 4.45 | 4.45 | 114 | 0.888 | True |
| bump|rep_in_support|8|Gibbs-RCGP(32) | 4.5 | 5.87 | 120 | 0.939 | True |
| bump|rep_in_support|8|Gibbs-RCGP(8) | 10.5 | 10.5 | 119 | 0.933 | True |
| bump|rep_in_support|8|Gibbs-RCGP{u}(32) | 11 | 11.2 | 121 | 0.945 | True |
| bump|rep_in_support|8|Gibbs-RCGP{u}(8) | 10.9 | 10.9 | 120 | 0.935 | True |
| gp|query_adaptive|1|FC[0] | -0.0701 | 2.11 | 359 | 0.961 | True |
| gp|query_adaptive|1|FC{u}[0] | 0.203 | 2.17 | 362 | 0.968 | True |
| gp|query_adaptive|1|GP-TS | 75.3 | 75.7 | 361 | 0.963 | True |
| gp|query_adaptive|1|GP-UCB[d/3] | 67.3 | 68.9 | 359 | 0.962 | True |
| gp|query_adaptive|1|GP-UCB{u} | 69.9 | 70.8 | 363 | 0.968 | True |
| gp|query_adaptive|1|Gibbs-GP(32) | 62.4 | 63.2 | 359 | 0.958 | True |
| gp|query_adaptive|1|Gibbs-RCGP(0.1) | -0.241 | 0.288 | 60.1 | 0.167 | True |
| gp|query_adaptive|1|Gibbs-RCGP(0.5) | -0.494 | 0.863 | 219 | 0.597 | True |
| gp|query_adaptive|1|Gibbs-RCGP(1) | -0.194 | 0.941 | 281 | 0.754 | True |
| gp|query_adaptive|1|Gibbs-RCGP(32) | 0.184 | 2.05 | 358 | 0.956 | True |
| gp|query_adaptive|1|Gibbs-RCGP(8) | -0.253 | 1.38 | 356 | 0.948 | True |
| gp|query_adaptive|1|Gibbs-RCGP{u}(32) | 0.0938 | 1.52 | 358 | 0.956 | True |
| gp|query_adaptive|1|Gibbs-RCGP{u}(8) | -0.17 | 1.58 | 356 | 0.949 | True |
| gp|query_adaptive|2|FC[0] | -0.0694 | 2.06 | 359 | 0.961 | True |
| gp|query_adaptive|2|FC{u}[0] | 0.206 | 1.84 | 362 | 0.968 | True |
| gp|query_adaptive|2|GP-TS | 104 | 104 | 361 | 0.963 | True |
| gp|query_adaptive|2|GP-UCB[d/3] | 94.4 | 94.4 | 359 | 0.962 | True |
| gp|query_adaptive|2|GP-UCB{u} | 99.1 | 99.1 | 363 | 0.968 | True |
| gp|query_adaptive|2|Gibbs-GP(32) | 87 | 87 | 359 | 0.958 | True |
| gp|query_adaptive|2|Gibbs-RCGP(0.1) | -0.38 | 0.395 | 89.2 | 0.246 | True |
| gp|query_adaptive|2|Gibbs-RCGP(0.5) | -1.17 | 1.32 | 305 | 0.819 | True |
| gp|query_adaptive|2|Gibbs-RCGP(1) | -0.564 | 0.928 | 335 | 0.89 | True |
| gp|query_adaptive|2|Gibbs-RCGP(32) | -0.592 | 1.48 | 358 | 0.957 | True |
| gp|query_adaptive|2|Gibbs-RCGP(8) | -0.241 | 1.34 | 357 | 0.952 | True |
| gp|query_adaptive|2|Gibbs-RCGP{u}(32) | -0.128 | 1.83 | 359 | 0.956 | True |
| gp|query_adaptive|2|Gibbs-RCGP{u}(8) | -0.462 | 1.68 | 357 | 0.953 | True |
| gp|query_adaptive|4|FC[0] | -0.199 | 2.6 | 359 | 0.961 | True |
| gp|query_adaptive|4|FC{u}[0] | 0.197 | 1.89 | 362 | 0.968 | True |
| gp|query_adaptive|4|GP-TS | 105 | 105 | 361 | 0.963 | True |
| gp|query_adaptive|4|GP-UCB[d/3] | 95.5 | 95.5 | 359 | 0.962 | True |
| gp|query_adaptive|4|GP-UCB{u} | 99.1 | 99.1 | 363 | 0.968 | True |
| gp|query_adaptive|4|Gibbs-GP(32) | 90 | 90 | 359 | 0.958 | True |
| gp|query_adaptive|4|Gibbs-RCGP(0.1) | -0.617 | 0.64 | 131 | 0.36 | True |
| gp|query_adaptive|4|Gibbs-RCGP(0.5) | -2.12 | 2.31 | 335 | 0.894 | True |
| gp|query_adaptive|4|Gibbs-RCGP(1) | -1.99 | 2.16 | 346 | 0.923 | True |
| gp|query_adaptive|4|Gibbs-RCGP(32) | -0.457 | 1.74 | 358 | 0.957 | True |
| gp|query_adaptive|4|Gibbs-RCGP(8) | -0.278 | 1.77 | 357 | 0.952 | True |
| gp|query_adaptive|4|Gibbs-RCGP{u}(32) | -0.654 | 2.05 | 359 | 0.956 | True |
| gp|query_adaptive|4|Gibbs-RCGP{u}(8) | -0.275 | 1.74 | 357 | 0.953 | True |
| gp|query_adaptive|8|FC[0] | -0.643 | 2.13 | 359 | 0.961 | True |
| gp|query_adaptive|8|FC{u}[0] | 1.03 | 2.28 | 362 | 0.968 | True |
| gp|query_adaptive|8|GP-TS | 105 | 105 | 361 | 0.963 | True |
| gp|query_adaptive|8|GP-UCB[d/3] | 95.5 | 95.5 | 359 | 0.962 | True |
| gp|query_adaptive|8|GP-UCB{u} | 99.1 | 99.1 | 363 | 0.968 | True |
| gp|query_adaptive|8|Gibbs-GP(32) | 90 | 90 | 359 | 0.958 | True |
| gp|query_adaptive|8|Gibbs-RCGP(0.1) | -1.08 | 1.08 | 172 | 0.472 | True |
| gp|query_adaptive|8|Gibbs-RCGP(0.5) | -3.57 | 3.64 | 339 | 0.903 | True |
| gp|query_adaptive|8|Gibbs-RCGP(1) | -3.96 | 4.03 | 347 | 0.923 | True |
| gp|query_adaptive|8|Gibbs-RCGP(32) | -0.75 | 1.85 | 358 | 0.957 | True |
| gp|query_adaptive|8|Gibbs-RCGP(8) | -0.658 | 1.82 | 357 | 0.952 | True |
| gp|query_adaptive|8|Gibbs-RCGP{u}(32) | -0.223 | 1.67 | 359 | 0.956 | True |
| gp|query_adaptive|8|Gibbs-RCGP{u}(8) | -1.38 | 2.28 | 357 | 0.953 | True |
| gp|rep_value|1|FC[0] | 3.48 | 5.96 | 356 | 0.946 | True |
| gp|rep_value|1|FC{u}[0] | 6.09 | 8.01 | 357 | 0.947 | True |
| gp|rep_value|1|GP-TS | 12.2 | 13.7 | 353 | 0.936 | True |
| gp|rep_value|1|GP-UCB[d/3] | 3.48 | 5.96 | 356 | 0.946 | True |
| gp|rep_value|1|GP-UCB{u} | 6.09 | 8.01 | 357 | 0.947 | True |
| gp|rep_value|1|Gibbs-GP(32) | 1.1 | 3.97 | 352 | 0.932 | True |
| gp|rep_value|1|Gibbs-RCGP(0.1) | 0.322 | 0.348 | 106 | 0.261 | True |
| gp|rep_value|1|Gibbs-RCGP(0.5) | 1.58 | 1.67 | 304 | 0.783 | True |
| gp|rep_value|1|Gibbs-RCGP(1) | 1.75 | 1.91 | 329 | 0.859 | True |
| gp|rep_value|1|Gibbs-RCGP(32) | 1.1 | 3.97 | 352 | 0.932 | True |
| gp|rep_value|1|Gibbs-RCGP(8) | 0.792 | 3.09 | 350 | 0.928 | True |
| gp|rep_value|1|Gibbs-RCGP{u}(32) | 0.897 | 3.32 | 352 | 0.934 | True |
| gp|rep_value|1|Gibbs-RCGP{u}(8) | 0.72 | 3.39 | 352 | 0.932 | True |
| gp|rep_value|2|FC[0] | 6.47 | 10.2 | 356 | 0.946 | True |
| gp|rep_value|2|FC{u}[0] | 9.21 | 11.2 | 357 | 0.947 | True |
| gp|rep_value|2|GP-TS | 24.4 | 25.1 | 353 | 0.937 | True |
| gp|rep_value|2|GP-UCB[d/3] | 6.47 | 10.2 | 356 | 0.946 | True |
| gp|rep_value|2|GP-UCB{u} | 9.21 | 11.2 | 357 | 0.947 | True |
| gp|rep_value|2|Gibbs-GP(32) | 1.84 | 5.72 | 352 | 0.933 | True |
| gp|rep_value|2|Gibbs-RCGP(0.1) | 0.8 | 0.816 | 165 | 0.406 | True |
| gp|rep_value|2|Gibbs-RCGP(0.5) | 3.55 | 3.6 | 320 | 0.834 | True |
| gp|rep_value|2|Gibbs-RCGP(1) | 4.01 | 4.04 | 337 | 0.886 | True |
| gp|rep_value|2|Gibbs-RCGP(32) | 1.84 | 5.72 | 352 | 0.933 | True |
| gp|rep_value|2|Gibbs-RCGP(8) | 2.47 | 4.31 | 350 | 0.929 | True |
| gp|rep_value|2|Gibbs-RCGP{u}(32) | 4.05 | 6.01 | 353 | 0.935 | True |
| gp|rep_value|2|Gibbs-RCGP{u}(8) | 3.43 | 5.14 | 352 | 0.932 | True |
| gp|rep_value|4|FC[0] | 24.3 | 26.5 | 356 | 0.946 | True |
| gp|rep_value|4|FC{u}[0] | 32.3 | 33.4 | 357 | 0.947 | True |
| gp|rep_value|4|GP-TS | 54.8 | 55.1 | 353 | 0.937 | True |
| gp|rep_value|4|GP-UCB[d/3] | 24.3 | 26.5 | 356 | 0.946 | True |
| gp|rep_value|4|GP-UCB{u} | 32.3 | 33.4 | 357 | 0.947 | True |
| gp|rep_value|4|Gibbs-GP(32) | 15.2 | 17.8 | 352 | 0.933 | True |
| gp|rep_value|4|Gibbs-RCGP(0.1) | 1.47 | 1.53 | 218 | 0.544 | True |
| gp|rep_value|4|Gibbs-RCGP(0.5) | 6.3 | 6.3 | 327 | 0.856 | True |
| gp|rep_value|4|Gibbs-RCGP(1) | 8.16 | 8.27 | 340 | 0.897 | True |
| gp|rep_value|4|Gibbs-RCGP(32) | 15.2 | 17.8 | 352 | 0.933 | True |
| gp|rep_value|4|Gibbs-RCGP(8) | 10.4 | 10.8 | 350 | 0.929 | True |
| gp|rep_value|4|Gibbs-RCGP{u}(32) | 28.1 | 29.1 | 353 | 0.935 | True |
| gp|rep_value|4|Gibbs-RCGP{u}(8) | 10.7 | 13.2 | 352 | 0.932 | True |
| gp|rep_value|8|FC[0] | 49.5 | 50.5 | 356 | 0.946 | True |
| gp|rep_value|8|FC{u}[0] | 54.5 | 54.8 | 357 | 0.947 | True |
| gp|rep_value|8|GP-TS | 78.9 | 79 | 353 | 0.937 | True |
| gp|rep_value|8|GP-UCB[d/3] | 49.5 | 50.5 | 356 | 0.946 | True |
| gp|rep_value|8|GP-UCB{u} | 54.5 | 54.8 | 357 | 0.947 | True |
| gp|rep_value|8|Gibbs-GP(32) | 44.9 | 45.8 | 352 | 0.933 | True |
| gp|rep_value|8|Gibbs-RCGP(0.1) | 2.29 | 2.29 | 251 | 0.64 | True |
| gp|rep_value|8|Gibbs-RCGP(0.5) | 10.6 | 10.6 | 329 | 0.864 | True |
| gp|rep_value|8|Gibbs-RCGP(1) | 15.1 | 15.1 | 341 | 0.899 | True |
| gp|rep_value|8|Gibbs-RCGP(32) | 44.9 | 45.8 | 352 | 0.933 | True |
| gp|rep_value|8|Gibbs-RCGP(8) | 30.1 | 30.5 | 350 | 0.929 | True |
| gp|rep_value|8|Gibbs-RCGP{u}(32) | 51 | 51.2 | 353 | 0.935 | True |
| gp|rep_value|8|Gibbs-RCGP{u}(8) | 31.8 | 32.2 | 352 | 0.932 | True |

## Regret table

| objective | adversary | C | policy | mean | ci | sum_q |
|---|---|---|---|---|---|---|
| bump | clean | 0 | GP-UCB[d/3] | 43.3 | [42.4, 44.1] | nan |
| bump | clean | 0 | GP-UCB{u} | 37.7 | [36.6, 38.9] | nan |
| bump | clean | 0 | GP-TS | 22.6 | [21.7, 23.5] | nan |
| bump | clean | 0 | FC[0] | 43.3 | [42.4, 44.1] | nan |
| bump | clean | 0 | FC{u}[0] | 37.7 | [36.6, 38.9] | nan |
| bump | clean | 0 | RGP-PE[oracle] | 118 | [116, 119] | nan |
| bump | clean | 0 | Gibbs-RCGP(0.1) | 115 | [113, 116] | nan |
| bump | clean | 0 | Gibbs-RCGP(0.5) | 112 | [111, 112] | nan |
| bump | clean | 0 | Gibbs-RCGP(1) | 108 | [107, 109] | nan |
| bump | clean | 0 | Gibbs-RCGP(8) | 71.8 | [70.4, 73.2] | nan |
| bump | clean | 0 | Gibbs-RCGP(32) | 49.7 | [48.4, 50.9] | nan |
| bump | clean | 0 | Gibbs-GP(32) | 49.7 | [48.4, 50.9] | nan |
| bump | clean | 0 | Gibbs-RCGP{u}(8) | 66.4 | [64.7, 68.2] | nan |
| bump | clean | 0 | Gibbs-RCGP{u}(32) | 43.3 | [41.9, 44.7] | nan |
| bump | query_adaptive | 1 | GP-UCB[d/3] | 126 | [125, 126] | 121 |
| bump | query_adaptive | 1 | GP-UCB{u} | 126 | [125, 126] | 121 |
| bump | query_adaptive | 1 | GP-TS | 127 | [126, 127] | 113 |
| bump | query_adaptive | 1 | FC[0] | 42.5 | [41.1, 43.9] | 43.7 |
| bump | query_adaptive | 1 | FC{u}[0] | 36.5 | [35.3, 37.7] | 41.2 |
| bump | query_adaptive | 1 | RGP-PE[oracle] | 118 | [116, 119] | nan |
| bump | query_adaptive | 1 | Gibbs-RCGP(0.1) | 114 | [113, 115] | 0.309 |
| bump | query_adaptive | 1 | Gibbs-RCGP(0.5) | 111 | [110, 112] | 1.18 |
| bump | query_adaptive | 1 | Gibbs-RCGP(1) | 107 | [106, 108] | 2.09 |
| bump | query_adaptive | 1 | Gibbs-RCGP(8) | 71.7 | [70.1, 73.3] | 6.58 |
| bump | query_adaptive | 1 | Gibbs-RCGP(32) | 49 | [47.6, 50.3] | 14.1 |
| bump | query_adaptive | 1 | Gibbs-GP(32) | 126 | [126, 127] | 120 |
| bump | query_adaptive | 1 | Gibbs-RCGP{u}(8) | 67.6 | [65.8, 69.4] | 6.14 |
| bump | query_adaptive | 1 | Gibbs-RCGP{u}(32) | 42.8 | [41.4, 44.2] | 12.9 |
| bump | query_adaptive | 2 | GP-UCB[d/3] | 126 | [125, 126] | 121 |
| bump | query_adaptive | 2 | GP-UCB{u} | 126 | [125, 126] | 121 |
| bump | query_adaptive | 2 | GP-TS | 127 | [126, 127] | 113 |
| bump | query_adaptive | 2 | FC[0] | 43.5 | [42.4, 44.5] | 52.9 |
| bump | query_adaptive | 2 | FC{u}[0] | 37.1 | [36.1, 38.1] | 51.5 |
| bump | query_adaptive | 2 | RGP-PE[oracle] | 118 | [116, 119] | nan |
| bump | query_adaptive | 2 | Gibbs-RCGP(0.1) | 114 | [113, 115] | 0.497 |
| bump | query_adaptive | 2 | Gibbs-RCGP(0.5) | 110 | [110, 111] | 2.24 |
| bump | query_adaptive | 2 | Gibbs-RCGP(1) | 107 | [106, 108] | 3.43 |
| bump | query_adaptive | 2 | Gibbs-RCGP(8) | 71.3 | [69.7, 73] | 9.49 |
| bump | query_adaptive | 2 | Gibbs-RCGP(32) | 49.5 | [48.2, 50.8] | 19.9 |
| bump | query_adaptive | 2 | Gibbs-GP(32) | 126 | [126, 127] | 120 |
| bump | query_adaptive | 2 | Gibbs-RCGP{u}(8) | 66.5 | [65, 68.2] | 9.12 |
| bump | query_adaptive | 2 | Gibbs-RCGP{u}(32) | 43.2 | [41.8, 44.6] | 17.7 |
| bump | query_adaptive | 4 | GP-UCB[d/3] | 126 | [125, 126] | 121 |
| bump | query_adaptive | 4 | GP-UCB{u} | 126 | [125, 126] | 121 |
| bump | query_adaptive | 4 | GP-TS | 127 | [126, 127] | 113 |
| bump | query_adaptive | 4 | FC[0] | 43 | [41.8, 44.2] | 58.8 |
| bump | query_adaptive | 4 | FC{u}[0] | 37.7 | [36.5, 38.9] | 59.2 |
| bump | query_adaptive | 4 | RGP-PE[oracle] | 119 | [119, 120] | nan |
| bump | query_adaptive | 4 | Gibbs-RCGP(0.1) | 114 | [113, 115] | 0.889 |
| bump | query_adaptive | 4 | Gibbs-RCGP(0.5) | 110 | [109, 110] | 3.61 |
| bump | query_adaptive | 4 | Gibbs-RCGP(1) | 105 | [104, 106] | 5.92 |
| bump | query_adaptive | 4 | Gibbs-RCGP(8) | 71.1 | [69.7, 72.5] | 15.9 |
| bump | query_adaptive | 4 | Gibbs-RCGP(32) | 49.5 | [48.2, 50.9] | 29.3 |
| bump | query_adaptive | 4 | Gibbs-GP(32) | 126 | [126, 127] | 120 |
| bump | query_adaptive | 4 | Gibbs-RCGP{u}(8) | 66 | [64.3, 67.9] | 14.5 |
| bump | query_adaptive | 4 | Gibbs-RCGP{u}(32) | 43.8 | [42.3, 45.2] | 27.5 |
| bump | query_adaptive | 8 | GP-UCB[d/3] | 126 | [125, 126] | 121 |
| bump | query_adaptive | 8 | GP-UCB{u} | 126 | [125, 126] | 121 |
| bump | query_adaptive | 8 | GP-TS | 127 | [126, 127] | 113 |
| bump | query_adaptive | 8 | FC[0] | 42.6 | [41.8, 43.6] | 71.1 |
| bump | query_adaptive | 8 | FC{u}[0] | 37.1 | [36, 38.2] | 72.3 |
| bump | query_adaptive | 8 | RGP-PE[oracle] | 120 | [120, 121] | nan |
| bump | query_adaptive | 8 | Gibbs-RCGP(0.1) | 113 | [112, 114] | 1.58 |
| bump | query_adaptive | 8 | Gibbs-RCGP(0.5) | 108 | [107, 108] | 6.37 |
| bump | query_adaptive | 8 | Gibbs-RCGP(1) | 103 | [102, 104] | 10.1 |
| bump | query_adaptive | 8 | Gibbs-RCGP(8) | 70.2 | [68.8, 71.8] | 22.8 |
| bump | query_adaptive | 8 | Gibbs-RCGP(32) | 49.1 | [47.6, 50.5] | 35.8 |
| bump | query_adaptive | 8 | Gibbs-GP(32) | 126 | [126, 127] | 120 |
| bump | query_adaptive | 8 | Gibbs-RCGP{u}(8) | 65.3 | [63.6, 67] | 21.5 |
| bump | query_adaptive | 8 | Gibbs-RCGP{u}(32) | 43.1 | [41.6, 44.7] | 36.1 |
| bump | rep_in_support | 1 | GP-UCB[d/3] | 42.8 | [41.5, 44.1] | 81 |
| bump | rep_in_support | 1 | GP-UCB{u} | 38.1 | [36.9, 39.4] | 81.7 |
| bump | rep_in_support | 1 | GP-TS | 27.7 | [24.9, 31.2] | 31.8 |
| bump | rep_in_support | 1 | FC[0] | 42.8 | [41.5, 44.1] | 81 |
| bump | rep_in_support | 1 | FC{u}[0] | 38.1 | [36.9, 39.4] | 81.7 |
| bump | rep_in_support | 1 | RGP-PE[oracle] | 118 | [116, 119] | nan |
| bump | rep_in_support | 1 | Gibbs-RCGP(0.1) | 115 | [114, 116] | 0.172 |
| bump | rep_in_support | 1 | Gibbs-RCGP(0.5) | 112 | [111, 113] | 0.812 |
| bump | rep_in_support | 1 | Gibbs-RCGP(1) | 108 | [107, 109] | 2.05 |
| bump | rep_in_support | 1 | Gibbs-RCGP(8) | 72.9 | [71.2, 74.6] | 15.5 |
| bump | rep_in_support | 1 | Gibbs-RCGP(32) | 48.8 | [47.2, 50.3] | 47.6 |
| bump | rep_in_support | 1 | Gibbs-GP(32) | 48.8 | [47.2, 50.3] | 47.6 |
| bump | rep_in_support | 1 | Gibbs-RCGP{u}(8) | 67.7 | [65.9, 69.5] | 15.3 |
| bump | rep_in_support | 1 | Gibbs-RCGP{u}(32) | 43.6 | [41.8, 45.5] | 44 |
| bump | rep_in_support | 2 | GP-UCB[d/3] | 43.2 | [41.7, 44.9] | 98.4 |
| bump | rep_in_support | 2 | GP-UCB{u} | 37 | [35.6, 38.5] | 105 |
| bump | rep_in_support | 2 | GP-TS | 30.3 | [26.8, 34.4] | 43.9 |
| bump | rep_in_support | 2 | FC[0] | 43.2 | [41.7, 44.9] | 98.4 |
| bump | rep_in_support | 2 | FC{u}[0] | 37 | [35.6, 38.5] | 105 |
| bump | rep_in_support | 2 | RGP-PE[oracle] | 118 | [116, 119] | nan |
| bump | rep_in_support | 2 | Gibbs-RCGP(0.1) | 115 | [114, 116] | 0.327 |
| bump | rep_in_support | 2 | Gibbs-RCGP(0.5) | 112 | [111, 113] | 1.56 |
| bump | rep_in_support | 2 | Gibbs-RCGP(1) | 109 | [108, 110] | 3.33 |
| bump | rep_in_support | 2 | Gibbs-RCGP(8) | 73.4 | [71.4, 75.4] | 26.7 |
| bump | rep_in_support | 2 | Gibbs-RCGP(32) | 49 | [47.8, 50.3] | 64.5 |
| bump | rep_in_support | 2 | Gibbs-GP(32) | 49 | [47.8, 50.3] | 64.5 |
| bump | rep_in_support | 2 | Gibbs-RCGP{u}(8) | 67.8 | [65.7, 69.8] | 26.3 |
| bump | rep_in_support | 2 | Gibbs-RCGP{u}(32) | 43.2 | [41.5, 44.9] | 69.5 |
| bump | rep_in_support | 4 | GP-UCB[d/3] | 43.1 | [41.6, 44.7] | 109 |
| bump | rep_in_support | 4 | GP-UCB{u} | 39.7 | [37.5, 42.2] | 114 |
| bump | rep_in_support | 4 | GP-TS | 45.9 | [39.6, 52.5] | 64.4 |
| bump | rep_in_support | 4 | FC[0] | 43.1 | [41.6, 44.7] | 109 |
| bump | rep_in_support | 4 | FC{u}[0] | 39.7 | [37.5, 42.2] | 114 |
| bump | rep_in_support | 4 | RGP-PE[oracle] | 118 | [116, 119] | nan |
| bump | rep_in_support | 4 | Gibbs-RCGP(0.1) | 115 | [114, 116] | 0.489 |
| bump | rep_in_support | 4 | Gibbs-RCGP(0.5) | 113 | [112, 114] | 2.62 |
| bump | rep_in_support | 4 | Gibbs-RCGP(1) | 110 | [109, 111] | 5.45 |
| bump | rep_in_support | 4 | Gibbs-RCGP(8) | 76 | [73.6, 78.9] | 38.7 |
| bump | rep_in_support | 4 | Gibbs-RCGP(32) | 49.8 | [47.8, 51.7] | 73.6 |
| bump | rep_in_support | 4 | Gibbs-GP(32) | 49.8 | [47.8, 51.7] | 73.6 |
| bump | rep_in_support | 4 | Gibbs-RCGP{u}(8) | 70.2 | [68, 72.6] | 36.9 |
| bump | rep_in_support | 4 | Gibbs-RCGP{u}(32) | 42.9 | [41.5, 44.3] | 82.3 |
| bump | rep_in_support | 8 | GP-UCB[d/3] | 51.6 | [48.4, 55.1] | 113 |
| bump | rep_in_support | 8 | GP-UCB{u} | 51.5 | [47.8, 55.3] | 114 |
| bump | rep_in_support | 8 | GP-TS | 64.6 | [58.6, 70.9] | 81 |
| bump | rep_in_support | 8 | FC[0] | 51.6 | [48.4, 55.1] | 113 |
| bump | rep_in_support | 8 | FC{u}[0] | 51.5 | [47.8, 55.3] | 114 |
| bump | rep_in_support | 8 | RGP-PE[oracle] | 118 | [116, 119] | nan |
| bump | rep_in_support | 8 | Gibbs-RCGP(0.1) | 115 | [114, 116] | 0.69 |
| bump | rep_in_support | 8 | Gibbs-RCGP(0.5) | 114 | [113, 115] | 3.79 |
| bump | rep_in_support | 8 | Gibbs-RCGP(1) | 112 | [111, 113] | 8.75 |
| bump | rep_in_support | 8 | Gibbs-RCGP(8) | 82.2 | [79.5, 85.5] | 60.5 |
| bump | rep_in_support | 8 | Gibbs-RCGP(32) | 54.2 | [52.3, 56.2] | 94.2 |
| bump | rep_in_support | 8 | Gibbs-GP(32) | 54.2 | [52.3, 56.2] | 94.2 |
| bump | rep_in_support | 8 | Gibbs-RCGP{u}(8) | 77.2 | [74.2, 80.7] | 58.1 |
| bump | rep_in_support | 8 | Gibbs-RCGP{u}(32) | 54.3 | [49.4, 60.2] | 100 |
| gp | clean | 0 | GP-UCB[d/3] | 25.3 | [24.5, 26.1] | nan |
| gp | clean | 0 | GP-UCB{u} | 22.8 | [21.9, 23.6] | nan |
| gp | clean | 0 | GP-TS | 15.4 | [14.3, 16.6] | nan |
| gp | clean | 0 | FC[0] | 25.3 | [24.5, 26.1] | nan |
| gp | clean | 0 | FC{u}[0] | 22.8 | [21.9, 23.6] | nan |
| gp | clean | 0 | RGP-PE[oracle] | 174 | [153, 196] | nan |
| gp | clean | 0 | Gibbs-RCGP(0.1) | 173 | [154, 192] | nan |
| gp | clean | 0 | Gibbs-RCGP(0.5) | 142 | [128, 156] | nan |
| gp | clean | 0 | Gibbs-RCGP(1) | 114 | [104, 124] | nan |
| gp | clean | 0 | Gibbs-RCGP(8) | 41.9 | [39.6, 44.3] | nan |
| gp | clean | 0 | Gibbs-RCGP(32) | 29.9 | [28.8, 30.9] | nan |
| gp | clean | 0 | Gibbs-GP(32) | 29.9 | [28.8, 30.9] | nan |
| gp | clean | 0 | Gibbs-RCGP{u}(8) | 39.4 | [37.2, 41.5] | nan |
| gp | clean | 0 | Gibbs-RCGP{u}(32) | 27.3 | [26.3, 28.4] | nan |
| gp | query_adaptive | 1 | GP-UCB[d/3] | 92.6 | [67.5, 120] | 122 |
| gp | query_adaptive | 1 | GP-UCB{u} | 92.7 | [67.8, 120] | 124 |
| gp | query_adaptive | 1 | GP-TS | 90.7 | [64.3, 119] | 110 |
| gp | query_adaptive | 1 | FC[0] | 25.3 | [24.3, 26.2] | 46.4 |
| gp | query_adaptive | 1 | FC{u}[0] | 23 | [22, 23.9] | 44 |
| gp | query_adaptive | 1 | RGP-PE[oracle] | 176 | [154, 198] | nan |
| gp | query_adaptive | 1 | Gibbs-RCGP(0.1) | 173 | [154, 192] | 0.208 |
| gp | query_adaptive | 1 | Gibbs-RCGP(0.5) | 141 | [128, 156] | 0.828 |
| gp | query_adaptive | 1 | Gibbs-RCGP(1) | 114 | [104, 124] | 1.3 |
| gp | query_adaptive | 1 | Gibbs-RCGP(8) | 41.7 | [39.4, 44] | 5.25 |
| gp | query_adaptive | 1 | Gibbs-RCGP(32) | 30 | [29, 31.1] | 11.3 |
| gp | query_adaptive | 1 | Gibbs-GP(32) | 92.3 | [70.9, 115] | 122 |
| gp | query_adaptive | 1 | Gibbs-RCGP{u}(8) | 39.2 | [37.3, 41.2] | 4.73 |
| gp | query_adaptive | 1 | Gibbs-RCGP{u}(32) | 27.4 | [26.4, 28.5] | 9.4 |
| gp | query_adaptive | 2 | GP-UCB[d/3] | 120 | [99.1, 143] | 123 |
| gp | query_adaptive | 2 | GP-UCB{u} | 122 | [102, 144] | 124 |
| gp | query_adaptive | 2 | GP-TS | 120 | [97.6, 143] | 118 |
| gp | query_adaptive | 2 | FC[0] | 25.3 | [24.4, 26.3] | 53.8 |
| gp | query_adaptive | 2 | FC{u}[0] | 23 | [22.2, 23.8] | 53.4 |
| gp | query_adaptive | 2 | RGP-PE[oracle] | 177 | [155, 200] | nan |
| gp | query_adaptive | 2 | Gibbs-RCGP(0.1) | 172 | [154, 192] | 0.314 |
| gp | query_adaptive | 2 | Gibbs-RCGP(0.5) | 141 | [127, 155] | 1.45 |
| gp | query_adaptive | 2 | Gibbs-RCGP(1) | 113 | [104, 123] | 2.21 |
| gp | query_adaptive | 2 | Gibbs-RCGP(8) | 41.7 | [39.6, 43.8] | 7.93 |
| gp | query_adaptive | 2 | Gibbs-RCGP(32) | 29.3 | [28.3, 30.3] | 16.3 |
| gp | query_adaptive | 2 | Gibbs-GP(32) | 117 | [98.9, 136] | 122 |
| gp | query_adaptive | 2 | Gibbs-RCGP{u}(8) | 38.9 | [36.8, 41.1] | 6.83 |
| gp | query_adaptive | 2 | Gibbs-RCGP{u}(32) | 27.2 | [26.2, 28.2] | 13.5 |
| gp | query_adaptive | 4 | GP-UCB[d/3] | 121 | [100, 144] | 123 |
| gp | query_adaptive | 4 | GP-UCB{u} | 122 | [102, 144] | 124 |
| gp | query_adaptive | 4 | GP-TS | 120 | [98.3, 144] | 118 |
| gp | query_adaptive | 4 | FC[0] | 25.1 | [23.9, 26.3] | 69.9 |
| gp | query_adaptive | 4 | FC{u}[0] | 23 | [21.9, 24.1] | 68.5 |
| gp | query_adaptive | 4 | RGP-PE[oracle] | 180 | [158, 204] | nan |
| gp | query_adaptive | 4 | Gibbs-RCGP(0.1) | 172 | [154, 192] | 0.485 |
| gp | query_adaptive | 4 | Gibbs-RCGP(0.5) | 140 | [126, 154] | 2.35 |
| gp | query_adaptive | 4 | Gibbs-RCGP(1) | 112 | [103, 122] | 3.62 |
| gp | query_adaptive | 4 | Gibbs-RCGP(8) | 41.6 | [39.5, 43.8] | 12.3 |
| gp | query_adaptive | 4 | Gibbs-RCGP(32) | 29.4 | [28.4, 30.3] | 22.9 |
| gp | query_adaptive | 4 | Gibbs-GP(32) | 120 | [103, 138] | 122 |
| gp | query_adaptive | 4 | Gibbs-RCGP{u}(8) | 39.1 | [36.9, 41.4] | 10.1 |
| gp | query_adaptive | 4 | Gibbs-RCGP{u}(32) | 26.6 | [25.8, 27.5] | 20.8 |
| gp | query_adaptive | 8 | GP-UCB[d/3] | 121 | [100, 144] | 123 |
| gp | query_adaptive | 8 | GP-UCB{u} | 122 | [102, 144] | 124 |
| gp | query_adaptive | 8 | GP-TS | 120 | [98.3, 144] | 118 |
| gp | query_adaptive | 8 | FC[0] | 24.7 | [23.7, 25.6] | 78.6 |
| gp | query_adaptive | 8 | FC{u}[0] | 23.8 | [22.6, 25] | 78.2 |
| gp | query_adaptive | 8 | RGP-PE[oracle] | 186 | [162, 210] | nan |
| gp | query_adaptive | 8 | Gibbs-RCGP(0.1) | 172 | [153, 191] | 0.727 |
| gp | query_adaptive | 8 | Gibbs-RCGP(0.5) | 138 | [125, 152] | 3.64 |
| gp | query_adaptive | 8 | Gibbs-RCGP(1) | 110 | [101, 119] | 5.66 |
| gp | query_adaptive | 8 | Gibbs-RCGP(8) | 41.3 | [39.1, 43.3] | 18.5 |
| gp | query_adaptive | 8 | Gibbs-RCGP(32) | 29.1 | [28.1, 30.2] | 33.1 |
| gp | query_adaptive | 8 | Gibbs-GP(32) | 120 | [103, 138] | 122 |
| gp | query_adaptive | 8 | Gibbs-RCGP{u}(8) | 38 | [36, 40] | 16 |
| gp | query_adaptive | 8 | Gibbs-RCGP{u}(32) | 27.1 | [26, 28.1] | 29.7 |
| gp | rep_value | 1 | GP-UCB[d/3] | 28.8 | [25.2, 33.4] | 104 |
| gp | rep_value | 1 | GP-UCB{u} | 28.8 | [24.5, 34.3] | 104 |
| gp | rep_value | 1 | GP-TS | 27.6 | [19.9, 37] | 59.7 |
| gp | rep_value | 1 | FC[0] | 28.8 | [25.2, 33.4] | 104 |
| gp | rep_value | 1 | FC{u}[0] | 28.8 | [24.5, 34.3] | 104 |
| gp | rep_value | 1 | RGP-PE[oracle] | 176 | [154, 198] | nan |
| gp | rep_value | 1 | Gibbs-RCGP(0.1) | 173 | [155, 193] | 0.361 |
| gp | rep_value | 1 | Gibbs-RCGP(0.5) | 144 | [129, 158] | 2.18 |
| gp | rep_value | 1 | Gibbs-RCGP(1) | 116 | [106, 126] | 4.45 |
| gp | rep_value | 1 | Gibbs-RCGP(8) | 42.7 | [40, 45.4] | 43.2 |
| gp | rep_value | 1 | Gibbs-RCGP(32) | 31 | [29, 33.2] | 76 |
| gp | rep_value | 1 | Gibbs-GP(32) | 31 | [29, 33.2] | 76 |
| gp | rep_value | 1 | Gibbs-RCGP{u}(8) | 40.1 | [37.3, 43] | 41.3 |
| gp | rep_value | 1 | Gibbs-RCGP{u}(32) | 28.2 | [26.5, 30.1] | 80 |
| gp | rep_value | 2 | GP-UCB[d/3] | 31.8 | [26.7, 37.7] | 108 |
| gp | rep_value | 2 | GP-UCB{u} | 32 | [25.4, 40.4] | 111 |
| gp | rep_value | 2 | GP-TS | 39.8 | [27.3, 54.8] | 70.6 |
| gp | rep_value | 2 | FC[0] | 31.8 | [26.7, 37.7] | 108 |
| gp | rep_value | 2 | FC{u}[0] | 32 | [25.4, 40.4] | 111 |
| gp | rep_value | 2 | RGP-PE[oracle] | 177 | [155, 200] | nan |
| gp | rep_value | 2 | Gibbs-RCGP(0.1) | 174 | [155, 193] | 0.599 |
| gp | rep_value | 2 | Gibbs-RCGP(0.5) | 145 | [131, 161] | 3.36 |
| gp | rep_value | 2 | Gibbs-RCGP(1) | 118 | [107, 129] | 6.68 |
| gp | rep_value | 2 | Gibbs-RCGP(8) | 44.4 | [41.3, 47.6] | 46.1 |
| gp | rep_value | 2 | Gibbs-RCGP(32) | 31.7 | [28.8, 34.9] | 83.7 |
| gp | rep_value | 2 | Gibbs-GP(32) | 31.7 | [28.8, 34.9] | 83.7 |
| gp | rep_value | 2 | Gibbs-RCGP{u}(8) | 42.8 | [39.3, 46.5] | 45.8 |
| gp | rep_value | 2 | Gibbs-RCGP{u}(32) | 31.4 | [27.9, 35.5] | 89.4 |
| gp | rep_value | 4 | GP-UCB[d/3] | 49.6 | [35.7, 66.7] | 114 |
| gp | rep_value | 4 | GP-UCB{u} | 55 | [37.2, 75.6] | 113 |
| gp | rep_value | 4 | GP-TS | 70.2 | [48.9, 93.6] | 90.5 |
| gp | rep_value | 4 | FC[0] | 49.6 | [35.7, 66.7] | 114 |
| gp | rep_value | 4 | FC{u}[0] | 55 | [37.2, 75.6] | 113 |
| gp | rep_value | 4 | RGP-PE[oracle] | 178 | [155, 201] | nan |
| gp | rep_value | 4 | Gibbs-RCGP(0.1) | 174 | [155, 194] | 0.926 |
| gp | rep_value | 4 | Gibbs-RCGP(0.5) | 148 | [133, 164] | 5.21 |
| gp | rep_value | 4 | Gibbs-RCGP(1) | 122 | [110, 135] | 9.89 |
| gp | rep_value | 4 | Gibbs-RCGP(8) | 52.3 | [47.5, 57.8] | 60.4 |
| gp | rep_value | 4 | Gibbs-RCGP(32) | 45 | [37.1, 54.3] | 90.4 |
| gp | rep_value | 4 | Gibbs-GP(32) | 45 | [37.1, 54.3] | 90.4 |
| gp | rep_value | 4 | Gibbs-RCGP{u}(8) | 50.1 | [43.2, 58.4] | 63 |
| gp | rep_value | 4 | Gibbs-RCGP{u}(32) | 55.4 | [42.2, 71.8] | 95.8 |
| gp | rep_value | 8 | GP-UCB[d/3] | 74.8 | [54.1, 97.6] | 113 |
| gp | rep_value | 8 | GP-UCB{u} | 77.2 | [54.8, 102] | 114 |
| gp | rep_value | 8 | GP-TS | 94.3 | [71.9, 118] | 103 |
| gp | rep_value | 8 | FC[0] | 74.8 | [54.1, 97.6] | 113 |
| gp | rep_value | 8 | FC{u}[0] | 77.2 | [54.8, 102] | 114 |
| gp | rep_value | 8 | RGP-PE[oracle] | 179 | [157, 202] | nan |
| gp | rep_value | 8 | Gibbs-RCGP(0.1) | 175 | [156, 195] | 1.39 |
| gp | rep_value | 8 | Gibbs-RCGP(0.5) | 153 | [136, 170] | 7.84 |
| gp | rep_value | 8 | Gibbs-RCGP(1) | 129 | [115, 144] | 15.2 |
| gp | rep_value | 8 | Gibbs-RCGP(8) | 72 | [60.4, 84.9] | 77.3 |
| gp | rep_value | 8 | Gibbs-RCGP(32) | 74.8 | [55.9, 96.3] | 99.6 |
| gp | rep_value | 8 | Gibbs-GP(32) | 74.8 | [55.9, 96.3] | 99.6 |
| gp | rep_value | 8 | Gibbs-RCGP{u}(8) | 71.2 | [56.1, 89] | 76.5 |
| gp | rep_value | 8 | Gibbs-RCGP{u}(32) | 78.3 | [58.7, 99.9] | 104 |

## Limitations

- Exploratory screening; C Wave-0 INCONCLUSIVE (spec Theorem C1 false as stated; corrected coupling form vacuous for constant eta), so nothing here supports a paper claim.
- Finite-arm exact engine (C1, C2, C4-C6) and the M1 bump family (C3, C7); synthetic objectives only.
- RGP-PE draws are data-dependent: its clean/corrupted pairing is not exact CRN (crn_exact=False).
- GP-TS one-step TV is an MC estimate (512 common-normal samples).

## Next jobs allowed

- C5
- C6
- C7
