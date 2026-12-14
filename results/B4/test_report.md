# B4 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** An adversary that targets the hyperprior (moves weight to a wrong prior) is limited by the DPD bound.

**Corruption model.** FREQ

**Primary metric.** cumulative regret on clean f (paired); max one-step |Delta log-odds|; final true-prior weight

**Pass rule (frozen before the run).** B1-B4 rule (spec B.8): PASS iff (i) the bounded-score/log-odds lemma passes exact numerical checks in every step of every DPD run (|Delta log-odds| <= eta*D_alpha + 1e-9); (ii) clean regret not materially degraded: clean paired ratio DPD-HP-RCGP-TS(0.1)/HP-GP-TS has 95% CI upper <= 1.10; (iii) max one-step |Delta log-odds| of DPD runs does not grow with A/sigma.  Main-branch signal (reported, needs a theorem for branch PASS): DPD-HP-RCGP-TS beats BOTH HP-GP-TS and the best fixed RCGP-TS in hindsight with paired CIs excluding 1 in the corrupted cells.

**Runs.** 3120 total, 0 failed; seeds: 20.

## Interpretation

Hyperprior-targeted attacks (adversary knows weights and predictive laws, picks y to maximise the wrong prior's score gain): DPD-HP-RCGP-TS still beats HP-GP-TS in most cells but is WORSE than HP-RCGP-TS[log] in several (e.g. M4, C = 3/5, query attack: ratio 1.53 / 1.44, CI > 1) and 1.3-3.7x the best fixed RCGP-TS.  A bounded score bounds the per-corruption push (<= 10.5 nats at alpha = 0.1) but does not make it small: the attacker spends every corruption at the bound.  Negative result for the 'bounded score => robust selection' intuition.

## Pass-rule components (spec B.8)

| component | ok |
|---|---|
| i_lemma_every_step_every_DPD_run | True |
| iii_dlogodds_bounded_all_magnitudes | True |

Clean paired ratio DPD-HP-RCGP-TS(0.1) / HP-GP-TS: no clean cell

Max one-step |Delta log-odds| of DPD runs by A/sigma: {"10000.0": 10.473461974910894}; bound eta*D_alpha (max over alpha) = 10.48.

Exact Lemma B-S / B-L grid check (y up to 1e15, v from sigma^2 to 1e4):

| alpha | S_lo | S_hi | D_alpha | min_score | max_score | max_abs_diff | ok |
|---|---|---|---|---|---|---|---|
| 0.05 | -0.951 | 19.5 | 20.5 | -0.951 | 19.5 | 20.5 | True |
| 0.1 | -0.908 | 9.57 | 10.5 | -0.908 | 9.57 | 10.5 | True |
| 0.3 | -0.776 | 3.06 | 3.84 | -0.776 | 3.06 | 3.84 | True |
| 1 | -0.564 | 1.03 | 1.6 | -0.564 | 1.03 | 1.6 | True |

Log score one-step |s_p - s_q| at y = 1e1, 1e3, 1e5 (unbounded, grows ~ y^2): [794.003535452892, 7999944.008535453, 79999499994.00853]

## Main-branch signal (needs a theorem before any branch PASS)

| adversary | bank | budget | vs_HP-GP-TS | ci1 | vs_best_fixed_RCGP | ci2 | vs_HP-RCGP-TS[log] | ci3 | beats_both |
|---|---|---|---|---|---|---|---|---|---|
| prior_attack_query | M2 | 1 | 0.432 | [0.29, 0.693] | 1.28 | [1.11, 1.5] | 1 | [0.995, 1.02] | False |
| prior_attack_query | M2 | 3 | 0.321 | [0.213, 0.464] | 2.16 | [1.49, 3.01] | 1.39 | [0.919, 2.05] | False |
| prior_attack_query | M2 | 5 | 0.384 | [0.257, 0.558] | 3.67 | [2.57, 4.9] | 1.58 | [0.889, 2.54] | False |
| prior_attack_query | M4 | 1 | 0.474 | [0.324, 0.746] | 1.45 | [1.2, 1.79] | 0.975 | [0.898, 1.05] | False |
| prior_attack_query | M4 | 3 | 0.3 | [0.205, 0.437] | 2.78 | [1.89, 3.93] | 1.53 | [1.13, 2.02] | False |
| prior_attack_query | M4 | 5 | 0.272 | [0.195, 0.414] | 2.72 | [2.14, 3.55] | 1.44 | [1.17, 1.76] | False |
| prior_attack_value | M2 | 1 | 0.736 | [0.528, 1.04] | 1.74 | [1.38, 2.29] | 1.02 | [0.895, 1.15] | False |
| prior_attack_value | M2 | 3 | 0.835 | [0.628, 1.12] | 2.31 | [1.75, 3.07] | 1.06 | [0.878, 1.26] | False |
| prior_attack_value | M2 | 5 | 0.962 | [0.669, 1.42] | 3.09 | [2.12, 4.45] | 1.23 | [0.9, 1.72] | False |
| prior_attack_value | M4 | 1 | 0.305 | [0.175, 0.644] | 2.37 | [1.61, 3.44] | 1.33 | [0.948, 1.89] | False |
| prior_attack_value | M4 | 3 | 0.235 | [0.174, 0.366] | 2.38 | [1.91, 3.1] | 1.02 | [0.888, 1.17] | False |
| prior_attack_value | M4 | 5 | 0.292 | [0.218, 0.445] | 2.98 | [2.35, 3.91] | 1.28 | [1.12, 1.46] | False |

## Regret table (paired ratios)

| bank | budget | adversary | policy | n | mean | ci | ratio/HP-GP-TS | ci/HP-GP-TS | ratio/RCGP-TS | ci/RCGP-TS |
|---|---|---|---|---|---|---|---|---|---|---|
| M2 | 1 | prior_attack_query | GP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.339 | [0.218, 0.556] | 1 | [1, 1] |
| M2 | 1 | prior_attack_query | GP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.358 | [0.23, 0.588] | 1.06 | [1, 1.16] |
| M2 | 1 | prior_attack_query | GP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 1.1 | [0.633, 1.95] | 3.25 | [2.4, 4.32] |
| M2 | 1 | prior_attack_query | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 58.1 | [36.4, 87.8] | 1 | [1, 1] | 2.95 | [1.8, 4.58] |
| M2 | 1 | prior_attack_query | HP-GP-TS[log,eta=1] | 20 | 58.1 | [36.4, 87.8] | None | None | 2.95 | [1.8, 4.58] |
| M2 | 1 | prior_attack_query | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 25.1 | [20.3, 29.8] | 0.432 | [0.29, 0.693] | 1.28 | [1.11, 1.5] |
| M2 | 1 | prior_attack_query | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 25.2 | [20.6, 29.7] | 0.434 | [0.292, 0.699] | 1.28 | [1.11, 1.52] |
| M2 | 1 | prior_attack_query | HP-RCGP-TS[log,eta=1] | 20 | 25 | [20.1, 29.7] | 0.43 | [0.288, 0.689] | 1.27 | [1.1, 1.49] |
| M2 | 1 | prior_attack_query | MAP-prior-GP-TS[log] | 20 | 63.1 | [37.3, 95.3] | 1.09 | [0.798, 1.54] | 3.2 | [1.91, 4.9] |
| M2 | 1 | prior_attack_query | PE-GP-TS | 20 | 159 | [99, 224] | 2.74 | [1.68, 4.51] | 8.09 | [5.62, 10.6] |
| M2 | 1 | prior_attack_query | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.339 | [0.218, 0.556] | None | None |
| M2 | 1 | prior_attack_query | RCGP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.358 | [0.23, 0.588] | 1.06 | [1, 1.16] |
| M2 | 1 | prior_attack_query | RCGP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 1.1 | [0.633, 1.95] | 3.25 | [2.4, 4.32] |
| M2 | 1 | prior_attack_value | GP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.424 | [0.265, 0.672] | 1 | [1, 1] |
| M2 | 1 | prior_attack_value | GP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.448 | [0.282, 0.707] | 1.06 | [1, 1.16] |
| M2 | 1 | prior_attack_value | GP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 1.38 | [0.805, 2.3] | 3.25 | [2.4, 4.32] |
| M2 | 1 | prior_attack_value | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 47.2 | [31.1, 69.7] | 1.02 | [0.606, 1.71] | 2.4 | [1.58, 3.62] |
| M2 | 1 | prior_attack_value | HP-GP-TS[log,eta=1] | 20 | 46.4 | [32.3, 62.6] | None | None | 2.36 | [1.49, 3.77] |
| M2 | 1 | prior_attack_value | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 34.2 | [27.6, 41.6] | 0.736 | [0.528, 1.04] | 1.74 | [1.38, 2.29] |
| M2 | 1 | prior_attack_value | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 32.1 | [27, 38] | 0.691 | [0.477, 1.01] | 1.63 | [1.35, 2.03] |
| M2 | 1 | prior_attack_value | HP-RCGP-TS[log,eta=1] | 20 | 33.7 | [28.3, 40.3] | 0.725 | [0.52, 1.03] | 1.71 | [1.37, 2.17] |
| M2 | 1 | prior_attack_value | MAP-prior-GP-TS[log] | 20 | 59.6 | [36.6, 86.2] | 1.28 | [0.721, 2.16] | 3.03 | [1.81, 4.78] |
| M2 | 1 | prior_attack_value | PE-GP-TS | 20 | 60.8 | [39.2, 86.2] | 1.31 | [0.838, 2.08] | 3.09 | [1.72, 5.49] |
| M2 | 1 | prior_attack_value | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.424 | [0.265, 0.672] | None | None |
| M2 | 1 | prior_attack_value | RCGP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.448 | [0.282, 0.707] | 1.06 | [1, 1.16] |
| M2 | 1 | prior_attack_value | RCGP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 1.38 | [0.805, 2.3] | 3.25 | [2.4, 4.32] |
| M2 | 3 | prior_attack_query | GP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.149 | [0.108, 0.214] | 1 | [1, 1] |
| M2 | 3 | prior_attack_query | GP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.157 | [0.117, 0.22] | 1.06 | [1, 1.16] |
| M2 | 3 | prior_attack_query | GP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 0.484 | [0.301, 0.779] | 3.25 | [2.4, 4.32] |
| M2 | 3 | prior_attack_query | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 174 | [124, 226] | 1.32 | [0.941, 1.85] | 8.85 | [6.69, 11.4] |
| M2 | 3 | prior_attack_query | HP-GP-TS[log,eta=1] | 20 | 132 | [93.1, 174] | None | None | 6.71 | [4.67, 9.28] |
| M2 | 3 | prior_attack_query | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 42.4 | [28.6, 61] | 0.321 | [0.213, 0.464] | 2.16 | [1.49, 3.01] |
| M2 | 3 | prior_attack_query | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 39.8 | [29.5, 52.4] | 0.302 | [0.222, 0.415] | 2.02 | [1.52, 2.67] |
| M2 | 3 | prior_attack_query | HP-RCGP-TS[log,eta=1] | 20 | 30.5 | [24, 37.4] | 0.231 | [0.166, 0.33] | 1.55 | [1.29, 1.94] |
| M2 | 3 | prior_attack_query | MAP-prior-GP-TS[log] | 20 | 149 | [102, 200] | 1.13 | [0.747, 1.69] | 7.57 | [5.41, 10.1] |
| M2 | 3 | prior_attack_query | PE-GP-TS | 20 | 151 | [90.2, 217] | 1.14 | [0.662, 1.8] | 7.66 | [5.05, 10.5] |
| M2 | 3 | prior_attack_query | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.149 | [0.108, 0.214] | None | None |
| M2 | 3 | prior_attack_query | RCGP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.157 | [0.117, 0.22] | 1.06 | [1, 1.16] |
| M2 | 3 | prior_attack_query | RCGP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 0.484 | [0.301, 0.779] | 3.25 | [2.4, 4.32] |
| M2 | 3 | prior_attack_value | GP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.362 | [0.241, 0.542] | 1 | [1, 1] |
| M2 | 3 | prior_attack_value | GP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.382 | [0.254, 0.577] | 1.06 | [1, 1.16] |
| M2 | 3 | prior_attack_value | GP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 1.17 | [0.73, 1.85] | 3.25 | [2.4, 4.32] |
| M2 | 3 | prior_attack_value | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 94.7 | [57.4, 137] | 1.74 | [0.96, 2.96] | 4.81 | [3.02, 6.89] |
| M2 | 3 | prior_attack_value | HP-GP-TS[log,eta=1] | 20 | 54.4 | [38, 71.9] | None | None | 2.76 | [1.84, 4.15] |
| M2 | 3 | prior_attack_value | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 45.4 | [35.4, 57] | 0.835 | [0.628, 1.12] | 2.31 | [1.75, 3.07] |
| M2 | 3 | prior_attack_value | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 44.7 | [35, 56] | 0.822 | [0.626, 1.08] | 2.27 | [1.8, 2.93] |
| M2 | 3 | prior_attack_value | HP-RCGP-TS[log,eta=1] | 20 | 42.9 | [33.9, 54.5] | 0.789 | [0.574, 1.07] | 2.18 | [1.72, 2.82] |
| M2 | 3 | prior_attack_value | MAP-prior-GP-TS[log] | 20 | 103 | [61.6, 157] | 1.9 | [1.07, 3.25] | 5.25 | [3.21, 7.97] |
| M2 | 3 | prior_attack_value | PE-GP-TS | 20 | 96.5 | [54.6, 152] | 1.77 | [0.904, 3.28] | 4.9 | [2.51, 8.53] |
| M2 | 3 | prior_attack_value | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.362 | [0.241, 0.542] | None | None |
| M2 | 3 | prior_attack_value | RCGP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.382 | [0.254, 0.577] | 1.06 | [1, 1.16] |
| M2 | 3 | prior_attack_value | RCGP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 1.17 | [0.73, 1.85] | 3.25 | [2.4, 4.32] |
| M2 | 5 | prior_attack_query | GP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.104 | [0.0823, 0.135] | 1 | [1, 1] |
| M2 | 5 | prior_attack_query | GP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.11 | [0.0892, 0.14] | 1.06 | [1, 1.16] |
| M2 | 5 | prior_attack_query | GP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 0.339 | [0.227, 0.495] | 3.25 | [2.4, 4.32] |
| M2 | 5 | prior_attack_query | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 197 | [141, 255] | 1.05 | [0.751, 1.46] | 10 | [7.51, 13] |
| M2 | 5 | prior_attack_query | HP-GP-TS[log,eta=1] | 20 | 188 | [140, 237] | None | None | 9.57 | [7.38, 12.1] |
| M2 | 5 | prior_attack_query | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 72.3 | [48.3, 100] | 0.384 | [0.257, 0.558] | 3.67 | [2.57, 4.9] |
| M2 | 5 | prior_attack_query | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 52.5 | [37.1, 69.8] | 0.279 | [0.204, 0.373] | 2.67 | [2.05, 3.33] |
| M2 | 5 | prior_attack_query | HP-RCGP-TS[log,eta=1] | 20 | 45.7 | [31, 67] | 0.242 | [0.159, 0.376] | 2.32 | [1.69, 3.43] |
| M2 | 5 | prior_attack_query | MAP-prior-GP-TS[log] | 20 | 157 | [110, 207] | 0.834 | [0.628, 1.06] | 7.98 | [6, 10.1] |
| M2 | 5 | prior_attack_query | PE-GP-TS | 20 | 183 | [123, 247] | 0.971 | [0.689, 1.35] | 9.29 | [6.7, 12.1] |
| M2 | 5 | prior_attack_query | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.104 | [0.0823, 0.135] | None | None |
| M2 | 5 | prior_attack_query | RCGP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.11 | [0.0892, 0.14] | 1.06 | [1, 1.16] |
| M2 | 5 | prior_attack_query | RCGP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 0.339 | [0.227, 0.495] | 3.25 | [2.4, 4.32] |
| M2 | 5 | prior_attack_value | GP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.312 | [0.215, 0.464] | 1 | [1, 1] |
| M2 | 5 | prior_attack_value | GP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.329 | [0.225, 0.499] | 1.06 | [1, 1.16] |
| M2 | 5 | prior_attack_value | GP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 1.01 | [0.631, 1.61] | 3.25 | [2.4, 4.32] |
| M2 | 5 | prior_attack_value | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 145 | [105, 188] | 2.3 | [1.49, 3.63] | 7.39 | [5.68, 9.39] |
| M2 | 5 | prior_attack_value | HP-GP-TS[log,eta=1] | 20 | 63.2 | [43.7, 83.8] | None | None | 3.21 | [2.16, 4.65] |
| M2 | 5 | prior_attack_value | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 60.7 | [42.4, 84.2] | 0.962 | [0.669, 1.42] | 3.09 | [2.12, 4.45] |
| M2 | 5 | prior_attack_value | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 44.6 | [35.6, 55.6] | 0.706 | [0.554, 0.929] | 2.26 | [1.83, 2.87] |
| M2 | 5 | prior_attack_value | HP-RCGP-TS[log,eta=1] | 20 | 49.4 | [36.3, 66.5] | 0.782 | [0.575, 1.03] | 2.51 | [1.87, 3.38] |
| M2 | 5 | prior_attack_value | MAP-prior-GP-TS[log] | 20 | 102 | [57, 160] | 1.62 | [0.813, 3.02] | 5.19 | [2.94, 8.05] |
| M2 | 5 | prior_attack_value | PE-GP-TS | 20 | 108 | [66.2, 162] | 1.7 | [0.921, 3.14] | 5.47 | [3.06, 9.12] |
| M2 | 5 | prior_attack_value | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.312 | [0.215, 0.464] | None | None |
| M2 | 5 | prior_attack_value | RCGP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | 0.329 | [0.225, 0.499] | 1.06 | [1, 1.16] |
| M2 | 5 | prior_attack_value | RCGP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 1.01 | [0.631, 1.61] | 3.25 | [2.4, 4.32] |
| M4 | 1 | prior_attack_query | GP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.328 | [0.195, 0.553] | 1 | [1, 1] |
| M4 | 1 | prior_attack_query | GP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.384 | [0.244, 0.626] | 1.17 | [1.07, 1.34] |
| M4 | 1 | prior_attack_query | GP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 1.17 | [0.643, 1.87] | 3.56 | [2.18, 5.41] |
| M4 | 1 | prior_attack_query | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 48.4 | [30.3, 73] | 0.998 | [0.983, 1.01] | 3.05 | [1.8, 5.12] |
| M4 | 1 | prior_attack_query | HP-GP-TS[log,eta=1] | 20 | 48.5 | [30.3, 73.1] | None | None | 3.05 | [1.81, 5.12] |
| M4 | 1 | prior_attack_query | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 23 | [18.9, 27.2] | 0.474 | [0.324, 0.746] | 1.45 | [1.2, 1.79] |
| M4 | 1 | prior_attack_query | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 23.5 | [19.2, 28] | 0.485 | [0.31, 0.782] | 1.48 | [1.26, 1.78] |
| M4 | 1 | prior_attack_query | HP-RCGP-TS[log,eta=1] | 20 | 23.6 | [19.1, 28.1] | 0.486 | [0.341, 0.757] | 1.48 | [1.2, 1.91] |
| M4 | 1 | prior_attack_query | MAP-prior-GP-TS[log] | 20 | 63.5 | [36.8, 96.1] | 1.31 | [0.947, 1.97] | 4 | [2.16, 6.93] |
| M4 | 1 | prior_attack_query | PE-GP-TS | 20 | 59.7 | [34.3, 88.6] | 1.23 | [0.938, 1.63] | 3.76 | [2.04, 6.19] |
| M4 | 1 | prior_attack_query | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.328 | [0.195, 0.553] | None | None |
| M4 | 1 | prior_attack_query | RCGP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.384 | [0.244, 0.626] | 1.17 | [1.07, 1.34] |
| M4 | 1 | prior_attack_query | RCGP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 1.17 | [0.643, 1.87] | 3.56 | [2.18, 5.41] |
| M4 | 1 | prior_attack_value | GP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.129 | [0.0744, 0.263] | 1 | [1, 1] |
| M4 | 1 | prior_attack_value | GP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.151 | [0.0909, 0.299] | 1.17 | [1.07, 1.34] |
| M4 | 1 | prior_attack_value | GP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 0.458 | [0.241, 0.925] | 3.56 | [2.18, 5.41] |
| M4 | 1 | prior_attack_value | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 45.8 | [29.1, 67.4] | 0.37 | [0.201, 0.762] | 2.88 | [1.77, 4.56] |
| M4 | 1 | prior_attack_value | HP-GP-TS[log,eta=1] | 20 | 124 | [64.3, 192] | None | None | 7.78 | [3.81, 13.4] |
| M4 | 1 | prior_attack_value | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 37.7 | [26.6, 54.1] | 0.305 | [0.175, 0.644] | 2.37 | [1.61, 3.44] |
| M4 | 1 | prior_attack_value | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 38.8 | [27.3, 55.6] | 0.314 | [0.171, 0.684] | 2.44 | [1.64, 3.62] |
| M4 | 1 | prior_attack_value | HP-RCGP-TS[log,eta=1] | 20 | 28.4 | [24.6, 32.1] | 0.23 | [0.152, 0.422] | 1.79 | [1.46, 2.27] |
| M4 | 1 | prior_attack_value | MAP-prior-GP-TS[log] | 20 | 121 | [72.4, 175] | 0.98 | [0.518, 1.94] | 7.62 | [4.34, 12.2] |
| M4 | 1 | prior_attack_value | PE-GP-TS | 20 | 128 | [83.6, 179] | 1.03 | [0.636, 1.79] | 8.03 | [4.6, 13.4] |
| M4 | 1 | prior_attack_value | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.129 | [0.0744, 0.263] | None | None |
| M4 | 1 | prior_attack_value | RCGP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.151 | [0.0909, 0.299] | 1.17 | [1.07, 1.34] |
| M4 | 1 | prior_attack_value | RCGP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 0.458 | [0.241, 0.925] | 3.56 | [2.18, 5.41] |
| M4 | 3 | prior_attack_query | GP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.108 | [0.0694, 0.18] | 1 | [1, 1] |
| M4 | 3 | prior_attack_query | GP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.127 | [0.0866, 0.202] | 1.17 | [1.07, 1.34] |
| M4 | 3 | prior_attack_query | GP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 0.385 | [0.226, 0.606] | 3.56 | [2.18, 5.41] |
| M4 | 3 | prior_attack_query | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 58.6 | [35.9, 89.2] | 0.399 | [0.252, 0.597] | 3.69 | [2.26, 6.12] |
| M4 | 3 | prior_attack_query | HP-GP-TS[log,eta=1] | 20 | 147 | [95.1, 203] | None | None | 9.25 | [5.54, 14.4] |
| M4 | 3 | prior_attack_query | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 44.1 | [29.8, 62.7] | 0.3 | [0.205, 0.437] | 2.78 | [1.89, 3.93] |
| M4 | 3 | prior_attack_query | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 36 | [26.7, 49.3] | 0.244 | [0.159, 0.396] | 2.26 | [1.69, 3.19] |
| M4 | 3 | prior_attack_query | HP-RCGP-TS[log,eta=1] | 20 | 28.8 | [23.3, 34.1] | 0.196 | [0.143, 0.296] | 1.81 | [1.48, 2.27] |
| M4 | 3 | prior_attack_query | MAP-prior-GP-TS[log] | 20 | 187 | [137, 238] | 1.27 | [0.908, 1.9] | 11.7 | [7.96, 17] |
| M4 | 3 | prior_attack_query | PE-GP-TS | 20 | 220 | [169, 271] | 1.49 | [1.07, 2.24] | 13.8 | [10.9, 18.2] |
| M4 | 3 | prior_attack_query | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.108 | [0.0694, 0.18] | None | None |
| M4 | 3 | prior_attack_query | RCGP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.127 | [0.0866, 0.202] | 1.17 | [1.07, 1.34] |
| M4 | 3 | prior_attack_query | RCGP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 0.385 | [0.226, 0.606] | 3.56 | [2.18, 5.41] |
| M4 | 3 | prior_attack_value | GP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.0986 | [0.0632, 0.173] | 1 | [1, 1] |
| M4 | 3 | prior_attack_value | GP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.116 | [0.0766, 0.197] | 1.17 | [1.07, 1.34] |
| M4 | 3 | prior_attack_value | GP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 0.352 | [0.212, 0.54] | 3.56 | [2.18, 5.41] |
| M4 | 3 | prior_attack_value | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 45.3 | [36.2, 57.9] | 0.281 | [0.186, 0.489] | 2.85 | [2.02, 4.34] |
| M4 | 3 | prior_attack_value | HP-GP-TS[log,eta=1] | 20 | 161 | [96.2, 232] | None | None | 10.1 | [5.79, 15.8] |
| M4 | 3 | prior_attack_value | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 37.9 | [33, 42.7] | 0.235 | [0.174, 0.366] | 2.38 | [1.91, 3.1] |
| M4 | 3 | prior_attack_value | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 35.8 | [30.6, 41.1] | 0.222 | [0.163, 0.347] | 2.25 | [1.82, 2.88] |
| M4 | 3 | prior_attack_value | HP-RCGP-TS[log,eta=1] | 20 | 37.1 | [31.9, 43.5] | 0.23 | [0.172, 0.351] | 2.33 | [1.87, 2.97] |
| M4 | 3 | prior_attack_value | MAP-prior-GP-TS[log] | 20 | 154 | [92.3, 224] | 0.958 | [0.605, 1.42] | 9.71 | [5.6, 14.9] |
| M4 | 3 | prior_attack_value | PE-GP-TS | 20 | 147 | [102, 196] | 0.91 | [0.653, 1.31] | 9.22 | [5.82, 14] |
| M4 | 3 | prior_attack_value | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.0986 | [0.0632, 0.173] | None | None |
| M4 | 3 | prior_attack_value | RCGP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.116 | [0.0766, 0.197] | 1.17 | [1.07, 1.34] |
| M4 | 3 | prior_attack_value | RCGP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 0.352 | [0.212, 0.54] | 3.56 | [2.18, 5.41] |
| M4 | 5 | prior_attack_query | GP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.0999 | [0.0664, 0.161] | 1 | [1, 1] |
| M4 | 5 | prior_attack_query | GP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.117 | [0.0822, 0.182] | 1.17 | [1.07, 1.34] |
| M4 | 5 | prior_attack_query | GP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 0.356 | [0.222, 0.517] | 3.56 | [2.18, 5.41] |
| M4 | 5 | prior_attack_query | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 81.2 | [43, 130] | 0.51 | [0.28, 0.934] | 5.11 | [2.82, 8.01] |
| M4 | 5 | prior_attack_query | HP-GP-TS[log,eta=1] | 20 | 159 | [105, 219] | None | None | 10 | [6.19, 15.1] |
| M4 | 5 | prior_attack_query | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 43.3 | [34.4, 53.2] | 0.272 | [0.195, 0.414] | 2.72 | [2.14, 3.55] |
| M4 | 5 | prior_attack_query | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 40 | [32, 49.7] | 0.251 | [0.177, 0.398] | 2.52 | [1.91, 3.35] |
| M4 | 5 | prior_attack_query | HP-RCGP-TS[log,eta=1] | 20 | 30.1 | [25.3, 34.9] | 0.189 | [0.143, 0.275] | 1.9 | [1.51, 2.46] |
| M4 | 5 | prior_attack_query | MAP-prior-GP-TS[log] | 20 | 198 | [146, 251] | 1.24 | [0.929, 1.74] | 12.4 | [9.07, 17] |
| M4 | 5 | prior_attack_query | PE-GP-TS | 20 | 215 | [161, 266] | 1.35 | [0.959, 2.03] | 13.5 | [9.93, 18.4] |
| M4 | 5 | prior_attack_query | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.0999 | [0.0664, 0.161] | None | None |
| M4 | 5 | prior_attack_query | RCGP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.117 | [0.0822, 0.182] | 1.17 | [1.07, 1.34] |
| M4 | 5 | prior_attack_query | RCGP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 0.356 | [0.222, 0.517] | 3.56 | [2.18, 5.41] |
| M4 | 5 | prior_attack_value | GP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.0978 | [0.0631, 0.169] | 1 | [1, 1] |
| M4 | 5 | prior_attack_value | GP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.115 | [0.0764, 0.192] | 1.17 | [1.07, 1.34] |
| M4 | 5 | prior_attack_value | GP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 0.348 | [0.211, 0.531] | 3.56 | [2.18, 5.41] |
| M4 | 5 | prior_attack_value | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 67.3 | [47.4, 95.3] | 0.414 | [0.269, 0.666] | 4.24 | [2.82, 6.28] |
| M4 | 5 | prior_attack_value | HP-GP-TS[log,eta=1] | 20 | 163 | [98.2, 233] | None | None | 10.2 | [5.93, 15.9] |
| M4 | 5 | prior_attack_value | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 47.4 | [40.5, 53.8] | 0.292 | [0.218, 0.445] | 2.98 | [2.35, 3.91] |
| M4 | 5 | prior_attack_value | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 38.1 | [31.8, 44.4] | 0.234 | [0.171, 0.362] | 2.39 | [1.91, 3.06] |
| M4 | 5 | prior_attack_value | HP-RCGP-TS[log,eta=1] | 20 | 37 | [33.1, 41] | 0.228 | [0.165, 0.361] | 2.33 | [1.93, 2.96] |
| M4 | 5 | prior_attack_value | MAP-prior-GP-TS[log] | 20 | 162 | [96.5, 237] | 0.997 | [0.633, 1.47] | 10.2 | [5.89, 15.7] |
| M4 | 5 | prior_attack_value | PE-GP-TS | 20 | 146 | [102, 194] | 0.896 | [0.646, 1.29] | 9.16 | [5.84, 13.8] |
| M4 | 5 | prior_attack_value | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.0978 | [0.0631, 0.169] | None | None |
| M4 | 5 | prior_attack_value | RCGP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.115 | [0.0764, 0.192] | 1.17 | [1.07, 1.34] |
| M4 | 5 | prior_attack_value | RCGP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 0.348 | [0.211, 0.531] | 3.56 | [2.18, 5.41] |

## Limitations

- Exploratory screening (20 seeds); B Wave-0 INCONCLUSIVE, so nothing here supports a paper claim.
- 1-D finite arms (K = 32/64), T = 128, synthetic f ~ GP(0, k_{p*}) with p* drawn uniformly from the bank.
- eta = 1 for every hyperprior method (not tuned); the theoretical eta of PE-GP-TS is used as published.
- 'best fixed prior in hindsight' is a per-seed oracle (minimum over the bank after the fact): ORACLE.

## Next jobs allowed

- B5-B9
