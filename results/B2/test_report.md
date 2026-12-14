# B2 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** The effect persists as the bank grows (M = 2, 4, 8).

**Corruption model.** FREQ

**Primary metric.** cumulative regret on clean f (paired); max one-step |Delta log-odds|; final true-prior weight

**Pass rule (frozen before the run).** B1-B4 rule (spec B.8): PASS iff (i) the bounded-score/log-odds lemma passes exact numerical checks in every step of every DPD run (|Delta log-odds| <= eta*D_alpha + 1e-9); (ii) clean regret not materially degraded: clean paired ratio DPD-HP-RCGP-TS(0.1)/HP-GP-TS has 95% CI upper <= 1.10; (iii) max one-step |Delta log-odds| of DPD runs does not grow with A/sigma.  Main-branch signal (reported, needs a theorem for branch PASS): DPD-HP-RCGP-TS beats BOTH HP-GP-TS and the best fixed RCGP-TS in hindsight with paired CIs excluding 1 in the corrupted cells.

**Runs.** 0 total, 0 failed; seeds: 20.

## Pass-rule components (spec B.8)

| component | ok |
|---|---|
| i_lemma_every_step_every_DPD_run | True |
| iii_dlogodds_bounded_all_magnitudes | True |
| ii_clean_ratio_DPD_vs_HP-GP-TS_ci_upper_le_1.10 | True |

Clean paired ratio DPD-HP-RCGP-TS(0.1) / HP-GP-TS: {"n": 180, "mean_a": 24.190241537833774, "mean_b": 24.977707190710742, "median_a": 24.76012400985674, "median_b": 25.467760005706538, "mean_diff": -0.7874656528769639, "diff_ci": [-1.807654656378205, 0.22316816170300996], "median_diff": 0.0, "ratio_of_means": 0.9684732611018105, "ratio_ci": [0.9298298985702536, 1.0091201967402548], "win_rate": 0.5333333333333333, "wilcoxon_p": 0.26393337037882736}

Max one-step |Delta log-odds| of DPD runs by A/sigma: {"100.0": 10.4478586399803}; bound eta*D_alpha (max over alpha) = 10.48.

Exact Lemma B-S / B-L grid check (y up to 1e15, v from sigma^2 to 1e4):

| alpha | S_lo | S_hi | D_alpha | min_score | max_score | max_abs_diff | ok |
|---|---|---|---|---|---|---|---|
| 0.05 | -0.951 | 19.5 | 20.5 | -0.951 | 19.5 | 20.5 | True |
| 0.1 | -0.908 | 9.57 | 10.5 | -0.908 | 9.57 | 10.5 | True |
| 0.3 | -0.776 | 3.06 | 3.84 | -0.776 | 3.06 | 3.84 | True |
| 1 | -0.564 | 1.03 | 1.6 | -0.564 | 1.03 | 1.6 | True |

Log score one-step |s_p - s_q| at y = 1e1, 1e3, 1e5 (unbounded, grows ~ y^2): [794.003535452892, 7999944.008535453, 79999499994.00853]

## Main-branch signal (needs a theorem before any branch PASS)

| bank | budget | vs_HP-GP-TS | ci1 | vs_best_fixed_RCGP | ci2 | vs_HP-RCGP-TS[log] | ci3 | beats_both |
|---|---|---|---|---|---|---|---|---|
| M2 | 1 | 0.342 | [0.263, 0.474] | 1.09 | [0.739, 1.57] | 0.892 | [0.77, 0.981] | False |
| M2 | 3 | 0.276 | [0.224, 0.345] | 1.17 | [0.896, 1.57] | 0.928 | [0.81, 1.02] | False |
| M2 | 5 | 0.303 | [0.242, 0.387] | 1.18 | [0.915, 1.62] | 0.948 | [0.841, 1.06] | False |
| M4 | 1 | 0.362 | [0.273, 0.511] | 1.54 | [1.26, 1.93] | 0.942 | [0.853, 1.03] | False |
| M4 | 3 | 0.259 | [0.214, 0.323] | 1.46 | [1.27, 1.68] | 0.798 | [0.684, 0.896] | False |
| M4 | 5 | 0.275 | [0.229, 0.338] | 1.4 | [1.18, 1.68] | 0.762 | [0.624, 0.912] | False |
| M8 | 1 | 0.293 | [0.235, 0.375] | 1.76 | [1.51, 2.05] | 0.787 | [0.649, 0.926] | False |
| M8 | 3 | 0.246 | [0.195, 0.306] | 1.64 | [1.37, 2] | 0.663 | [0.537, 0.787] | False |
| M8 | 5 | 0.31 | [0.228, 0.401] | 1.61 | [1.2, 2.04] | 0.762 | [0.59, 0.939] | False |

## Regret table (paired ratios)

| bank | budget | adversary | policy | n | mean | ci | ratio/HP-GP-TS | ci/HP-GP-TS | ratio/RCGP-TS | ci/RCGP-TS |
|---|---|---|---|---|---|---|---|---|---|---|
| M2 | 0 | clean | GP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.83 | [0.715, 0.939] | 1 | [1, 1] |
| M2 | 0 | clean | GP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.877 | [0.779, 0.967] | 1.06 | [1, 1.16] |
| M2 | 0 | clean | GP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 2.69 | [1.93, 3.6] | 3.25 | [2.4, 4.32] |
| M2 | 0 | clean | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 23.6 | [19, 28] | 0.995 | [0.97, 1.02] | 1.2 | [1.05, 1.4] |
| M2 | 0 | clean | HP-GP-TS[log,eta=1] | 20 | 23.7 | [19.1, 28.2] | None | None | 1.2 | [1.06, 1.4] |
| M2 | 0 | clean | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 23.6 | [19, 28] | 0.995 | [0.97, 1.02] | 1.2 | [1.05, 1.4] |
| M2 | 0 | clean | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 24 | [19.5, 28.3] | 1.01 | [0.985, 1.05] | 1.22 | [1.07, 1.43] |
| M2 | 0 | clean | HP-RCGP-TS[log,eta=1] | 20 | 23.7 | [19.1, 28.2] | 1 | [1, 1] | 1.2 | [1.06, 1.4] |
| M2 | 0 | clean | MAP-prior-GP-TS[log] | 20 | 36.7 | [19, 64.9] | 1.55 | [0.929, 2.5] | 1.87 | [1.08, 3.3] |
| M2 | 0 | clean | PE-GP-TS | 20 | 30.4 | [26.3, 35] | 1.28 | [1.12, 1.5] | 1.55 | [1.31, 1.88] |
| M2 | 0 | clean | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.83 | [0.715, 0.939] | None | None |
| M2 | 0 | clean | RCGP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.877 | [0.779, 0.967] | 1.06 | [1, 1.16] |
| M2 | 0 | clean | RCGP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 2.69 | [1.93, 3.6] | 3.25 | [2.4, 4.32] |
| M2 | 1 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 82 | [56.8, 112] | 1.07 | [0.905, 1.34] | 3.4 | [2.37, 5.08] |
| M2 | 1 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 102 | [73.2, 134] | 1.32 | [1.08, 1.72] | 4.23 | [2.79, 6.77] |
| M2 | 1 | query_adaptive | GP-TS[worst fixed] | 20 | 149 | [123, 176] | 1.93 | [1.47, 2.74] | 6.18 | [4.4, 8.83] |
| M2 | 1 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 82 | [58.6, 111] | 1.06 | [0.988, 1.2] | 3.4 | [2.03, 5.54] |
| M2 | 1 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 77 | [53.2, 107] | None | None | 3.19 | [1.86, 5.33] |
| M2 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 26.3 | [20.4, 32.7] | 0.342 | [0.263, 0.474] | 1.09 | [0.739, 1.57] |
| M2 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 25.3 | [20.2, 30.7] | 0.328 | [0.261, 0.443] | 1.05 | [0.719, 1.5] |
| M2 | 1 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 29.5 | [24.4, 35.1] | 0.383 | [0.298, 0.525] | 1.22 | [0.821, 1.83] |
| M2 | 1 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 84.4 | [58.6, 114] | 1.1 | [0.953, 1.37] | 3.5 | [2.43, 5.25] |
| M2 | 1 | query_adaptive | PE-GP-TS | 20 | 115 | [85.1, 147] | 1.49 | [1.19, 1.99] | 4.76 | [3.29, 7.08] |
| M2 | 1 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 24.1 | [16.1, 35.1] | 0.313 | [0.188, 0.538] | None | None |
| M2 | 1 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 26.3 | [18, 37] | 0.342 | [0.211, 0.566] | 1.09 | [1, 1.27] |
| M2 | 1 | query_adaptive | RCGP-TS[worst fixed] | 20 | 78.4 | [53.8, 106] | 1.02 | [0.634, 1.66] | 3.25 | [2.49, 4.36] |
| M2 | 3 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 120 | [93, 149] | 0.942 | [0.879, 1.01] | 3.99 | [3.06, 5.29] |
| M2 | 3 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 143 | [117, 170] | 1.12 | [0.99, 1.31] | 4.75 | [3.51, 6.85] |
| M2 | 3 | query_adaptive | GP-TS[worst fixed] | 20 | 165 | [136, 194] | 1.29 | [1.11, 1.59] | 5.48 | [3.94, 8.26] |
| M2 | 3 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 125 | [97.6, 155] | 0.98 | [0.94, 1.01] | 4.16 | [3.24, 5.46] |
| M2 | 3 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 127 | [99.5, 158] | None | None | 4.24 | [3.3, 5.57] |
| M2 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 35.1 | [26.7, 44.2] | 0.276 | [0.224, 0.345] | 1.17 | [0.896, 1.57] |
| M2 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 33.4 | [25.9, 41.2] | 0.262 | [0.22, 0.313] | 1.11 | [0.874, 1.47] |
| M2 | 3 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 37.8 | [31.3, 45.6] | 0.297 | [0.244, 0.373] | 1.26 | [0.962, 1.75] |
| M2 | 3 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 129 | [99.8, 160] | 1.01 | [0.906, 1.16] | 4.29 | [3.27, 5.74] |
| M2 | 3 | query_adaptive | PE-GP-TS | 20 | 143 | [114, 172] | 1.12 | [0.974, 1.32] | 4.74 | [3.48, 6.61] |
| M2 | 3 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 30.1 | [19.5, 43.4] | 0.236 | [0.179, 0.303] | None | None |
| M2 | 3 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 30.8 | [20.3, 43.9] | 0.241 | [0.186, 0.308] | 1.02 | [1, 1.09] |
| M2 | 3 | query_adaptive | RCGP-TS[worst fixed] | 20 | 85.5 | [60, 114] | 0.671 | [0.509, 0.844] | 2.84 | [2.13, 3.91] |
| M2 | 5 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 120 | [93, 149] | 0.942 | [0.879, 1.01] | 3.68 | [2.83, 4.85] |
| M2 | 5 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 143 | [117, 170] | 1.12 | [0.99, 1.31] | 4.37 | [3.25, 6.24] |
| M2 | 5 | query_adaptive | GP-TS[worst fixed] | 20 | 165 | [136, 194] | 1.29 | [1.11, 1.59] | 5.04 | [3.64, 7.46] |
| M2 | 5 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 125 | [97.6, 155] | 0.98 | [0.94, 1.01] | 3.83 | [3.01, 4.96] |
| M2 | 5 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 127 | [99.5, 158] | None | None | 3.9 | [3.06, 5.05] |
| M2 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 38.6 | [28.8, 49.5] | 0.303 | [0.242, 0.387] | 1.18 | [0.915, 1.62] |
| M2 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 36 | [27.6, 45] | 0.283 | [0.232, 0.342] | 1.1 | [0.882, 1.46] |
| M2 | 5 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 40.7 | [32.1, 50.9] | 0.32 | [0.254, 0.41] | 1.25 | [0.958, 1.73] |
| M2 | 5 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 129 | [99.8, 160] | 1.01 | [0.906, 1.16] | 3.95 | [3.01, 5.28] |
| M2 | 5 | query_adaptive | PE-GP-TS | 20 | 143 | [114, 172] | 1.12 | [0.974, 1.32] | 4.37 | [3.21, 6.06] |
| M2 | 5 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 32.6 | [21.3, 46.8] | 0.256 | [0.198, 0.327] | None | None |
| M2 | 5 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 33 | [21.8, 47.2] | 0.259 | [0.202, 0.33] | 1.01 | [1, 1.05] |
| M2 | 5 | query_adaptive | RCGP-TS[worst fixed] | 20 | 92.9 | [65.9, 122] | 0.73 | [0.583, 0.877] | 2.85 | [2.22, 3.77] |
| M4 | 0 | clean | GP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.577 | [0.47, 0.689] | 1 | [1, 1] |
| M4 | 0 | clean | GP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.676 | [0.574, 0.791] | 1.17 | [1.07, 1.34] |
| M4 | 0 | clean | GP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 2.06 | [1.3, 3.01] | 3.56 | [2.18, 5.41] |
| M4 | 0 | clean | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 26.1 | [20.9, 31.3] | 0.948 | [0.866, 1.02] | 1.64 | [1.39, 2.03] |
| M4 | 0 | clean | HP-GP-TS[log,eta=1] | 20 | 27.5 | [21.4, 33.5] | None | None | 1.73 | [1.45, 2.13] |
| M4 | 0 | clean | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 26.1 | [20.9, 31.3] | 0.948 | [0.866, 1.02] | 1.64 | [1.39, 2.03] |
| M4 | 0 | clean | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 26.2 | [20.4, 32.3] | 0.951 | [0.819, 1.09] | 1.65 | [1.33, 2.17] |
| M4 | 0 | clean | HP-RCGP-TS[log,eta=1] | 20 | 27.5 | [21.4, 33.5] | 1 | [1, 1] | 1.73 | [1.45, 2.13] |
| M4 | 0 | clean | MAP-prior-GP-TS[log] | 20 | 28.2 | [18.1, 40] | 1.02 | [0.743, 1.36] | 1.77 | [1.25, 2.44] |
| M4 | 0 | clean | PE-GP-TS | 20 | 29.3 | [27.2, 31.6] | 1.06 | [0.892, 1.32] | 1.84 | [1.55, 2.33] |
| M4 | 0 | clean | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.577 | [0.47, 0.689] | None | None |
| M4 | 0 | clean | RCGP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.676 | [0.574, 0.791] | 1.17 | [1.07, 1.34] |
| M4 | 0 | clean | RCGP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 2.06 | [1.3, 3.01] | 3.56 | [2.18, 5.41] |
| M4 | 1 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 66.9 | [44.6, 92.7] | 0.971 | [0.732, 1.35] | 4.13 | [2.68, 6.2] |
| M4 | 1 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 103 | [74.5, 133] | 1.5 | [1.14, 2.02] | 6.37 | [4.13, 9.73] |
| M4 | 1 | query_adaptive | GP-TS[worst fixed] | 20 | 156 | [123, 190] | 2.26 | [1.85, 2.9] | 9.63 | [6.91, 13.5] |
| M4 | 1 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 68.7 | [48.8, 91.1] | 0.998 | [0.967, 1.02] | 4.25 | [2.78, 6.16] |
| M4 | 1 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 68.9 | [49.2, 90.8] | None | None | 4.26 | [2.79, 6.15] |
| M4 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 25 | [20.3, 29.8] | 0.362 | [0.273, 0.511] | 1.54 | [1.26, 1.93] |
| M4 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 25.1 | [20.1, 30.5] | 0.364 | [0.273, 0.515] | 1.55 | [1.24, 2.02] |
| M4 | 1 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 26.5 | [21.7, 31.2] | 0.385 | [0.294, 0.535] | 1.64 | [1.32, 2.08] |
| M4 | 1 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 86.2 | [61.4, 115] | 1.25 | [0.898, 1.8] | 5.32 | [3.83, 7.33] |
| M4 | 1 | query_adaptive | PE-GP-TS | 20 | 87.4 | [62.5, 116] | 1.27 | [1.03, 1.65] | 5.39 | [3.55, 7.92] |
| M4 | 1 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 16.2 | [12.3, 20.2] | 0.235 | [0.162, 0.358] | None | None |
| M4 | 1 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 21.3 | [16, 26.9] | 0.309 | [0.221, 0.452] | 1.31 | [1.15, 1.51] |
| M4 | 1 | query_adaptive | RCGP-TS[worst fixed] | 20 | 78.7 | [47.4, 117] | 1.14 | [0.724, 1.72] | 4.86 | [2.95, 7.53] |
| M4 | 3 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 95.2 | [72.2, 123] | 0.867 | [0.789, 0.942] | 4.87 | [3.97, 5.93] |
| M4 | 3 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 139 | [114, 165] | 1.27 | [1.08, 1.54] | 7.13 | [5.6, 9.3] |
| M4 | 3 | query_adaptive | GP-TS[worst fixed] | 20 | 195 | [164, 227] | 1.77 | [1.47, 2.19] | 9.97 | [7.96, 12.7] |
| M4 | 3 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 111 | [87.3, 139] | 1.01 | [0.972, 1.05] | 5.67 | [4.66, 6.92] |
| M4 | 3 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 110 | [84.8, 139] | None | None | 5.62 | [4.45, 7.02] |
| M4 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 28.4 | [23.1, 33.7] | 0.259 | [0.214, 0.323] | 1.46 | [1.27, 1.68] |
| M4 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 29 | [23.5, 34.5] | 0.264 | [0.217, 0.331] | 1.48 | [1.26, 1.77] |
| M4 | 3 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 35.7 | [32.2, 39.1] | 0.325 | [0.263, 0.408] | 1.82 | [1.55, 2.23] |
| M4 | 3 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 121 | [90.3, 154] | 1.1 | [0.964, 1.28] | 6.19 | [4.82, 7.91] |
| M4 | 3 | query_adaptive | PE-GP-TS | 20 | 133 | [102, 171] | 1.21 | [1.07, 1.37] | 6.8 | [5.43, 8.43] |
| M4 | 3 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.5 | [15.2, 24.1] | 0.178 | [0.142, 0.225] | None | None |
| M4 | 3 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 25.2 | [19.3, 31.4] | 0.23 | [0.192, 0.278] | 1.29 | [1.14, 1.48] |
| M4 | 3 | query_adaptive | RCGP-TS[worst fixed] | 20 | 87.7 | [57, 125] | 0.798 | [0.599, 0.984] | 4.49 | [3.41, 5.6] |
| M4 | 5 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 95.2 | [72.2, 123] | 0.856 | [0.781, 0.922] | 4.35 | [3.68, 5.23] |
| M4 | 5 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 140 | [114, 165] | 1.25 | [1.07, 1.51] | 6.37 | [5.02, 8.48] |
| M4 | 5 | query_adaptive | GP-TS[worst fixed] | 20 | 195 | [164, 227] | 1.75 | [1.45, 2.15] | 8.89 | [6.99, 11.7] |
| M4 | 5 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 111 | [87.3, 139] | 0.997 | [0.967, 1.02] | 5.06 | [4.28, 6.14] |
| M4 | 5 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 111 | [86.9, 140] | None | None | 5.08 | [4.24, 6.25] |
| M4 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 30.6 | [25, 36.2] | 0.275 | [0.229, 0.338] | 1.4 | [1.18, 1.68] |
| M4 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 31.4 | [25.2, 37.7] | 0.282 | [0.234, 0.352] | 1.43 | [1.18, 1.78] |
| M4 | 5 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 40.2 | [33.2, 48.9] | 0.361 | [0.285, 0.454] | 1.83 | [1.43, 2.29] |
| M4 | 5 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 123 | [92.7, 155] | 1.1 | [0.966, 1.28] | 5.59 | [4.51, 7.18] |
| M4 | 5 | query_adaptive | PE-GP-TS | 20 | 133 | [102, 171] | 1.2 | [1.06, 1.35] | 6.07 | [5, 7.44] |
| M4 | 5 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 21.9 | [16.3, 28.6] | 0.197 | [0.16, 0.236] | None | None |
| M4 | 5 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 27.5 | [20.6, 35] | 0.247 | [0.207, 0.29] | 1.25 | [1.11, 1.44] |
| M4 | 5 | query_adaptive | RCGP-TS[worst fixed] | 20 | 96.7 | [63, 135] | 0.869 | [0.663, 1.05] | 4.41 | [3.64, 5.21] |
| M8 | 0 | clean | GP-TS[best fixed in hindsight, ORACLE] | 20 | 12 | [9.61, 14.4] | 0.506 | [0.427, 0.595] | 1 | [1, 1] |
| M8 | 0 | clean | GP-TS[true prior, ORACLE] | 20 | 19.9 | [14.7, 26.2] | 0.839 | [0.666, 1.06] | 1.66 | [1.26, 2.32] |
| M8 | 0 | clean | GP-TS[worst fixed] | 20 | 103 | [65.1, 144] | 4.34 | [3.08, 5.59] | 8.57 | [5.8, 11.8] |
| M8 | 0 | clean | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 22.9 | [18.3, 27.8] | 0.966 | [0.914, 1.03] | 1.91 | [1.66, 2.23] |
| M8 | 0 | clean | HP-GP-TS[log,eta=1] | 20 | 23.7 | [18.8, 29] | None | None | 1.97 | [1.68, 2.34] |
| M8 | 0 | clean | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 22.9 | [18.3, 27.8] | 0.966 | [0.914, 1.03] | 1.91 | [1.66, 2.23] |
| M8 | 0 | clean | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 22.6 | [18.7, 26.5] | 0.956 | [0.845, 1.07] | 1.89 | [1.66, 2.21] |
| M8 | 0 | clean | HP-RCGP-TS[log,eta=1] | 20 | 23.7 | [18.8, 29] | 1 | [1, 1] | 1.97 | [1.68, 2.34] |
| M8 | 0 | clean | MAP-prior-GP-TS[log] | 20 | 28.4 | [17.4, 45] | 1.2 | [0.779, 1.89] | 2.37 | [1.46, 4.09] |
| M8 | 0 | clean | PE-GP-TS | 20 | 40.3 | [34.4, 49.1] | 1.7 | [1.39, 2.14] | 3.36 | [2.67, 4.59] |
| M8 | 0 | clean | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 12 | [9.61, 14.4] | 0.506 | [0.427, 0.595] | None | None |
| M8 | 0 | clean | RCGP-TS[true prior, ORACLE] | 20 | 19.9 | [14.7, 26.2] | 0.839 | [0.666, 1.06] | 1.66 | [1.26, 2.32] |
| M8 | 0 | clean | RCGP-TS[worst fixed] | 20 | 103 | [65.1, 144] | 4.34 | [3.08, 5.59] | 8.57 | [5.8, 11.8] |
| M8 | 1 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 51.2 | [31.7, 78.2] | 0.578 | [0.414, 0.763] | 3.48 | [2.22, 5.08] |
| M8 | 1 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 98.8 | [66, 134] | 1.12 | [0.838, 1.49] | 6.72 | [4.46, 9.48] |
| M8 | 1 | query_adaptive | GP-TS[worst fixed] | 20 | 180 | [143, 217] | 2.04 | [1.58, 2.79] | 12.2 | [9.67, 15.5] |
| M8 | 1 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 83.7 | [58.6, 113] | 0.946 | [0.89, 0.996] | 5.69 | [4.3, 7.17] |
| M8 | 1 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 88.5 | [62.2, 118] | None | None | 6.01 | [4.52, 7.57] |
| M8 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 25.9 | [19.6, 33] | 0.293 | [0.235, 0.375] | 1.76 | [1.51, 2.05] |
| M8 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 28.3 | [21.9, 35.6] | 0.32 | [0.259, 0.408] | 1.93 | [1.63, 2.26] |
| M8 | 1 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 32.9 | [27.6, 38.2] | 0.372 | [0.291, 0.507] | 2.24 | [1.93, 2.61] |
| M8 | 1 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 92.4 | [66.8, 122] | 1.04 | [0.837, 1.29] | 6.28 | [4.69, 8.03] |
| M8 | 1 | query_adaptive | PE-GP-TS | 20 | 102 | [76, 132] | 1.16 | [1.09, 1.27] | 6.96 | [5.41, 8.6] |
| M8 | 1 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 14.7 | [11.8, 17.6] | 0.166 | [0.132, 0.221] | None | None |
| M8 | 1 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 22.6 | [16.6, 29.5] | 0.256 | [0.199, 0.331] | 1.54 | [1.24, 1.94] |
| M8 | 1 | query_adaptive | RCGP-TS[worst fixed] | 20 | 107 | [69.1, 148] | 1.2 | [0.992, 1.44] | 7.24 | [5.18, 9.4] |
| M8 | 3 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 101 | [73.7, 133] | 0.85 | [0.804, 0.89] | 5.66 | [4.64, 7.36] |
| M8 | 3 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 156 | [125, 187] | 1.31 | [1.11, 1.61] | 8.7 | [6.56, 12.2] |
| M8 | 3 | query_adaptive | GP-TS[worst fixed] | 20 | 201 | [168, 234] | 1.69 | [1.39, 2.1] | 11.3 | [8.42, 15.5] |
| M8 | 3 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 114 | [83.8, 149] | 0.954 | [0.899, 1] | 6.36 | [5.13, 8.47] |
| M8 | 3 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 119 | [89.5, 154] | None | None | 6.66 | [5.43, 8.76] |
| M8 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 29.4 | [21.8, 37.8] | 0.246 | [0.195, 0.306] | 1.64 | [1.37, 2] |
| M8 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 35.1 | [23.9, 48.7] | 0.295 | [0.217, 0.387] | 1.96 | [1.56, 2.46] |
| M8 | 3 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 44.3 | [38.8, 50.9] | 0.372 | [0.303, 0.456] | 2.48 | [2.04, 3.09] |
| M8 | 3 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 125 | [95.8, 158] | 1.05 | [0.982, 1.15] | 7 | [5.58, 9.32] |
| M8 | 3 | query_adaptive | PE-GP-TS | 20 | 129 | [101, 162] | 1.08 | [1.03, 1.15] | 7.21 | [5.86, 9.45] |
| M8 | 3 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 17.9 | [13.1, 23.7] | 0.15 | [0.114, 0.184] | None | None |
| M8 | 3 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 29.9 | [21.1, 40.7] | 0.251 | [0.205, 0.325] | 1.67 | [1.24, 2.35] |
| M8 | 3 | query_adaptive | RCGP-TS[worst fixed] | 20 | 110 | [73.2, 151] | 0.924 | [0.771, 1.09] | 6.16 | [4.7, 8.12] |
| M8 | 5 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 101 | [73.7, 133] | 0.85 | [0.804, 0.89] | 4.41 | [3.95, 5.02] |
| M8 | 5 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 156 | [125, 187] | 1.31 | [1.11, 1.61] | 6.77 | [5.24, 9.38] |
| M8 | 5 | query_adaptive | GP-TS[worst fixed] | 20 | 201 | [168, 234] | 1.69 | [1.39, 2.1] | 8.76 | [6.69, 12.2] |
| M8 | 5 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 114 | [83.8, 149] | 0.954 | [0.899, 1] | 4.95 | [4.41, 5.65] |
| M8 | 5 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 119 | [89.5, 154] | None | None | 5.19 | [4.6, 6.03] |
| M8 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 37 | [25.1, 53] | 0.31 | [0.228, 0.401] | 1.61 | [1.2, 2.04] |
| M8 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 38.4 | [26, 54] | 0.322 | [0.24, 0.418] | 1.67 | [1.24, 2.19] |
| M8 | 5 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 48.6 | [40.8, 58.1] | 0.408 | [0.339, 0.484] | 2.11 | [1.7, 2.72] |
| M8 | 5 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 125 | [95.8, 158] | 1.05 | [0.982, 1.15] | 5.45 | [4.69, 6.64] |
| M8 | 5 | query_adaptive | PE-GP-TS | 20 | 129 | [101, 162] | 1.08 | [1.03, 1.15] | 5.61 | [4.9, 6.72] |
| M8 | 5 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 23 | [15.9, 31.4] | 0.193 | [0.166, 0.217] | None | None |
| M8 | 5 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 33.3 | [23, 45.1] | 0.279 | [0.225, 0.351] | 1.45 | [1.17, 1.89] |
| M8 | 5 | query_adaptive | RCGP-TS[worst fixed] | 20 | 112 | [75, 153] | 0.939 | [0.787, 1.1] | 4.87 | [4.03, 6.02] |

## Limitations

- Exploratory screening (20 seeds); B Wave-0 INCONCLUSIVE, so nothing here supports a paper claim.
- 1-D finite arms (K = 32/64), T = 128, synthetic f ~ GP(0, k_{p*}) with p* drawn uniformly from the bank.
- eta = 1 for every hyperprior method (not tuned); the theoretical eta of PE-GP-TS is used as published.
- 'best fixed prior in hindsight' is a per-seed oracle (minimum over the bank after the fact): ORACLE.

## Next jobs allowed

- B5-B9
