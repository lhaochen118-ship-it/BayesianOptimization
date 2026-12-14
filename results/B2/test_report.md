# B2 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** The effect persists as the bank grows (M = 2, 4, 8).

**Corruption model.** FREQ/CLEAN

**Primary metric.** cumulative regret on clean f (paired); max one-step |Delta log-odds|; final true-prior weight

**Pass rule (frozen before the run).** B1-B4 rule (spec B.8): PASS iff (i) the bounded-score/log-odds lemma passes exact numerical checks in every step of every DPD run (|Delta log-odds| <= eta*D_alpha + 1e-9); (ii) clean regret not materially degraded: clean paired ratio DPD-HP-RCGP-TS(0.1)/HP-GP-TS has 95% CI upper <= 1.10; (iii) max one-step |Delta log-odds| of DPD runs does not grow with A/sigma.  Main-branch signal (reported, needs a theorem for branch PASS): DPD-HP-RCGP-TS beats BOTH HP-GP-TS and the best fixed RCGP-TS in hindsight with paired CIs excluding 1 in the corrupted cells.

**Runs.** 7840 total, 0 failed; seeds: 20.

## Interpretation

Bank size M = 2/4/8, T = 128/256, FREQ A = 100 sigma: DPD-HP-RCGP-TS(0.1) is 0.15-0.36x HP-GP-TS and 0.65-0.94x HP-RCGP-TS[log] (CI < 1 in most M4/M8 cells), but 1.1-1.76x the best fixed RCGP-TS in hindsight, and the gap to the oracle GROWS with M (about 1.1 at M = 2, 1.5 at M = 4, 1.6-1.75 at M = 8).  Clean ratio vs HP-GP-TS 0.95 [0.92, 0.99].  Main-branch signal not met.

## Pass-rule components (spec B.8)

| component | ok |
|---|---|
| i_lemma_every_step_every_DPD_run | True |
| iii_dlogodds_bounded_all_magnitudes | True |
| ii_clean_ratio_DPD_vs_HP-GP-TS_ci_upper_le_1.10 | True |

Clean paired ratio DPD-HP-RCGP-TS(0.1) / HP-GP-TS: {"n": 120, "mean_a": 25.5067122168596, "mean_b": 26.726142899598795, "median_a": 25.074471367905282, "median_b": 26.99464319645726, "mean_diff": -1.2194306827391945, "diff_ci": [-2.2610885284049926, -0.36728711972498446], "median_diff": 0.0, "ratio_of_means": 0.9543731137216399, "ratio_ci": [0.9187989114204332, 0.9855344430784437], "win_rate": 0.5458333333333333, "wilcoxon_p": 0.0675614889685623}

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

| T | bank | budget | vs_HP-GP-TS | ci1 | vs_best_fixed_RCGP | ci2 | vs_HP-RCGP-TS[log] | ci3 | beats_both |
|---|---|---|---|---|---|---|---|---|---|
| 128 | M2 | 1 | 0.342 | [0.263, 0.474] | 1.09 | [0.739, 1.57] | 0.892 | [0.77, 0.981] | False |
| 128 | M2 | 3 | 0.276 | [0.224, 0.345] | 1.17 | [0.896, 1.57] | 0.928 | [0.81, 1.02] | False |
| 128 | M2 | 5 | 0.303 | [0.242, 0.387] | 1.18 | [0.915, 1.62] | 0.948 | [0.841, 1.06] | False |
| 128 | M4 | 1 | 0.362 | [0.273, 0.511] | 1.54 | [1.26, 1.93] | 0.942 | [0.853, 1.03] | False |
| 128 | M4 | 3 | 0.259 | [0.214, 0.323] | 1.46 | [1.27, 1.68] | 0.798 | [0.684, 0.896] | False |
| 128 | M4 | 5 | 0.275 | [0.229, 0.338] | 1.4 | [1.18, 1.68] | 0.762 | [0.624, 0.912] | False |
| 128 | M8 | 1 | 0.293 | [0.235, 0.375] | 1.76 | [1.51, 2.05] | 0.787 | [0.649, 0.926] | False |
| 128 | M8 | 3 | 0.246 | [0.195, 0.306] | 1.64 | [1.37, 2] | 0.663 | [0.537, 0.787] | False |
| 128 | M8 | 5 | 0.31 | [0.228, 0.401] | 1.61 | [1.2, 2.04] | 0.762 | [0.59, 0.939] | False |
| 256 | M2 | 1 | 0.215 | [0.159, 0.322] | 1.1 | [0.762, 1.55] | 0.889 | [0.756, 0.99] | False |
| 256 | M2 | 3 | 0.162 | [0.13, 0.207] | 1.21 | [0.93, 1.6] | 0.914 | [0.788, 1.02] | False |
| 256 | M2 | 5 | 0.174 | [0.138, 0.222] | 1.18 | [0.919, 1.58] | 0.934 | [0.819, 1.04] | False |
| 256 | M4 | 1 | 0.253 | [0.181, 0.389] | 1.54 | [1.28, 1.91] | 0.926 | [0.838, 1.02] | False |
| 256 | M4 | 3 | 0.166 | [0.134, 0.212] | 1.47 | [1.27, 1.69] | 0.797 | [0.688, 0.898] | False |
| 256 | M4 | 5 | 0.174 | [0.142, 0.222] | 1.41 | [1.2, 1.68] | 0.688 | [0.516, 0.896] | False |
| 256 | M8 | 1 | 0.201 | [0.158, 0.271] | 1.75 | [1.49, 2.05] | 0.778 | [0.638, 0.925] | False |
| 256 | M8 | 3 | 0.152 | [0.122, 0.192] | 1.61 | [1.35, 1.95] | 0.65 | [0.527, 0.771] | False |
| 256 | M8 | 5 | 0.188 | [0.143, 0.239] | 1.59 | [1.21, 2.01] | 0.743 | [0.578, 0.912] | False |

## Regret table (paired ratios)

| T | bank | budget | adversary | policy | n | mean | ci | ratio/HP-GP-TS | ci/HP-GP-TS | ratio/RCGP-TS | ci/RCGP-TS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 128 | M2 | 0 | clean | GP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.83 | [0.715, 0.939] | 1 | [1, 1] |
| 128 | M2 | 0 | clean | GP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.877 | [0.779, 0.967] | 1.06 | [1, 1.16] |
| 128 | M2 | 0 | clean | GP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 2.69 | [1.93, 3.6] | 3.25 | [2.4, 4.32] |
| 128 | M2 | 0 | clean | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 23.6 | [19, 28] | 0.995 | [0.97, 1.02] | 1.2 | [1.05, 1.4] |
| 128 | M2 | 0 | clean | HP-GP-TS[log,eta=1] | 20 | 23.7 | [19.1, 28.2] | None | None | 1.2 | [1.06, 1.4] |
| 128 | M2 | 0 | clean | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 23.6 | [19, 28] | 0.995 | [0.97, 1.02] | 1.2 | [1.05, 1.4] |
| 128 | M2 | 0 | clean | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 24 | [19.5, 28.3] | 1.01 | [0.985, 1.05] | 1.22 | [1.07, 1.43] |
| 128 | M2 | 0 | clean | HP-RCGP-TS[log,eta=1] | 20 | 23.7 | [19.1, 28.2] | 1 | [1, 1] | 1.2 | [1.06, 1.4] |
| 128 | M2 | 0 | clean | MAP-prior-GP-TS[log] | 20 | 36.7 | [19, 64.9] | 1.55 | [0.929, 2.5] | 1.87 | [1.08, 3.3] |
| 128 | M2 | 0 | clean | PE-GP-TS | 20 | 30.4 | [26.3, 35] | 1.28 | [1.12, 1.5] | 1.55 | [1.31, 1.88] |
| 128 | M2 | 0 | clean | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.83 | [0.715, 0.939] | None | None |
| 128 | M2 | 0 | clean | RCGP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.877 | [0.779, 0.967] | 1.06 | [1, 1.16] |
| 128 | M2 | 0 | clean | RCGP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 2.69 | [1.93, 3.6] | 3.25 | [2.4, 4.32] |
| 128 | M2 | 1 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 82 | [56.8, 112] | 1.07 | [0.905, 1.34] | 3.4 | [2.37, 5.08] |
| 128 | M2 | 1 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 102 | [73.2, 134] | 1.32 | [1.08, 1.72] | 4.23 | [2.79, 6.77] |
| 128 | M2 | 1 | query_adaptive | GP-TS[worst fixed] | 20 | 149 | [123, 176] | 1.93 | [1.47, 2.74] | 6.18 | [4.4, 8.83] |
| 128 | M2 | 1 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 82 | [58.6, 111] | 1.06 | [0.988, 1.2] | 3.4 | [2.03, 5.54] |
| 128 | M2 | 1 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 77 | [53.2, 107] | None | None | 3.19 | [1.86, 5.33] |
| 128 | M2 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 26.3 | [20.4, 32.7] | 0.342 | [0.263, 0.474] | 1.09 | [0.739, 1.57] |
| 128 | M2 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 25.3 | [20.2, 30.7] | 0.328 | [0.261, 0.443] | 1.05 | [0.719, 1.5] |
| 128 | M2 | 1 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 29.5 | [24.4, 35.1] | 0.383 | [0.298, 0.525] | 1.22 | [0.821, 1.83] |
| 128 | M2 | 1 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 84.4 | [58.6, 114] | 1.1 | [0.953, 1.37] | 3.5 | [2.43, 5.25] |
| 128 | M2 | 1 | query_adaptive | PE-GP-TS | 20 | 115 | [85.1, 147] | 1.49 | [1.19, 1.99] | 4.76 | [3.29, 7.08] |
| 128 | M2 | 1 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 24.1 | [16.1, 35.1] | 0.313 | [0.188, 0.538] | None | None |
| 128 | M2 | 1 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 26.3 | [18, 37] | 0.342 | [0.211, 0.566] | 1.09 | [1, 1.27] |
| 128 | M2 | 1 | query_adaptive | RCGP-TS[worst fixed] | 20 | 78.4 | [53.8, 106] | 1.02 | [0.634, 1.66] | 3.25 | [2.49, 4.36] |
| 128 | M2 | 3 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 120 | [93, 149] | 0.942 | [0.879, 1.01] | 3.99 | [3.06, 5.29] |
| 128 | M2 | 3 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 143 | [117, 170] | 1.12 | [0.99, 1.31] | 4.75 | [3.51, 6.85] |
| 128 | M2 | 3 | query_adaptive | GP-TS[worst fixed] | 20 | 165 | [136, 194] | 1.29 | [1.11, 1.59] | 5.48 | [3.94, 8.26] |
| 128 | M2 | 3 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 125 | [97.6, 155] | 0.98 | [0.94, 1.01] | 4.16 | [3.24, 5.46] |
| 128 | M2 | 3 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 127 | [99.5, 158] | None | None | 4.24 | [3.3, 5.57] |
| 128 | M2 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 35.1 | [26.7, 44.2] | 0.276 | [0.224, 0.345] | 1.17 | [0.896, 1.57] |
| 128 | M2 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 33.4 | [25.9, 41.2] | 0.262 | [0.22, 0.313] | 1.11 | [0.874, 1.47] |
| 128 | M2 | 3 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 37.8 | [31.3, 45.6] | 0.297 | [0.244, 0.373] | 1.26 | [0.962, 1.75] |
| 128 | M2 | 3 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 129 | [99.8, 160] | 1.01 | [0.906, 1.16] | 4.29 | [3.27, 5.74] |
| 128 | M2 | 3 | query_adaptive | PE-GP-TS | 20 | 143 | [114, 172] | 1.12 | [0.974, 1.32] | 4.74 | [3.48, 6.61] |
| 128 | M2 | 3 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 30.1 | [19.5, 43.4] | 0.236 | [0.179, 0.303] | None | None |
| 128 | M2 | 3 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 30.8 | [20.3, 43.9] | 0.241 | [0.186, 0.308] | 1.02 | [1, 1.09] |
| 128 | M2 | 3 | query_adaptive | RCGP-TS[worst fixed] | 20 | 85.5 | [60, 114] | 0.671 | [0.509, 0.844] | 2.84 | [2.13, 3.91] |
| 128 | M2 | 5 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 120 | [93, 149] | 0.942 | [0.879, 1.01] | 3.68 | [2.83, 4.85] |
| 128 | M2 | 5 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 143 | [117, 170] | 1.12 | [0.99, 1.31] | 4.37 | [3.25, 6.24] |
| 128 | M2 | 5 | query_adaptive | GP-TS[worst fixed] | 20 | 165 | [136, 194] | 1.29 | [1.11, 1.59] | 5.04 | [3.64, 7.46] |
| 128 | M2 | 5 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 125 | [97.6, 155] | 0.98 | [0.94, 1.01] | 3.83 | [3.01, 4.96] |
| 128 | M2 | 5 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 127 | [99.5, 158] | None | None | 3.9 | [3.06, 5.05] |
| 128 | M2 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 38.6 | [28.8, 49.5] | 0.303 | [0.242, 0.387] | 1.18 | [0.915, 1.62] |
| 128 | M2 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 36 | [27.6, 45] | 0.283 | [0.232, 0.342] | 1.1 | [0.882, 1.46] |
| 128 | M2 | 5 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 40.7 | [32.1, 50.9] | 0.32 | [0.254, 0.41] | 1.25 | [0.958, 1.73] |
| 128 | M2 | 5 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 129 | [99.8, 160] | 1.01 | [0.906, 1.16] | 3.95 | [3.01, 5.28] |
| 128 | M2 | 5 | query_adaptive | PE-GP-TS | 20 | 143 | [114, 172] | 1.12 | [0.974, 1.32] | 4.37 | [3.21, 6.06] |
| 128 | M2 | 5 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 32.6 | [21.3, 46.8] | 0.256 | [0.198, 0.327] | None | None |
| 128 | M2 | 5 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 33 | [21.8, 47.2] | 0.259 | [0.202, 0.33] | 1.01 | [1, 1.05] |
| 128 | M2 | 5 | query_adaptive | RCGP-TS[worst fixed] | 20 | 92.9 | [65.9, 122] | 0.73 | [0.583, 0.877] | 2.85 | [2.22, 3.77] |
| 128 | M4 | 0 | clean | GP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.577 | [0.47, 0.689] | 1 | [1, 1] |
| 128 | M4 | 0 | clean | GP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.676 | [0.574, 0.791] | 1.17 | [1.07, 1.34] |
| 128 | M4 | 0 | clean | GP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 2.06 | [1.3, 3.01] | 3.56 | [2.18, 5.41] |
| 128 | M4 | 0 | clean | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 26.1 | [20.9, 31.3] | 0.948 | [0.866, 1.02] | 1.64 | [1.39, 2.03] |
| 128 | M4 | 0 | clean | HP-GP-TS[log,eta=1] | 20 | 27.5 | [21.4, 33.5] | None | None | 1.73 | [1.45, 2.13] |
| 128 | M4 | 0 | clean | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 26.1 | [20.9, 31.3] | 0.948 | [0.866, 1.02] | 1.64 | [1.39, 2.03] |
| 128 | M4 | 0 | clean | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 26.2 | [20.4, 32.3] | 0.951 | [0.819, 1.09] | 1.65 | [1.33, 2.17] |
| 128 | M4 | 0 | clean | HP-RCGP-TS[log,eta=1] | 20 | 27.5 | [21.4, 33.5] | 1 | [1, 1] | 1.73 | [1.45, 2.13] |
| 128 | M4 | 0 | clean | MAP-prior-GP-TS[log] | 20 | 28.2 | [18.1, 40] | 1.02 | [0.743, 1.36] | 1.77 | [1.25, 2.44] |
| 128 | M4 | 0 | clean | PE-GP-TS | 20 | 29.3 | [27.2, 31.6] | 1.06 | [0.892, 1.32] | 1.84 | [1.55, 2.33] |
| 128 | M4 | 0 | clean | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.577 | [0.47, 0.689] | None | None |
| 128 | M4 | 0 | clean | RCGP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.676 | [0.574, 0.791] | 1.17 | [1.07, 1.34] |
| 128 | M4 | 0 | clean | RCGP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 2.06 | [1.3, 3.01] | 3.56 | [2.18, 5.41] |
| 128 | M4 | 1 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 66.9 | [44.6, 92.7] | 0.971 | [0.732, 1.35] | 4.13 | [2.68, 6.2] |
| 128 | M4 | 1 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 103 | [74.5, 133] | 1.5 | [1.14, 2.02] | 6.37 | [4.13, 9.73] |
| 128 | M4 | 1 | query_adaptive | GP-TS[worst fixed] | 20 | 156 | [123, 190] | 2.26 | [1.85, 2.9] | 9.63 | [6.91, 13.5] |
| 128 | M4 | 1 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 68.7 | [48.8, 91.1] | 0.998 | [0.967, 1.02] | 4.25 | [2.78, 6.16] |
| 128 | M4 | 1 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 68.9 | [49.2, 90.8] | None | None | 4.26 | [2.79, 6.15] |
| 128 | M4 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 25 | [20.3, 29.8] | 0.362 | [0.273, 0.511] | 1.54 | [1.26, 1.93] |
| 128 | M4 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 25.1 | [20.1, 30.5] | 0.364 | [0.273, 0.515] | 1.55 | [1.24, 2.02] |
| 128 | M4 | 1 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 26.5 | [21.7, 31.2] | 0.385 | [0.294, 0.535] | 1.64 | [1.32, 2.08] |
| 128 | M4 | 1 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 86.2 | [61.4, 115] | 1.25 | [0.898, 1.8] | 5.32 | [3.83, 7.33] |
| 128 | M4 | 1 | query_adaptive | PE-GP-TS | 20 | 87.4 | [62.5, 116] | 1.27 | [1.03, 1.65] | 5.39 | [3.55, 7.92] |
| 128 | M4 | 1 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 16.2 | [12.3, 20.2] | 0.235 | [0.162, 0.358] | None | None |
| 128 | M4 | 1 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 21.3 | [16, 26.9] | 0.309 | [0.221, 0.452] | 1.31 | [1.15, 1.51] |
| 128 | M4 | 1 | query_adaptive | RCGP-TS[worst fixed] | 20 | 78.7 | [47.4, 117] | 1.14 | [0.724, 1.72] | 4.86 | [2.95, 7.53] |
| 128 | M4 | 3 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 95.2 | [72.2, 123] | 0.867 | [0.789, 0.942] | 4.87 | [3.97, 5.93] |
| 128 | M4 | 3 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 139 | [114, 165] | 1.27 | [1.08, 1.54] | 7.13 | [5.6, 9.3] |
| 128 | M4 | 3 | query_adaptive | GP-TS[worst fixed] | 20 | 195 | [164, 227] | 1.77 | [1.47, 2.19] | 9.97 | [7.96, 12.7] |
| 128 | M4 | 3 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 111 | [87.3, 139] | 1.01 | [0.972, 1.05] | 5.67 | [4.66, 6.92] |
| 128 | M4 | 3 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 110 | [84.8, 139] | None | None | 5.62 | [4.45, 7.02] |
| 128 | M4 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 28.4 | [23.1, 33.7] | 0.259 | [0.214, 0.323] | 1.46 | [1.27, 1.68] |
| 128 | M4 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 29 | [23.5, 34.5] | 0.264 | [0.217, 0.331] | 1.48 | [1.26, 1.77] |
| 128 | M4 | 3 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 35.7 | [32.2, 39.1] | 0.325 | [0.263, 0.408] | 1.82 | [1.55, 2.23] |
| 128 | M4 | 3 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 121 | [90.3, 154] | 1.1 | [0.964, 1.28] | 6.19 | [4.82, 7.91] |
| 128 | M4 | 3 | query_adaptive | PE-GP-TS | 20 | 133 | [102, 171] | 1.21 | [1.07, 1.37] | 6.8 | [5.43, 8.43] |
| 128 | M4 | 3 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.5 | [15.2, 24.1] | 0.178 | [0.142, 0.225] | None | None |
| 128 | M4 | 3 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 25.2 | [19.3, 31.4] | 0.23 | [0.192, 0.278] | 1.29 | [1.14, 1.48] |
| 128 | M4 | 3 | query_adaptive | RCGP-TS[worst fixed] | 20 | 87.7 | [57, 125] | 0.798 | [0.599, 0.984] | 4.49 | [3.41, 5.6] |
| 128 | M4 | 5 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 95.2 | [72.2, 123] | 0.856 | [0.781, 0.922] | 4.35 | [3.68, 5.23] |
| 128 | M4 | 5 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 140 | [114, 165] | 1.25 | [1.07, 1.51] | 6.37 | [5.02, 8.48] |
| 128 | M4 | 5 | query_adaptive | GP-TS[worst fixed] | 20 | 195 | [164, 227] | 1.75 | [1.45, 2.15] | 8.89 | [6.99, 11.7] |
| 128 | M4 | 5 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 111 | [87.3, 139] | 0.997 | [0.967, 1.02] | 5.06 | [4.28, 6.14] |
| 128 | M4 | 5 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 111 | [86.9, 140] | None | None | 5.08 | [4.24, 6.25] |
| 128 | M4 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 30.6 | [25, 36.2] | 0.275 | [0.229, 0.338] | 1.4 | [1.18, 1.68] |
| 128 | M4 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 31.4 | [25.2, 37.7] | 0.282 | [0.234, 0.352] | 1.43 | [1.18, 1.78] |
| 128 | M4 | 5 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 40.2 | [33.2, 48.9] | 0.361 | [0.285, 0.454] | 1.83 | [1.43, 2.29] |
| 128 | M4 | 5 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 123 | [92.7, 155] | 1.1 | [0.966, 1.28] | 5.59 | [4.51, 7.18] |
| 128 | M4 | 5 | query_adaptive | PE-GP-TS | 20 | 133 | [102, 171] | 1.2 | [1.06, 1.35] | 6.07 | [5, 7.44] |
| 128 | M4 | 5 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 21.9 | [16.3, 28.6] | 0.197 | [0.16, 0.236] | None | None |
| 128 | M4 | 5 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 27.5 | [20.6, 35] | 0.247 | [0.207, 0.29] | 1.25 | [1.11, 1.44] |
| 128 | M4 | 5 | query_adaptive | RCGP-TS[worst fixed] | 20 | 96.7 | [63, 135] | 0.869 | [0.663, 1.05] | 4.41 | [3.64, 5.21] |
| 128 | M8 | 0 | clean | GP-TS[best fixed in hindsight, ORACLE] | 20 | 12 | [9.61, 14.4] | 0.506 | [0.427, 0.595] | 1 | [1, 1] |
| 128 | M8 | 0 | clean | GP-TS[true prior, ORACLE] | 20 | 19.9 | [14.7, 26.2] | 0.839 | [0.666, 1.06] | 1.66 | [1.26, 2.32] |
| 128 | M8 | 0 | clean | GP-TS[worst fixed] | 20 | 103 | [65.1, 144] | 4.34 | [3.08, 5.59] | 8.57 | [5.8, 11.8] |
| 128 | M8 | 0 | clean | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 22.9 | [18.3, 27.8] | 0.966 | [0.914, 1.03] | 1.91 | [1.66, 2.23] |
| 128 | M8 | 0 | clean | HP-GP-TS[log,eta=1] | 20 | 23.7 | [18.8, 29] | None | None | 1.97 | [1.68, 2.34] |
| 128 | M8 | 0 | clean | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 22.9 | [18.3, 27.8] | 0.966 | [0.914, 1.03] | 1.91 | [1.66, 2.23] |
| 128 | M8 | 0 | clean | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 22.6 | [18.7, 26.5] | 0.956 | [0.845, 1.07] | 1.89 | [1.66, 2.21] |
| 128 | M8 | 0 | clean | HP-RCGP-TS[log,eta=1] | 20 | 23.7 | [18.8, 29] | 1 | [1, 1] | 1.97 | [1.68, 2.34] |
| 128 | M8 | 0 | clean | MAP-prior-GP-TS[log] | 20 | 28.4 | [17.4, 45] | 1.2 | [0.779, 1.89] | 2.37 | [1.46, 4.09] |
| 128 | M8 | 0 | clean | PE-GP-TS | 20 | 40.3 | [34.4, 49.1] | 1.7 | [1.39, 2.14] | 3.36 | [2.67, 4.59] |
| 128 | M8 | 0 | clean | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 12 | [9.61, 14.4] | 0.506 | [0.427, 0.595] | None | None |
| 128 | M8 | 0 | clean | RCGP-TS[true prior, ORACLE] | 20 | 19.9 | [14.7, 26.2] | 0.839 | [0.666, 1.06] | 1.66 | [1.26, 2.32] |
| 128 | M8 | 0 | clean | RCGP-TS[worst fixed] | 20 | 103 | [65.1, 144] | 4.34 | [3.08, 5.59] | 8.57 | [5.8, 11.8] |
| 128 | M8 | 1 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 51.2 | [31.7, 78.2] | 0.578 | [0.414, 0.763] | 3.48 | [2.22, 5.08] |
| 128 | M8 | 1 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 98.8 | [66, 134] | 1.12 | [0.838, 1.49] | 6.72 | [4.46, 9.48] |
| 128 | M8 | 1 | query_adaptive | GP-TS[worst fixed] | 20 | 180 | [143, 217] | 2.04 | [1.58, 2.79] | 12.2 | [9.67, 15.5] |
| 128 | M8 | 1 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 83.7 | [58.6, 113] | 0.946 | [0.89, 0.996] | 5.69 | [4.3, 7.17] |
| 128 | M8 | 1 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 88.5 | [62.2, 118] | None | None | 6.01 | [4.52, 7.57] |
| 128 | M8 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 25.9 | [19.6, 33] | 0.293 | [0.235, 0.375] | 1.76 | [1.51, 2.05] |
| 128 | M8 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 28.3 | [21.9, 35.6] | 0.32 | [0.259, 0.408] | 1.93 | [1.63, 2.26] |
| 128 | M8 | 1 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 32.9 | [27.6, 38.2] | 0.372 | [0.291, 0.507] | 2.24 | [1.93, 2.61] |
| 128 | M8 | 1 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 92.4 | [66.8, 122] | 1.04 | [0.837, 1.29] | 6.28 | [4.69, 8.03] |
| 128 | M8 | 1 | query_adaptive | PE-GP-TS | 20 | 102 | [76, 132] | 1.16 | [1.09, 1.27] | 6.96 | [5.41, 8.6] |
| 128 | M8 | 1 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 14.7 | [11.8, 17.6] | 0.166 | [0.132, 0.221] | None | None |
| 128 | M8 | 1 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 22.6 | [16.6, 29.5] | 0.256 | [0.199, 0.331] | 1.54 | [1.24, 1.94] |
| 128 | M8 | 1 | query_adaptive | RCGP-TS[worst fixed] | 20 | 107 | [69.1, 148] | 1.2 | [0.992, 1.44] | 7.24 | [5.18, 9.4] |
| 128 | M8 | 3 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 101 | [73.7, 133] | 0.85 | [0.804, 0.89] | 5.66 | [4.64, 7.36] |
| 128 | M8 | 3 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 156 | [125, 187] | 1.31 | [1.11, 1.61] | 8.7 | [6.56, 12.2] |
| 128 | M8 | 3 | query_adaptive | GP-TS[worst fixed] | 20 | 201 | [168, 234] | 1.69 | [1.39, 2.1] | 11.3 | [8.42, 15.5] |
| 128 | M8 | 3 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 114 | [83.8, 149] | 0.954 | [0.899, 1] | 6.36 | [5.13, 8.47] |
| 128 | M8 | 3 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 119 | [89.5, 154] | None | None | 6.66 | [5.43, 8.76] |
| 128 | M8 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 29.4 | [21.8, 37.8] | 0.246 | [0.195, 0.306] | 1.64 | [1.37, 2] |
| 128 | M8 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 35.1 | [23.9, 48.7] | 0.295 | [0.217, 0.387] | 1.96 | [1.56, 2.46] |
| 128 | M8 | 3 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 44.3 | [38.8, 50.9] | 0.372 | [0.303, 0.456] | 2.48 | [2.04, 3.09] |
| 128 | M8 | 3 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 125 | [95.8, 158] | 1.05 | [0.982, 1.15] | 7 | [5.58, 9.32] |
| 128 | M8 | 3 | query_adaptive | PE-GP-TS | 20 | 129 | [101, 162] | 1.08 | [1.03, 1.15] | 7.21 | [5.86, 9.45] |
| 128 | M8 | 3 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 17.9 | [13.1, 23.7] | 0.15 | [0.114, 0.184] | None | None |
| 128 | M8 | 3 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 29.9 | [21.1, 40.7] | 0.251 | [0.205, 0.325] | 1.67 | [1.24, 2.35] |
| 128 | M8 | 3 | query_adaptive | RCGP-TS[worst fixed] | 20 | 110 | [73.2, 151] | 0.924 | [0.771, 1.09] | 6.16 | [4.7, 8.12] |
| 128 | M8 | 5 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 101 | [73.7, 133] | 0.85 | [0.804, 0.89] | 4.41 | [3.95, 5.02] |
| 128 | M8 | 5 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 156 | [125, 187] | 1.31 | [1.11, 1.61] | 6.77 | [5.24, 9.38] |
| 128 | M8 | 5 | query_adaptive | GP-TS[worst fixed] | 20 | 201 | [168, 234] | 1.69 | [1.39, 2.1] | 8.76 | [6.69, 12.2] |
| 128 | M8 | 5 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 114 | [83.8, 149] | 0.954 | [0.899, 1] | 4.95 | [4.41, 5.65] |
| 128 | M8 | 5 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 119 | [89.5, 154] | None | None | 5.19 | [4.6, 6.03] |
| 128 | M8 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 37 | [25.1, 53] | 0.31 | [0.228, 0.401] | 1.61 | [1.2, 2.04] |
| 128 | M8 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 38.4 | [26, 54] | 0.322 | [0.24, 0.418] | 1.67 | [1.24, 2.19] |
| 128 | M8 | 5 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 48.6 | [40.8, 58.1] | 0.408 | [0.339, 0.484] | 2.11 | [1.7, 2.72] |
| 128 | M8 | 5 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 125 | [95.8, 158] | 1.05 | [0.982, 1.15] | 5.45 | [4.69, 6.64] |
| 128 | M8 | 5 | query_adaptive | PE-GP-TS | 20 | 129 | [101, 162] | 1.08 | [1.03, 1.15] | 5.61 | [4.9, 6.72] |
| 128 | M8 | 5 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 23 | [15.9, 31.4] | 0.193 | [0.166, 0.217] | None | None |
| 128 | M8 | 5 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 33.3 | [23, 45.1] | 0.279 | [0.225, 0.351] | 1.45 | [1.17, 1.89] |
| 128 | M8 | 5 | query_adaptive | RCGP-TS[worst fixed] | 20 | 112 | [75, 153] | 0.939 | [0.787, 1.1] | 4.87 | [4.03, 6.02] |
| 256 | M2 | 0 | clean | GP-TS[best fixed in hindsight, ORACLE] | 20 | 21.7 | [16.9, 26.3] | 0.842 | [0.736, 0.94] | 1 | [1, 1] |
| 256 | M2 | 0 | clean | GP-TS[true prior, ORACLE] | 20 | 22.6 | [17.9, 27] | 0.877 | [0.788, 0.959] | 1.04 | [1, 1.15] |
| 256 | M2 | 0 | clean | GP-TS[worst fixed] | 20 | 110 | [68.7, 158] | 4.28 | [2.77, 6.06] | 5.08 | [3.45, 6.99] |
| 256 | M2 | 0 | clean | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 25.6 | [21, 30.3] | 0.993 | [0.973, 1.01] | 1.18 | [1.04, 1.36] |
| 256 | M2 | 0 | clean | HP-GP-TS[log,eta=1] | 20 | 25.8 | [21.1, 30.5] | None | None | 1.19 | [1.06, 1.36] |
| 256 | M2 | 0 | clean | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 25.6 | [21, 30.3] | 0.993 | [0.973, 1.01] | 1.18 | [1.04, 1.36] |
| 256 | M2 | 0 | clean | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 26.1 | [21.5, 30.6] | 1.01 | [0.988, 1.04] | 1.2 | [1.06, 1.39] |
| 256 | M2 | 0 | clean | HP-RCGP-TS[log,eta=1] | 20 | 25.8 | [21.1, 30.5] | 1 | [1, 1] | 1.19 | [1.06, 1.36] |
| 256 | M2 | 0 | clean | MAP-prior-GP-TS[log] | 20 | 47.7 | [22.4, 90.3] | 1.85 | [0.98, 3.28] | 2.19 | [1.12, 4.26] |
| 256 | M2 | 0 | clean | PE-GP-TS | 20 | 35.4 | [31.3, 39.8] | 1.37 | [1.2, 1.58] | 1.63 | [1.39, 1.97] |
| 256 | M2 | 0 | clean | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 21.7 | [16.9, 26.3] | 0.842 | [0.736, 0.94] | None | None |
| 256 | M2 | 0 | clean | RCGP-TS[true prior, ORACLE] | 20 | 22.6 | [17.9, 27] | 0.877 | [0.788, 0.959] | 1.04 | [1, 1.15] |
| 256 | M2 | 0 | clean | RCGP-TS[worst fixed] | 20 | 110 | [68.7, 158] | 4.28 | [2.77, 6.06] | 5.08 | [3.45, 6.99] |
| 256 | M2 | 1 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 146 | [95.1, 207] | 1.1 | [0.899, 1.48] | 5.62 | [3.75, 8.47] |
| 256 | M2 | 1 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 188 | [129, 254] | 1.41 | [1.1, 1.96] | 7.22 | [4.62, 11.6] |
| 256 | M2 | 1 | query_adaptive | GP-TS[worst fixed] | 20 | 288 | [235, 343] | 2.16 | [1.57, 3.31] | 11.1 | [8.05, 15.5] |
| 256 | M2 | 1 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 142 | [94.2, 200] | 1.06 | [0.977, 1.21] | 5.45 | [3.07, 9.07] |
| 256 | M2 | 1 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 133 | [85.3, 193] | None | None | 5.13 | [2.79, 8.78] |
| 256 | M2 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 28.7 | [22.6, 35.2] | 0.215 | [0.159, 0.322] | 1.1 | [0.762, 1.55] |
| 256 | M2 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 27.8 | [22.6, 33.4] | 0.208 | [0.158, 0.306] | 1.07 | [0.748, 1.49] |
| 256 | M2 | 1 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 32.2 | [27, 38] | 0.242 | [0.179, 0.357] | 1.24 | [0.844, 1.82] |
| 256 | M2 | 1 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 150 | [97.4, 212] | 1.12 | [0.949, 1.5] | 5.76 | [3.83, 8.74] |
| 256 | M2 | 1 | query_adaptive | PE-GP-TS | 20 | 212 | [150, 279] | 1.59 | [1.2, 2.3] | 8.16 | [5.57, 12.2] |
| 256 | M2 | 1 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 26 | [17.9, 36.7] | 0.195 | [0.114, 0.359] | None | None |
| 256 | M2 | 1 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 28.9 | [20.1, 39.8] | 0.217 | [0.13, 0.383] | 1.11 | [1, 1.33] |
| 256 | M2 | 1 | query_adaptive | RCGP-TS[worst fixed] | 20 | 139 | [87.3, 197] | 1.04 | [0.569, 1.91] | 5.33 | [3.96, 7.2] |
| 256 | M2 | 3 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 228 | [173, 287] | 0.961 | [0.896, 1.02] | 7.17 | [5.58, 9.32] |
| 256 | M2 | 3 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 274 | [223, 328] | 1.16 | [1.02, 1.38] | 8.63 | [6.45, 12.3] |
| 256 | M2 | 3 | query_adaptive | GP-TS[worst fixed] | 20 | 320 | [264, 379] | 1.35 | [1.14, 1.71] | 10.1 | [7.31, 14.9] |
| 256 | M2 | 3 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 231 | [177, 289] | 0.974 | [0.922, 1] | 7.27 | [5.74, 9.37] |
| 256 | M2 | 3 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 237 | [182, 296] | None | None | 7.46 | [5.86, 9.63] |
| 256 | M2 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 38.3 | [29.7, 47.7] | 0.162 | [0.13, 0.207] | 1.21 | [0.93, 1.6] |
| 256 | M2 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 36.4 | [28.8, 44.2] | 0.154 | [0.128, 0.187] | 1.15 | [0.906, 1.49] |
| 256 | M2 | 3 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 41.9 | [35.4, 49.8] | 0.177 | [0.143, 0.229] | 1.32 | [1.01, 1.82] |
| 256 | M2 | 3 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 243 | [185, 306] | 1.03 | [0.908, 1.2] | 7.67 | [5.9, 10.1] |
| 256 | M2 | 3 | query_adaptive | PE-GP-TS | 20 | 271 | [214, 330] | 1.15 | [0.98, 1.38] | 8.56 | [6.38, 11.7] |
| 256 | M2 | 3 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 31.7 | [21.1, 44.9] | 0.134 | [0.104, 0.171] | None | None |
| 256 | M2 | 3 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 32.6 | [22.2, 45.6] | 0.138 | [0.108, 0.174] | 1.03 | [1, 1.11] |
| 256 | M2 | 3 | query_adaptive | RCGP-TS[worst fixed] | 20 | 144 | [92.8, 201] | 0.61 | [0.417, 0.812] | 4.55 | [3.3, 6.3] |
| 256 | M2 | 5 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 228 | [173, 287] | 0.961 | [0.896, 1.02] | 6.52 | [5.1, 8.42] |
| 256 | M2 | 5 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 274 | [223, 328] | 1.16 | [1.02, 1.38] | 7.85 | [5.91, 11] |
| 256 | M2 | 5 | query_adaptive | GP-TS[worst fixed] | 20 | 320 | [264, 379] | 1.35 | [1.14, 1.71] | 9.17 | [6.69, 13.4] |
| 256 | M2 | 5 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 231 | [177, 289] | 0.974 | [0.922, 1] | 6.6 | [5.25, 8.44] |
| 256 | M2 | 5 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 237 | [182, 296] | None | None | 6.78 | [5.38, 8.66] |
| 256 | M2 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 41.1 | [31.1, 52] | 0.174 | [0.138, 0.222] | 1.18 | [0.919, 1.58] |
| 256 | M2 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 38.5 | [30, 47.3] | 0.163 | [0.134, 0.196] | 1.1 | [0.891, 1.42] |
| 256 | M2 | 5 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 44 | [35.5, 54.2] | 0.186 | [0.146, 0.243] | 1.26 | [0.972, 1.73] |
| 256 | M2 | 5 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 243 | [185, 306] | 1.03 | [0.908, 1.2] | 6.97 | [5.36, 9.18] |
| 256 | M2 | 5 | query_adaptive | PE-GP-TS | 20 | 271 | [214, 330] | 1.15 | [0.98, 1.38] | 7.78 | [5.82, 10.6] |
| 256 | M2 | 5 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 34.9 | [23.4, 49] | 0.147 | [0.115, 0.186] | None | None |
| 256 | M2 | 5 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 35.5 | [24.2, 49.5] | 0.15 | [0.118, 0.188] | 1.02 | [1, 1.07] |
| 256 | M2 | 5 | query_adaptive | RCGP-TS[worst fixed] | 20 | 164 | [110, 223] | 0.693 | [0.507, 0.885] | 4.7 | [3.57, 6.33] |
| 256 | M4 | 0 | clean | GP-TS[best fixed in hindsight, ORACLE] | 20 | 17.8 | [13.2, 22.7] | 0.556 | [0.437, 0.684] | 1 | [1, 1] |
| 256 | M4 | 0 | clean | GP-TS[true prior, ORACLE] | 20 | 20.9 | [16.5, 25.4] | 0.651 | [0.529, 0.786] | 1.17 | [1.06, 1.35] |
| 256 | M4 | 0 | clean | GP-TS[worst fixed] | 20 | 89.6 | [41.7, 153] | 2.8 | [1.41, 4.58] | 5.03 | [2.54, 8.18] |
| 256 | M4 | 0 | clean | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 28.8 | [23.3, 34.2] | 0.899 | [0.769, 1.01] | 1.62 | [1.36, 2.01] |
| 256 | M4 | 0 | clean | HP-GP-TS[log,eta=1] | 20 | 32.1 | [24.9, 39.2] | None | None | 1.8 | [1.46, 2.29] |
| 256 | M4 | 0 | clean | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 28.8 | [23.3, 34.2] | 0.899 | [0.769, 1.01] | 1.62 | [1.36, 2.01] |
| 256 | M4 | 0 | clean | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 28.8 | [23, 34.9] | 0.898 | [0.743, 1.06] | 1.62 | [1.31, 2.1] |
| 256 | M4 | 0 | clean | HP-RCGP-TS[log,eta=1] | 20 | 32.1 | [24.9, 39.2] | 1 | [1, 1] | 1.8 | [1.46, 2.29] |
| 256 | M4 | 0 | clean | MAP-prior-GP-TS[log] | 20 | 34.3 | [19.9, 52.7] | 1.07 | [0.678, 1.56] | 1.93 | [1.22, 2.82] |
| 256 | M4 | 0 | clean | PE-GP-TS | 20 | 35 | [32.9, 37.1] | 1.09 | [0.917, 1.35] | 1.97 | [1.62, 2.53] |
| 256 | M4 | 0 | clean | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 17.8 | [13.2, 22.7] | 0.556 | [0.437, 0.684] | None | None |
| 256 | M4 | 0 | clean | RCGP-TS[true prior, ORACLE] | 20 | 20.9 | [16.5, 25.4] | 0.651 | [0.529, 0.786] | 1.17 | [1.06, 1.35] |
| 256 | M4 | 0 | clean | RCGP-TS[worst fixed] | 20 | 89.6 | [41.7, 153] | 2.8 | [1.41, 4.58] | 5.03 | [2.54, 8.18] |
| 256 | M4 | 1 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 115 | [72.7, 165] | 1.05 | [0.752, 1.6] | 6.39 | [3.87, 9.98] |
| 256 | M4 | 1 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 191 | [133, 250] | 1.73 | [1.24, 2.55] | 10.5 | [6.52, 16.6] |
| 256 | M4 | 1 | query_adaptive | GP-TS[worst fixed] | 20 | 292 | [229, 358] | 2.66 | [2.07, 3.71] | 16.2 | [11.4, 22.9] |
| 256 | M4 | 1 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 110 | [72.3, 153] | 0.999 | [0.978, 1.02] | 6.08 | [3.71, 9.11] |
| 256 | M4 | 1 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 110 | [72.8, 152] | None | None | 6.08 | [3.73, 9.1] |
| 256 | M4 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 27.8 | [22.8, 32.9] | 0.253 | [0.181, 0.389] | 1.54 | [1.28, 1.91] |
| 256 | M4 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 28.2 | [23.1, 33.7] | 0.257 | [0.186, 0.393] | 1.56 | [1.28, 2] |
| 256 | M4 | 1 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 30 | [24.9, 34.9] | 0.273 | [0.2, 0.412] | 1.66 | [1.37, 2.07] |
| 256 | M4 | 1 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 148 | [96.6, 208] | 1.34 | [0.883, 2.1] | 8.17 | [5.32, 11.9] |
| 256 | M4 | 1 | query_adaptive | PE-GP-TS | 20 | 149 | [98.7, 206] | 1.36 | [1.05, 1.89] | 8.25 | [5.06, 12.6] |
| 256 | M4 | 1 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 18.1 | [13.8, 22.4] | 0.164 | [0.11, 0.268] | None | None |
| 256 | M4 | 1 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 23.3 | [17.7, 29.2] | 0.212 | [0.148, 0.33] | 1.29 | [1.14, 1.48] |
| 256 | M4 | 1 | query_adaptive | RCGP-TS[worst fixed] | 20 | 135 | [70.7, 213] | 1.22 | [0.693, 1.99] | 7.45 | [3.95, 12.3] |
| 256 | M4 | 3 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 178 | [132, 233] | 0.931 | [0.869, 0.992] | 8.24 | [6.44, 10.3] |
| 256 | M4 | 3 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 266 | [213, 318] | 1.39 | [1.15, 1.75] | 12.3 | [9.31, 16.5] |
| 256 | M4 | 3 | query_adaptive | GP-TS[worst fixed] | 20 | 374 | [316, 434] | 1.96 | [1.59, 2.5] | 17.3 | [13.8, 21.9] |
| 256 | M4 | 3 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 193 | [147, 249] | 1.01 | [0.985, 1.05] | 8.95 | [7.02, 11.2] |
| 256 | M4 | 3 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 191 | [143, 248] | None | None | 8.85 | [6.76, 11.2] |
| 256 | M4 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 31.6 | [26.1, 37] | 0.166 | [0.134, 0.212] | 1.47 | [1.27, 1.69] |
| 256 | M4 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 32.2 | [26.3, 38.1] | 0.169 | [0.136, 0.216] | 1.49 | [1.29, 1.75] |
| 256 | M4 | 3 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 39.6 | [35.8, 43.5] | 0.208 | [0.164, 0.268] | 1.84 | [1.56, 2.23] |
| 256 | M4 | 3 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 219 | [159, 284] | 1.15 | [0.997, 1.37] | 10.2 | [7.52, 13.3] |
| 256 | M4 | 3 | query_adaptive | PE-GP-TS | 20 | 248 | [186, 325] | 1.3 | [1.13, 1.51] | 11.5 | [8.85, 14.7] |
| 256 | M4 | 3 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 21.6 | [17, 26.2] | 0.113 | [0.0893, 0.148] | None | None |
| 256 | M4 | 3 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 27.4 | [21.6, 33.3] | 0.143 | [0.119, 0.178] | 1.27 | [1.13, 1.45] |
| 256 | M4 | 3 | query_adaptive | RCGP-TS[worst fixed] | 20 | 155 | [90.9, 233] | 0.812 | [0.556, 1.04] | 7.19 | [4.81, 9.69] |
| 256 | M4 | 5 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 178 | [132, 233] | 0.919 | [0.862, 0.971] | 7.44 | [6.14, 8.98] |
| 256 | M4 | 5 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 267 | [214, 319] | 1.38 | [1.14, 1.73] | 11.2 | [8.57, 15.2] |
| 256 | M4 | 5 | query_adaptive | GP-TS[worst fixed] | 20 | 374 | [316, 434] | 1.94 | [1.57, 2.46] | 15.6 | [12.3, 20.6] |
| 256 | M4 | 5 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 193 | [147, 249] | 0.999 | [0.981, 1.02] | 8.08 | [6.66, 9.81] |
| 256 | M4 | 5 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 193 | [147, 249] | None | None | 8.09 | [6.61, 9.9] |
| 256 | M4 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 33.6 | [27.4, 39.8] | 0.174 | [0.142, 0.222] | 1.41 | [1.2, 1.68] |
| 256 | M4 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 35.1 | [28.2, 42.3] | 0.181 | [0.147, 0.234] | 1.47 | [1.21, 1.83] |
| 256 | M4 | 5 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 48.8 | [38.2, 64.5] | 0.253 | [0.185, 0.342] | 2.04 | [1.53, 2.66] |
| 256 | M4 | 5 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 222 | [163, 286] | 1.15 | [0.999, 1.36] | 9.28 | [7.25, 12] |
| 256 | M4 | 5 | query_adaptive | PE-GP-TS | 20 | 248 | [186, 325] | 1.28 | [1.12, 1.48] | 10.4 | [8.31, 12.9] |
| 256 | M4 | 5 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 23.9 | [17.9, 30.7] | 0.124 | [0.101, 0.151] | None | None |
| 256 | M4 | 5 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 29.5 | [22.7, 36.7] | 0.153 | [0.13, 0.182] | 1.23 | [1.1, 1.42] |
| 256 | M4 | 5 | query_adaptive | RCGP-TS[worst fixed] | 20 | 174 | [103, 255] | 0.902 | [0.638, 1.12] | 7.29 | [5.38, 9.01] |
| 256 | M8 | 0 | clean | GP-TS[best fixed in hindsight, ORACLE] | 20 | 14.1 | [11.2, 17] | 0.513 | [0.421, 0.611] | 1 | [1, 1] |
| 256 | M8 | 0 | clean | GP-TS[true prior, ORACLE] | 20 | 22.6 | [17, 29.1] | 0.819 | [0.675, 0.991] | 1.6 | [1.24, 2.2] |
| 256 | M8 | 0 | clean | GP-TS[worst fixed] | 20 | 187 | [110, 272] | 6.79 | [4.46, 8.99] | 13.2 | [8.33, 19] |
| 256 | M8 | 0 | clean | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 26 | [21.2, 31.1] | 0.945 | [0.881, 1] | 1.84 | [1.56, 2.24] |
| 256 | M8 | 0 | clean | HP-GP-TS[log,eta=1] | 20 | 27.5 | [22.3, 33] | None | None | 1.95 | [1.64, 2.38] |
| 256 | M8 | 0 | clean | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 26 | [21.2, 31.1] | 0.945 | [0.881, 1] | 1.84 | [1.56, 2.24] |
| 256 | M8 | 0 | clean | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 26.2 | [22.1, 30.4] | 0.953 | [0.854, 1.05] | 1.86 | [1.61, 2.25] |
| 256 | M8 | 0 | clean | HP-RCGP-TS[log,eta=1] | 20 | 27.5 | [22.3, 33] | 1 | [1, 1] | 1.95 | [1.64, 2.38] |
| 256 | M8 | 0 | clean | MAP-prior-GP-TS[log] | 20 | 37.5 | [19.9, 67.2] | 1.36 | [0.774, 2.4] | 2.65 | [1.39, 5.32] |
| 256 | M8 | 0 | clean | PE-GP-TS | 20 | 47.3 | [41.6, 55.5] | 1.72 | [1.45, 2.05] | 3.35 | [2.7, 4.47] |
| 256 | M8 | 0 | clean | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 14.1 | [11.2, 17] | 0.513 | [0.421, 0.611] | None | None |
| 256 | M8 | 0 | clean | RCGP-TS[true prior, ORACLE] | 20 | 22.6 | [17, 29.1] | 0.819 | [0.675, 0.991] | 1.6 | [1.24, 2.2] |
| 256 | M8 | 0 | clean | RCGP-TS[worst fixed] | 20 | 187 | [110, 272] | 6.79 | [4.46, 8.99] | 13.2 | [8.33, 19] |
| 256 | M8 | 1 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 81.2 | [43.3, 136] | 0.567 | [0.351, 0.826] | 4.92 | [2.7, 7.89] |
| 256 | M8 | 1 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 182 | [115, 253] | 1.27 | [0.894, 1.82] | 11 | [6.98, 16] |
| 256 | M8 | 1 | query_adaptive | GP-TS[worst fixed] | 20 | 346 | [272, 422] | 2.42 | [1.8, 3.53] | 21 | [16.2, 27.2] |
| 256 | M8 | 1 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 139 | [90.6, 196] | 0.971 | [0.915, 1.02] | 8.44 | [5.95, 11] |
| 256 | M8 | 1 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 143 | [94, 201] | None | None | 8.69 | [6.12, 11.2] |
| 256 | M8 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 28.8 | [22.2, 36.3] | 0.201 | [0.158, 0.271] | 1.75 | [1.49, 2.05] |
| 256 | M8 | 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 30.9 | [24.6, 37.8] | 0.216 | [0.169, 0.294] | 1.87 | [1.61, 2.17] |
| 256 | M8 | 1 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 37.1 | [31.4, 42.7] | 0.259 | [0.192, 0.383] | 2.25 | [1.92, 2.64] |
| 256 | M8 | 1 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 159 | [107, 220] | 1.11 | [0.859, 1.43] | 9.67 | [6.79, 12.7] |
| 256 | M8 | 1 | query_adaptive | PE-GP-TS | 20 | 163 | [115, 219] | 1.14 | [1, 1.31] | 9.91 | [7.35, 12.5] |
| 256 | M8 | 1 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 16.5 | [13.3, 19.7] | 0.115 | [0.0892, 0.163] | None | None |
| 256 | M8 | 1 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 25 | [18.6, 32.1] | 0.174 | [0.132, 0.238] | 1.51 | [1.24, 1.9] |
| 256 | M8 | 1 | query_adaptive | RCGP-TS[worst fixed] | 20 | 192 | [115, 276] | 1.34 | [1.05, 1.67] | 11.6 | [7.84, 15.6] |
| 256 | M8 | 3 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 188 | [133, 254] | 0.891 | [0.833, 0.939] | 9.46 | [7.54, 12.3] |
| 256 | M8 | 3 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 300 | [238, 363] | 1.42 | [1.17, 1.82] | 15.1 | [11.3, 20.8] |
| 256 | M8 | 3 | query_adaptive | GP-TS[worst fixed] | 20 | 393 | [325, 460] | 1.86 | [1.48, 2.41] | 19.7 | [14.9, 26.7] |
| 256 | M8 | 3 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 205 | [146, 274] | 0.967 | [0.927, 1] | 10.3 | [8.15, 13.6] |
| 256 | M8 | 3 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 212 | [153, 280] | None | None | 10.6 | [8.54, 13.9] |
| 256 | M8 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 32.2 | [24.3, 40.7] | 0.152 | [0.122, 0.192] | 1.61 | [1.35, 1.95] |
| 256 | M8 | 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 42.4 | [27.3, 62.4] | 0.2 | [0.136, 0.303] | 2.13 | [1.56, 3.04] |
| 256 | M8 | 3 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 49.4 | [44.4, 55.3] | 0.234 | [0.185, 0.301] | 2.48 | [2.06, 3.07] |
| 256 | M8 | 3 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 229 | [170, 295] | 1.08 | [1, 1.19] | 11.5 | [9.03, 15.2] |
| 256 | M8 | 3 | query_adaptive | PE-GP-TS | 20 | 227 | [172, 291] | 1.07 | [1.01, 1.16] | 11.4 | [9.2, 15] |
| 256 | M8 | 3 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.9 | [15, 25.8] | 0.0942 | [0.0717, 0.117] | None | None |
| 256 | M8 | 3 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 32.7 | [23.9, 43.1] | 0.154 | [0.125, 0.201] | 1.64 | [1.25, 2.22] |
| 256 | M8 | 3 | query_adaptive | RCGP-TS[worst fixed] | 20 | 201 | [125, 284] | 0.951 | [0.755, 1.16] | 10.1 | [7.35, 13.4] |
| 256 | M8 | 5 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 188 | [133, 254] | 0.891 | [0.833, 0.939] | 7.53 | [6.64, 8.42] |
| 256 | M8 | 5 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 300 | [238, 363] | 1.42 | [1.17, 1.82] | 12 | [9.26, 16.4] |
| 256 | M8 | 5 | query_adaptive | GP-TS[worst fixed] | 20 | 393 | [325, 460] | 1.86 | [1.48, 2.41] | 15.7 | [11.9, 21.7] |
| 256 | M8 | 5 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 205 | [146, 274] | 0.967 | [0.927, 1] | 8.17 | [7.2, 9.19] |
| 256 | M8 | 5 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 212 | [153, 280] | None | None | 8.45 | [7.49, 9.53] |
| 256 | M8 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 39.8 | [27.7, 55.5] | 0.188 | [0.143, 0.239] | 1.59 | [1.21, 2.01] |
| 256 | M8 | 5 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 45.4 | [29.1, 66.3] | 0.215 | [0.149, 0.316] | 1.82 | [1.25, 2.66] |
| 256 | M8 | 5 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 53.5 | [46.1, 62.6] | 0.253 | [0.206, 0.315] | 2.14 | [1.72, 2.73] |
| 256 | M8 | 5 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 229 | [170, 295] | 1.08 | [1, 1.19] | 9.14 | [7.8, 10.9] |
| 256 | M8 | 5 | query_adaptive | PE-GP-TS | 20 | 227 | [172, 291] | 1.07 | [1.01, 1.16] | 9.07 | [7.98, 10.6] |
| 256 | M8 | 5 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 25 | [17.8, 33.7] | 0.118 | [0.105, 0.134] | None | None |
| 256 | M8 | 5 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 35.4 | [25.3, 46.9] | 0.167 | [0.137, 0.21] | 1.41 | [1.16, 1.82] |
| 256 | M8 | 5 | query_adaptive | RCGP-TS[worst fixed] | 20 | 204 | [128, 287] | 0.965 | [0.775, 1.17] | 8.15 | [6.42, 10.2] |

## Limitations

- Exploratory screening (20 seeds); B Wave-0 INCONCLUSIVE, so nothing here supports a paper claim.
- 1-D finite arms (K = 32/64), T = 128, synthetic f ~ GP(0, k_{p*}) with p* drawn uniformly from the bank.
- eta = 1 for every hyperprior method (not tuned); the theoretical eta of PE-GP-TS is used as published.
- 'best fixed prior in hindsight' is a per-seed oracle (minimum over the bank after the fact): ORACLE.

## Next jobs allowed

- B5-B9
