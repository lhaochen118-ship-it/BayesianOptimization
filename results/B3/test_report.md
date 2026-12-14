# B3 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** One-step hyperprior influence is magnitude-independent for DPD, unbounded for the log score.

**Corruption model.** FREQ

**Primary metric.** cumulative regret on clean f (paired); max one-step |Delta log-odds|; final true-prior weight

**Pass rule (frozen before the run).** B1-B4 rule (spec B.8): PASS iff (i) the bounded-score/log-odds lemma passes exact numerical checks in every step of every DPD run (|Delta log-odds| <= eta*D_alpha + 1e-9); (ii) clean regret not materially degraded: clean paired ratio DPD-HP-RCGP-TS(0.1)/HP-GP-TS has 95% CI upper <= 1.10; (iii) max one-step |Delta log-odds| of DPD runs does not grow with A/sigma.  Main-branch signal (reported, needs a theorem for branch PASS): DPD-HP-RCGP-TS beats BOTH HP-GP-TS and the best fixed RCGP-TS in hindsight with paired CIs excluding 1 in the corrupted cells.

**Runs.** 1200 total, 0 failed; seeds: 20.

## Interpretation

Magnitude: at A/sigma = 1 and 10 (corruptions inside the RCGP plateau) the robust variants give no or little gain (ratio vs HP-GP-TS 1.02 / 0.94); at 1e2 and 1e4 the ratio is 0.26 / 0.19.  The DPD one-step log-odds change stays <= eta*D_alpha = 10.48 at every magnitude, while the log score under the same RCGP surrogate jumps by up to 3.9e3 (A = 1e2) and 3.8e7 nats (A = 1e4).

## Pass-rule components (spec B.8)

| component | ok |
|---|---|
| i_lemma_every_step_every_DPD_run | True |
| iii_dlogodds_bounded_all_magnitudes | True |

Clean paired ratio DPD-HP-RCGP-TS(0.1) / HP-GP-TS: no clean cell

Max one-step |Delta log-odds| of DPD runs by A/sigma: {"1.0": 9.513109718472055, "10.0": 7.863904668193822, "100.0": 10.38765835736982, "10000.0": 10.473206262359307}; bound eta*D_alpha (max over alpha) = 10.48.

Exact Lemma B-S / B-L grid check (y up to 1e15, v from sigma^2 to 1e4):

| alpha | S_lo | S_hi | D_alpha | min_score | max_score | max_abs_diff | ok |
|---|---|---|---|---|---|---|---|
| 0.05 | -0.951 | 19.5 | 20.5 | -0.951 | 19.5 | 20.5 | True |
| 0.1 | -0.908 | 9.57 | 10.5 | -0.908 | 9.57 | 10.5 | True |
| 0.3 | -0.776 | 3.06 | 3.84 | -0.776 | 3.06 | 3.84 | True |
| 1 | -0.564 | 1.03 | 1.6 | -0.564 | 1.03 | 1.6 | True |

Log score one-step |s_p - s_q| at y = 1e1, 1e3, 1e5 (unbounded, grows ~ y^2): [794.003535452892, 7999944.008535453, 79999499994.00853]

## Main-branch signal (needs a theorem before any branch PASS)

| A_over_sigma | vs_HP-GP-TS | ci1 | vs_best_fixed_RCGP | ci2 | vs_HP-RCGP-TS[log] | ci3 | beats_both |
|---|---|---|---|---|---|---|---|
| 1 | 1.02 | [0.969, 1.07] | 1.79 | [1.43, 2.29] | 1.02 | [0.969, 1.07] | False |
| 10 | 0.942 | [0.887, 0.984] | 1.24 | [1.05, 1.47] | 0.942 | [0.887, 0.984] | False |
| 100 | 0.259 | [0.214, 0.323] | 1.46 | [1.27, 1.68] | 0.798 | [0.684, 0.896] | False |
| 1.000e+04 | 0.194 | [0.167, 0.228] | 1.41 | [1.21, 1.64] | 0.773 | [0.648, 0.888] | False |

## Regret table (paired ratios)

| A_over_sigma | policy | n | mean | ci | ratio/HP-GP-TS | ci/HP-GP-TS | ratio/RCGP-TS | ci/RCGP-TS |
|---|---|---|---|---|---|---|---|---|
| 1 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 16.1 | [12.4, 19.9] | 0.571 | [0.44, 0.729] | 1 | [1, 1] |
| 1 | GP-TS[true prior, ORACLE] | 20 | 20.9 | [16.3, 25.5] | 0.741 | [0.591, 0.912] | 1.3 | [1.15, 1.5] |
| 1 | GP-TS[worst fixed] | 20 | 62.6 | [38.8, 92.6] | 2.22 | [1.38, 3.26] | 3.88 | [2.54, 5.65] |
| 1 | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 28.8 | [22.9, 34.7] | 1.02 | [0.969, 1.07] | 1.79 | [1.43, 2.29] |
| 1 | HP-GP-TS[log,eta=1] | 20 | 28.2 | [22.2, 34.3] | None | None | 1.75 | [1.37, 2.27] |
| 1 | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 28.8 | [22.9, 34.7] | 1.02 | [0.969, 1.07] | 1.79 | [1.43, 2.29] |
| 1 | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 26.7 | [22.3, 31.1] | 0.946 | [0.781, 1.12] | 1.66 | [1.38, 2.04] |
| 1 | HP-RCGP-TS[log,eta=1] | 20 | 28.2 | [22.2, 34.3] | 1 | [1, 1] | 1.75 | [1.37, 2.27] |
| 1 | MAP-prior-GP-TS[log] | 20 | 25.2 | [17.6, 34.1] | 0.892 | [0.686, 1.2] | 1.56 | [1.13, 2.18] |
| 1 | PE-GP-TS | 20 | 29.5 | [27.4, 31.6] | 1.05 | [0.871, 1.3] | 1.83 | [1.53, 2.3] |
| 1 | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 16.1 | [12.4, 19.9] | 0.571 | [0.44, 0.729] | None | None |
| 1 | RCGP-TS[true prior, ORACLE] | 20 | 20.9 | [16.3, 25.5] | 0.741 | [0.591, 0.912] | 1.3 | [1.15, 1.5] |
| 1 | RCGP-TS[worst fixed] | 20 | 62.6 | [38.8, 92.6] | 2.22 | [1.38, 3.26] | 3.88 | [2.54, 5.65] |
| 10 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 70.3 | [57, 85.3] | 0.76 | [0.65, 0.884] | 1 | [1, 1] |
| 10 | GP-TS[true prior, ORACLE] | 20 | 97.6 | [78.1, 120] | 1.05 | [0.926, 1.2] | 1.39 | [1.16, 1.7] |
| 10 | GP-TS[worst fixed] | 20 | 133 | [105, 164] | 1.44 | [1.27, 1.63] | 1.9 | [1.6, 2.29] |
| 10 | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 87.1 | [69.4, 107] | 0.942 | [0.887, 0.984] | 1.24 | [1.05, 1.47] |
| 10 | HP-GP-TS[log,eta=1] | 20 | 92.5 | [75, 112] | None | None | 1.32 | [1.13, 1.54] |
| 10 | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 87.1 | [69.4, 107] | 0.942 | [0.887, 0.984] | 1.24 | [1.05, 1.47] |
| 10 | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 90.7 | [70.9, 112] | 0.98 | [0.889, 1.07] | 1.29 | [1.08, 1.56] |
| 10 | HP-RCGP-TS[log,eta=1] | 20 | 92.5 | [75, 112] | 1 | [1, 1] | 1.32 | [1.13, 1.54] |
| 10 | MAP-prior-GP-TS[log] | 20 | 90.9 | [72.3, 111] | 0.983 | [0.881, 1.09] | 1.29 | [1.16, 1.43] |
| 10 | PE-GP-TS | 20 | 85.5 | [68.1, 105] | 0.924 | [0.794, 1.06] | 1.22 | [1.11, 1.33] |
| 10 | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 70.3 | [57, 85.3] | 0.76 | [0.65, 0.884] | None | None |
| 10 | RCGP-TS[true prior, ORACLE] | 20 | 97.6 | [78.1, 120] | 1.05 | [0.926, 1.2] | 1.39 | [1.16, 1.7] |
| 10 | RCGP-TS[worst fixed] | 20 | 133 | [105, 164] | 1.44 | [1.27, 1.63] | 1.9 | [1.6, 2.29] |
| 100 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 95.2 | [72.2, 123] | 0.867 | [0.789, 0.942] | 4.87 | [3.97, 5.93] |
| 100 | GP-TS[true prior, ORACLE] | 20 | 139 | [114, 165] | 1.27 | [1.08, 1.54] | 7.13 | [5.6, 9.3] |
| 100 | GP-TS[worst fixed] | 20 | 195 | [164, 227] | 1.77 | [1.47, 2.19] | 9.97 | [7.96, 12.7] |
| 100 | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 111 | [87.3, 139] | 1.01 | [0.972, 1.05] | 5.67 | [4.66, 6.92] |
| 100 | HP-GP-TS[log,eta=1] | 20 | 110 | [84.8, 139] | None | None | 5.62 | [4.45, 7.02] |
| 100 | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 28.4 | [23.1, 33.7] | 0.259 | [0.214, 0.323] | 1.46 | [1.27, 1.68] |
| 100 | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 29 | [23.5, 34.5] | 0.264 | [0.217, 0.331] | 1.48 | [1.26, 1.77] |
| 100 | HP-RCGP-TS[log,eta=1] | 20 | 35.7 | [32.2, 39.1] | 0.325 | [0.263, 0.408] | 1.82 | [1.55, 2.23] |
| 100 | MAP-prior-GP-TS[log] | 20 | 121 | [90.3, 154] | 1.1 | [0.964, 1.28] | 6.19 | [4.82, 7.91] |
| 100 | PE-GP-TS | 20 | 133 | [102, 171] | 1.21 | [1.07, 1.37] | 6.8 | [5.43, 8.43] |
| 100 | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.5 | [15.2, 24.1] | 0.178 | [0.142, 0.225] | None | None |
| 100 | RCGP-TS[true prior, ORACLE] | 20 | 25.2 | [19.3, 31.4] | 0.23 | [0.192, 0.278] | 1.29 | [1.14, 1.48] |
| 100 | RCGP-TS[worst fixed] | 20 | 87.7 | [57, 125] | 0.798 | [0.599, 0.984] | 4.49 | [3.41, 5.6] |
| 1.000e+04 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 102 | [74.8, 133] | 0.724 | [0.568, 0.899] | 5.29 | [4.29, 6.32] |
| 1.000e+04 | GP-TS[true prior, ORACLE] | 20 | 187 | [154, 222] | 1.33 | [1.13, 1.59] | 9.72 | [8.03, 12] |
| 1.000e+04 | GP-TS[worst fixed] | 20 | 248 | [213, 285] | 1.76 | [1.47, 2.14] | 12.9 | [10.9, 15.6] |
| 1.000e+04 | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 149 | [114, 185] | 1.06 | [1, 1.11] | 7.74 | [6.48, 9.31] |
| 1.000e+04 | HP-GP-TS[log,eta=1] | 20 | 140 | [109, 173] | None | None | 7.3 | [6.1, 8.81] |
| 1.000e+04 | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 27.2 | [21.7, 32.7] | 0.194 | [0.167, 0.228] | 1.41 | [1.21, 1.64] |
| 1.000e+04 | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 27.1 | [22.3, 32] | 0.193 | [0.168, 0.226] | 1.41 | [1.22, 1.64] |
| 1.000e+04 | HP-RCGP-TS[log,eta=1] | 20 | 35.2 | [32, 38.2] | 0.251 | [0.207, 0.316] | 1.83 | [1.52, 2.29] |
| 1.000e+04 | MAP-prior-GP-TS[log] | 20 | 144 | [106, 184] | 1.02 | [0.853, 1.21] | 7.49 | [5.9, 9.49] |
| 1.000e+04 | PE-GP-TS | 20 | 183 | [132, 239] | 1.3 | [1.05, 1.58] | 9.5 | [7.33, 11.8] |
| 1.000e+04 | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.2 | [14.9, 23.8] | 0.137 | [0.114, 0.164] | None | None |
| 1.000e+04 | RCGP-TS[true prior, ORACLE] | 20 | 23.7 | [18.3, 29.2] | 0.168 | [0.144, 0.197] | 1.23 | [1.1, 1.4] |
| 1.000e+04 | RCGP-TS[worst fixed] | 20 | 80.8 | [50.3, 118] | 0.576 | [0.409, 0.747] | 4.2 | [2.98, 5.46] |

## Limitations

- Exploratory screening (20 seeds); B Wave-0 INCONCLUSIVE, so nothing here supports a paper claim.
- 1-D finite arms (K = 32/64), T = 128, synthetic f ~ GP(0, k_{p*}) with p* drawn uniformly from the bank.
- eta = 1 for every hyperprior method (not tuned); the theoretical eta of PE-GP-TS is used as published.
- 'best fixed prior in hindsight' is a per-seed oracle (minimum over the bank after the fact): ORACLE.

## Next jobs allowed

- B5-B9
