# A2 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** A2-RCGP-UCB (anchor + lagged adaptive centre) with exact constants is valid and zero-cost.

**Corruption model.** FREQ

**Primary metric.** band coverage and cumulative regret

**Pass rule (frozen before the run).** PASS iff (i) A2[0] == GP-UCB[beta'(delta/3)] trajectories in clean all-in-plateau runs; (ii) A2[oracle] band coverage >= 90% of runs per T_c; (iii) clean ratio A2/GP-UCB CI upper <= 1.10.

**Runs.** 480 total, 0 failed; seeds: 20.

## Interpretation

Same pattern as A1 (A2 constants are even larger).  A2[0] behaves like FC[0].

## Pass-rule components

| component | ok |
|---|---|
| i_identical_in_plateau_runs | True |
| ii_oracle_coverage_ge_0.9_every_Tc | True |
| iii_clean_ratio_ci_upper_le_1.10 | True |

(i) clean runs with every observation inside the plateau: 20; identical trajectories: 20.
(ii) A2[oracle] all-rounds band coverage per T_c: {"0": 1.0, "1": 1.0, "2": 1.0, "4": 1.0}
(iii) clean paired ratio A2[oracle]/GP-UCB: 1.017, CI [0.983091671538419, 1.053538437909479]

## Cumulative regret, paired ratios

| budget | policy | n | mean | median | ci | ratio_vs_GP-UCB | ratio_ci_vs_GP-UCB | ratio_vs_GP-UCB{u} | ratio_ci_vs_GP-UCB{u} | ratio_vs_FC{u}[0] | ratio_ci_vs_FC{u}[0] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | A2[0] | 20 | 24.5 | 24.5 | [23.4, 25.6] | 1.02 | [0.983, 1.05] | None | None | None | None |
| 0 | A2[oracle] | 20 | 24.5 | 24.5 | [23.4, 25.6] | 1.02 | [0.983, 1.05] | None | None | None | None |
| 0 | FC[0] | 20 | 24.5 | 24.5 | [23.4, 25.6] | 1.02 | [0.983, 1.05] | None | None | None | None |
| 0 | FC[oracle] | 20 | 24.5 | 24.5 | [23.4, 25.6] | 1.02 | [0.983, 1.05] | None | None | None | None |
| 0 | GP-UCB | 20 | 24.1 | 24.2 | [23, 25.2] | None | None | None | None | None | None |
| 0 | GP-UCB[d/3] | 20 | 24.5 | 24.5 | [23.4, 25.6] | 1.02 | [0.983, 1.05] | None | None | None | None |
| 1 | A2[0] | 20 | 25.3 | 25.8 | [24.1, 26.5] | 0.2 | [0.164, 0.257] | None | None | None | None |
| 1 | A2[oracle] | 20 | 203 | 205 | [174, 232] | 1.61 | [1.42, 1.92] | None | None | None | None |
| 1 | FC[0] | 20 | 25.3 | 25.4 | [24.1, 26.4] | 0.2 | [0.163, 0.257] | None | None | None | None |
| 1 | FC[oracle] | 20 | 199 | 201 | [171, 227] | 1.58 | [1.39, 1.87] | None | None | None | None |
| 1 | GP-UCB | 20 | 126 | 143 | [98.8, 153] | None | None | None | None | None | None |
| 1 | GP-UCB[d/3] | 20 | 127 | 144 | [98.1, 155] | 1 | [0.98, 1.01] | None | None | None | None |
| 2 | A2[0] | 20 | 25 | 24.4 | [23.6, 26.4] | 0.172 | [0.145, 0.212] | None | None | None | None |
| 2 | A2[oracle] | 20 | 203 | 205 | [174, 232] | 1.4 | [1.27, 1.57] | None | None | None | None |
| 2 | FC[0] | 20 | 24.9 | 24.4 | [23.4, 26.4] | 0.171 | [0.144, 0.212] | None | None | None | None |
| 2 | FC[oracle] | 20 | 199 | 202 | [171, 228] | 1.37 | [1.25, 1.54] | None | None | None | None |
| 2 | GP-UCB | 20 | 145 | 147 | [120, 170] | None | None | None | None | None | None |
| 2 | GP-UCB[d/3] | 20 | 146 | 148 | [121, 171] | 1.01 | [1, 1.01] | None | None | None | None |
| 4 | A2[0] | 20 | 24.5 | 24.3 | [23.5, 25.6] | 0.169 | [0.144, 0.204] | None | None | None | None |
| 4 | A2[oracle] | 20 | 204 | 206 | [174, 233] | 1.4 | [1.28, 1.57] | None | None | None | None |
| 4 | FC[0] | 20 | 25.2 | 25 | [24.2, 26.2] | 0.174 | [0.148, 0.211] | None | None | None | None |
| 4 | FC[oracle] | 20 | 197 | 198 | [169, 225] | 1.36 | [1.23, 1.53] | None | None | None | None |
| 4 | GP-UCB | 20 | 145 | 147 | [120, 170] | None | None | None | None | None | None |
| 4 | GP-UCB[d/3] | 20 | 146 | 148 | [121, 171] | 1.01 | [1, 1.01] | None | None | None | None |

## Limitations

- Exploratory screening (20-30 seeds); Wave-0 gate INCONCLUSIVE, so no result here supports a paper claim.
- Finite-arm exact engine, synthetic objectives; K <= 128, T <= 512.
- Theory-configured RCGP-UCB widths are vacuous at these T (see reports/A_wave0); '{u}' variants use the upstream practical schedule beta_t = max(1.7 sqrt(2 log(t+1)), 1) without the Psi factor (no guarantee).

## Next jobs allowed

- A3-A9
