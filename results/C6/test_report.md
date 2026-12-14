# C6 - test report

**Status: INCONCLUSIVE**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** A uniform exploration floor eps shrinks one-step sensitivity by (1-eps) and buys corrupted-regret robustness at a clean-regret cost.

**Corruption model.** REP, C = 4

**Primary metric.** paired corrupted/clean regret vs eps

**Pass rule (frozen before the run).** PASS iff some eps > 0 reduces corrupted regret vs eps=0 (paired CI excluding 0) with a clean regret increase of at most 10% (paired ratio CI upper <= 1.10) for Gibbs-RCGP; FAIL iff every eps > 0 increases both clean and corrupted regret (CI lower > 0); else INCONCLUSIVE.

**Runs.** 2880 total, 0 failed; seeds: 30.

## Interpretation

A uniform exploration floor never helps here: in 31 of 32 (objective, K, policy, eps) cells eps = 0.05 / 0.1 INCREASES corrupted regret (paired CI > 0) and always increases clean regret (ratio 1.03-1.83).  The single exception (gp, K = 64, Gibbs-RCGP{u}(32), eps = 0.05) has a corrupted-regret CI that includes 0, which is why the frozen rule returns INCONCLUSIVE rather than FAIL.  Substantively negative: the (1 - eps) TV contraction does not buy robustness because the robust surrogate already neutralises the corrupted values and the extra uniform exploration only costs regret.

| component | ok |
|---|---|
| some_eps_reduces_corrupted_regret_with_clean_cost_le_10pct | False |

corr_diff = corrupted cumulative regret (eps) - (eps = 0), paired; Holm over all cells.

| cell | corr_diff | corr_diff_ci | clean_ratio | clean_ratio_ci | p_holm |
|---|---|---|---|---|---|
| bump|K=64|Gibbs-GP(32)|eps=0.05 | 5.12 | [3.75, 6.51] | 1.08 | [1.06, 1.1] | 3.48e-06 |
| bump|K=64|Gibbs-GP(32)|eps=0.1 | 11.2 | [9.45, 13] | 1.17 | [1.14, 1.2] | 8.94e-08 |
| bump|K=64|Gibbs-RCGP(32)|eps=0.05 | 5.12 | [3.75, 6.51] | 1.08 | [1.06, 1.1] | 3.48e-06 |
| bump|K=64|Gibbs-RCGP(32)|eps=0.1 | 11.2 | [9.45, 13] | 1.17 | [1.14, 1.2] | 8.94e-08 |
| bump|K=64|Gibbs-RCGP(8)|eps=0.05 | 2.34 | [0.953, 3.85] | 1.03 | [1.02, 1.05] | 0.00475 |
| bump|K=64|Gibbs-RCGP(8)|eps=0.1 | 6.58 | [4.87, 7.98] | 1.06 | [1.05, 1.07] | 3.29e-05 |
| bump|K=64|Gibbs-RCGP{u}(32)|eps=0.05 | 8.05 | [6.82, 9.38] | 1.1 | [1.07, 1.12] | 5.96e-08 |
| bump|K=64|Gibbs-RCGP{u}(32)|eps=0.1 | 14.8 | [13, 16.8] | 1.21 | [1.18, 1.24] | 5.96e-08 |
| bump|K=128|Gibbs-GP(32)|eps=0.05 | 6.84 | [5.5, 8.12] | 1.07 | [1.05, 1.09] | 8.94e-08 |
| bump|K=128|Gibbs-GP(32)|eps=0.1 | 12.1 | [10.3, 13.8] | 1.14 | [1.12, 1.16] | 5.96e-08 |
| bump|K=128|Gibbs-RCGP(32)|eps=0.05 | 6.84 | [5.5, 8.12] | 1.07 | [1.05, 1.09] | 8.94e-08 |
| bump|K=128|Gibbs-RCGP(32)|eps=0.1 | 12.1 | [10.3, 13.8] | 1.14 | [1.12, 1.16] | 5.96e-08 |
| bump|K=128|Gibbs-RCGP(8)|eps=0.05 | 2.26 | [0.775, 3.66] | 1.03 | [1.02, 1.04] | 0.00319 |
| bump|K=128|Gibbs-RCGP(8)|eps=0.1 | 5.59 | [3.53, 7.54] | 1.06 | [1.05, 1.07] | 4.55e-05 |
| bump|K=128|Gibbs-RCGP{u}(32)|eps=0.05 | 7.19 | [5.67, 8.87] | 1.09 | [1.07, 1.11] | 5.96e-08 |
| bump|K=128|Gibbs-RCGP{u}(32)|eps=0.1 | 14.1 | [12.2, 16.3] | 1.21 | [1.18, 1.24] | 5.96e-08 |
| gp|K=64|Gibbs-GP(32)|eps=0.05 | 14.7 | [8.35, 21.2] | 1.38 | [1.28, 1.5] | 0.000917 |
| gp|K=64|Gibbs-GP(32)|eps=0.1 | 29.3 | [22.3, 36.5] | 1.75 | [1.59, 1.95] | 3.73e-07 |
| gp|K=64|Gibbs-RCGP(32)|eps=0.05 | 14.7 | [8.35, 21.2] | 1.38 | [1.28, 1.5] | 0.000917 |
| gp|K=64|Gibbs-RCGP(32)|eps=0.1 | 29.3 | [22.3, 36.5] | 1.75 | [1.59, 1.95] | 3.73e-07 |
| gp|K=64|Gibbs-RCGP(8)|eps=0.05 | 10.9 | [7.32, 14.2] | 1.21 | [1.16, 1.27] | 3.59e-05 |
| gp|K=64|Gibbs-RCGP(8)|eps=0.1 | 27.4 | [22.5, 32.8] | 1.4 | [1.32, 1.49] | 5.96e-08 |
| gp|K=64|Gibbs-RCGP{u}(32)|eps=0.05 | 9.03 | [-3.5, 21.4] | 1.43 | [1.32, 1.56] | 0.0699 |
| gp|K=64|Gibbs-RCGP{u}(32)|eps=0.1 | 19.2 | [6.63, 31.3] | 1.83 | [1.65, 2.03] | 0.00475 |
| gp|K=128|Gibbs-GP(32)|eps=0.05 | 16.6 | [9.78, 23.7] | 1.31 | [1.24, 1.39] | 5.66e-05 |
| gp|K=128|Gibbs-GP(32)|eps=0.1 | 23.3 | [5.29, 36.2] | 1.7 | [1.54, 1.89] | 0.000885 |
| gp|K=128|Gibbs-RCGP(32)|eps=0.05 | 16.6 | [9.78, 23.7] | 1.31 | [1.24, 1.39] | 5.66e-05 |
| gp|K=128|Gibbs-RCGP(32)|eps=0.1 | 23.3 | [5.29, 36.2] | 1.7 | [1.54, 1.89] | 0.000885 |
| gp|K=128|Gibbs-RCGP(8)|eps=0.05 | 14.7 | [10.6, 19.3] | 1.17 | [1.13, 1.22] | 1.11e-06 |
| gp|K=128|Gibbs-RCGP(8)|eps=0.1 | 27.1 | [21.2, 33.6] | 1.39 | [1.3, 1.5] | 5.96e-08 |
| gp|K=128|Gibbs-RCGP{u}(32)|eps=0.05 | 18.5 | [12, 26.3] | 1.39 | [1.3, 1.48] | 8.58e-06 |
| gp|K=128|Gibbs-RCGP{u}(32)|eps=0.1 | 29.5 | [15, 41.7] | 1.8 | [1.62, 2.01] | 0.000213 |

## Limitations

- Exploratory screening; C Wave-0 INCONCLUSIVE (spec Theorem C1 false as stated; corrected coupling form vacuous for constant eta), so nothing here supports a paper claim.
- Finite-arm exact engine (C1, C2, C4-C6) and the M1 bump family (C3, C7); synthetic objectives only.

## Next jobs allowed

- C7
