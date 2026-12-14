# B1 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** Two-prior DPD-HP-RCGP-TS keeps weights stable and clean regret under corruption.

**Corruption model.** FREQ/CLEAN

**Primary metric.** cumulative regret on clean f (paired); max one-step |Delta log-odds|; final true-prior weight

**Pass rule (frozen before the run).** B1-B4 rule (spec B.8): PASS iff (i) the bounded-score/log-odds lemma passes exact numerical checks in every step of every DPD run (|Delta log-odds| <= eta*D_alpha + 1e-9); (ii) clean regret not materially degraded: clean paired ratio DPD-HP-RCGP-TS(0.1)/HP-GP-TS has 95% CI upper <= 1.10; (iii) max one-step |Delta log-odds| of DPD runs does not grow with A/sigma.  Main-branch signal (reported, needs a theorem for branch PASS): DPD-HP-RCGP-TS beats BOTH HP-GP-TS and the best fixed RCGP-TS in hindsight with paired CIs excluding 1 in the corrupted cells.

**Runs.** 0 total, 0 failed; seeds: 20.

## Pass-rule components (spec B.8)

| component | ok |
|---|---|
| i_lemma_every_step_every_DPD_run | True |
| iii_dlogodds_bounded_all_magnitudes | True |
| ii_clean_ratio_DPD_vs_HP-GP-TS_ci_upper_le_1.10 | True |

Clean paired ratio DPD-HP-RCGP-TS(0.1) / HP-GP-TS: {"n": 20, "mean_a": 22.044928492633105, "mean_b": 21.23702462203239, "median_a": 17.260049993883726, "median_b": 16.283335231750222, "mean_diff": 0.8079038706007138, "diff_ci": [-0.08632582803927961, 1.7967206069306942], "median_diff": 0.23128185276557467, "ratio_of_means": 1.0380422344927995, "ratio_ci": [0.9961999448567387, 1.0947796967839194], "win_rate": 0.275, "wilcoxon_p": 0.04153149119305514}

Max one-step |Delta log-odds| of DPD runs by A/sigma: {"100.0": 10.26971366688672}; bound eta*D_alpha (max over alpha) = 10.48.

Exact Lemma B-S / B-L grid check (y up to 1e15, v from sigma^2 to 1e4):

| alpha | S_lo | S_hi | D_alpha | min_score | max_score | max_abs_diff | ok |
|---|---|---|---|---|---|---|---|
| 0.05 | -0.951 | 19.5 | 20.5 | -0.951 | 19.5 | 20.5 | True |
| 0.1 | -0.908 | 9.57 | 10.5 | -0.908 | 9.57 | 10.5 | True |
| 0.3 | -0.776 | 3.06 | 3.84 | -0.776 | 3.06 | 3.84 | True |
| 1 | -0.564 | 1.03 | 1.6 | -0.564 | 1.03 | 1.6 | True |

Log score one-step |s_p - s_q| at y = 1e1, 1e3, 1e5 (unbounded, grows ~ y^2): [794.003535452892, 7999944.008535453, 79999499994.00853]

## Main-branch signal (needs a theorem before any branch PASS)

| budget | vs_HP-GP-TS | ci1 | vs_best_fixed_RCGP | ci2 | vs_HP-RCGP-TS[log] | ci3 | beats_both |
|---|---|---|---|---|---|---|---|
| 1 | 0.207 | [0.151, 0.294] | 1.32 | [1.11, 1.6] | 0.758 | [0.641, 0.868] | False |
| 3 | 0.182 | [0.142, 0.234] | 1.11 | [0.981, 1.27] | 0.732 | [0.626, 0.829] | False |

## Regret table (paired ratios)

| budget | adversary | policy | n | mean | ci | ratio/HP-GP-TS | ci/HP-GP-TS | ratio/RCGP-TS | ci/RCGP-TS |
|---|---|---|---|---|---|---|---|---|---|
| 0 | clean | GP-TS[best fixed in hindsight, ORACLE] | 20 | 13 | [11.1, 15] | 0.611 | [0.512, 0.741] | 1 | [1, 1] |
| 0 | clean | GP-TS[true prior, ORACLE] | 20 | 16.7 | [12.9, 21] | 0.789 | [0.635, 0.938] | 1.29 | [1.09, 1.51] |
| 0 | clean | GP-TS[worst fixed] | 20 | 38.8 | [27.2, 59.6] | 1.83 | [1.31, 2.46] | 2.99 | [2.07, 4.5] |
| 0 | clean | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 22 | [17.2, 28] | 1.04 | [0.996, 1.09] | 1.7 | [1.42, 2.01] |
| 0 | clean | HP-GP-TS[log,eta=1] | 20 | 21.2 | [16.3, 27.3] | None | None | 1.64 | [1.35, 1.95] |
| 0 | clean | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 22 | [17.2, 28] | 1.04 | [0.996, 1.09] | 1.7 | [1.42, 2.01] |
| 0 | clean | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 22.3 | [17.5, 28.3] | 1.05 | [1, 1.12] | 1.72 | [1.44, 2.04] |
| 0 | clean | HP-RCGP-TS[log,eta=1] | 20 | 21.2 | [16.3, 27.3] | 1 | [1, 1] | 1.64 | [1.35, 1.95] |
| 0 | clean | MAP-prior-GP-TS[log] | 20 | 16.6 | [13.1, 20.4] | 0.781 | [0.696, 0.874] | 1.28 | [1.08, 1.48] |
| 0 | clean | PE-GP-TS | 20 | 27.4 | [25.3, 29.8] | 1.29 | [0.999, 1.66] | 2.11 | [1.83, 2.43] |
| 0 | clean | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 13 | [11.1, 15] | 0.611 | [0.512, 0.741] | None | None |
| 0 | clean | RCGP-TS[true prior, ORACLE] | 20 | 16.7 | [12.9, 21] | 0.789 | [0.635, 0.938] | 1.29 | [1.09, 1.51] |
| 0 | clean | RCGP-TS[worst fixed] | 20 | 38.8 | [27.2, 59.6] | 1.83 | [1.31, 2.46] | 2.99 | [2.07, 4.5] |
| 1 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 97.7 | [75, 122] | 0.974 | [0.851, 1.12] | 6.21 | [4.26, 8.74] |
| 1 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 107 | [83.8, 131] | 1.07 | [0.942, 1.24] | 6.8 | [4.77, 9.46] |
| 1 | query_adaptive | GP-TS[worst fixed] | 20 | 115 | [91.8, 140] | 1.15 | [1.02, 1.34] | 7.33 | [5.14, 10.2] |
| 1 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 99.6 | [73.8, 126] | 0.993 | [0.962, 1.02] | 6.33 | [4.02, 9.36] |
| 1 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 100 | [75.2, 127] | None | None | 6.38 | [4.09, 9.42] |
| 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 20.8 | [16.7, 25.6] | 0.207 | [0.151, 0.294] | 1.32 | [1.11, 1.6] |
| 1 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 22.4 | [18.1, 27.4] | 0.223 | [0.16, 0.324] | 1.42 | [1.22, 1.71] |
| 1 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 27.4 | [24.4, 30.9] | 0.273 | [0.216, 0.363] | 1.74 | [1.42, 2.16] |
| 1 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 108 | [81.6, 134] | 1.07 | [0.982, 1.18] | 6.85 | [4.57, 9.8] |
| 1 | query_adaptive | PE-GP-TS | 20 | 103 | [77.8, 128] | 1.02 | [0.87, 1.23] | 6.52 | [4.59, 9.03] |
| 1 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 15.7 | [12.1, 20.2] | 0.157 | [0.106, 0.245] | None | None |
| 1 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 18.3 | [13.8, 23.3] | 0.182 | [0.121, 0.282] | 1.16 | [1, 1.38] |
| 1 | query_adaptive | RCGP-TS[worst fixed] | 20 | 42 | [29, 64.2] | 0.419 | [0.274, 0.616] | 2.67 | [1.83, 4.12] |
| 3 | query_adaptive | GP-TS[best fixed in hindsight, ORACLE] | 20 | 112 | [89.1, 136] | 0.893 | [0.746, 1.03] | 5.43 | [4.17, 7.16] |
| 3 | query_adaptive | GP-TS[true prior, ORACLE] | 20 | 126 | [103, 148] | 1 | [0.916, 1.11] | 6.1 | [4.6, 8.27] |
| 3 | query_adaptive | GP-TS[worst fixed] | 20 | 135 | [110, 160] | 1.07 | [0.975, 1.19] | 6.54 | [5.03, 8.68] |
| 3 | query_adaptive | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 124 | [98.8, 149] | 0.99 | [0.969, 1] | 6.02 | [4.53, 8.3] |
| 3 | query_adaptive | HP-GP-TS[log,eta=1] | 20 | 125 | [101, 150] | None | None | 6.08 | [4.59, 8.38] |
| 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 22.8 | [17.7, 29.1] | 0.182 | [0.142, 0.234] | 1.11 | [0.981, 1.27] |
| 3 | query_adaptive | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 23.9 | [19, 29.8] | 0.191 | [0.149, 0.243] | 1.16 | [1.02, 1.34] |
| 3 | query_adaptive | HP-RCGP-TS[log,eta=1] | 20 | 31.2 | [27.4, 36.4] | 0.249 | [0.208, 0.303] | 1.51 | [1.3, 1.86] |
| 3 | query_adaptive | MAP-prior-GP-TS[log] | 20 | 124 | [100, 148] | 0.992 | [0.899, 1.07] | 6.03 | [4.66, 8.09] |
| 3 | query_adaptive | PE-GP-TS | 20 | 117 | [94.8, 140] | 0.935 | [0.841, 1.03] | 5.69 | [4.4, 7.55] |
| 3 | query_adaptive | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 20.6 | [15.4, 27] | 0.164 | [0.119, 0.218] | None | None |
| 3 | query_adaptive | RCGP-TS[true prior, ORACLE] | 20 | 22.3 | [16.7, 28.7] | 0.178 | [0.13, 0.235] | 1.08 | [1.01, 1.19] |
| 3 | query_adaptive | RCGP-TS[worst fixed] | 20 | 42 | [28.8, 64.2] | 0.335 | [0.228, 0.489] | 2.04 | [1.54, 2.63] |

## Limitations

- Exploratory screening (20 seeds); B Wave-0 INCONCLUSIVE, so nothing here supports a paper claim.
- 1-D finite arms (K = 32/64), T = 128, synthetic f ~ GP(0, k_{p*}) with p* drawn uniformly from the bank.
- eta = 1 for every hyperprior method (not tuned); the theoretical eta of PE-GP-TS is used as published.
- 'best fixed prior in hindsight' is a per-seed oracle (minimum over the bank after the fact): ORACLE.

## Next jobs allowed

- B5-B9
