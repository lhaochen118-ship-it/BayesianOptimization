# A1 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** FC-RCGP-UCB with exact theory constants matches the official algorithm; its known-T_c confidence band is valid; with T_c=0 it is exactly GP-UCB (zero-cost).

**Corruption model.** FREQ

**Primary metric.** band coverage (all rounds, all arms) and cumulative regret

**Pass rule (frozen before the run).** PASS iff (i) FC[0] and GP-UCB[beta'(delta/3)] produce identical trajectories in every clean run whose observations all lie in the plateau; (ii) FC[oracle] band covers f at every round in >= 90% of runs for every T_c; (iii) clean paired ratio FC[oracle,T_c=0]/GP-UCB has 95% CI upper end <= 1.10.

**Runs.** 560 total, 0 failed; seeds: 20.

## Interpretation

Coverage = 1.0 for FC[oracle] at every T_c because the theory width (sqrt(beta) Psi(T_c) ~ 1e3 for T_c >= 1) is vacuous: FC[oracle] regret is about 197-199 (near linear) for T_c >= 1.  The budget-free FC[0] (T_c := 0) keeps regret about 25 under FREQ A = 100 sigma, whereas GP-UCB degrades to 126-146.  PASS of the pre-declared rule; substantively the oracle width is the wrong comparator.

## Pass-rule components

| component | ok |
|---|---|
| i_identical_in_plateau_runs | True |
| ii_oracle_coverage_ge_0.9_every_Tc | True |
| iii_clean_ratio_ci_upper_le_1.10 | True |

(i) clean runs with every observation inside the plateau: 20; identical trajectories: 20.
(ii) FC[oracle] all-rounds band coverage per T_c: {"0": 1.0, "1": 1.0, "2": 1.0, "4": 1.0}
(iii) clean paired ratio FC[oracle]/GP-UCB: 1.017, CI [0.983091671538419, 1.053538437909479]

## Cumulative regret, paired ratios

| budget | policy | n | mean | median | ci | ratio_vs_GP-UCB | ratio_ci_vs_GP-UCB | ratio_vs_GP-UCB{u} | ratio_ci_vs_GP-UCB{u} | ratio_vs_FC{u}[0] | ratio_ci_vs_FC{u}[0] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | FC[0] | 20 | 24.5 | 24.5 | [23.4, 25.6] | 1.02 | [0.983, 1.05] | 1.09 | [1.04, 1.14] | 1.09 | [1.04, 1.14] |
| 0 | FC[oracle] | 20 | 24.5 | 24.5 | [23.4, 25.6] | 1.02 | [0.983, 1.05] | 1.09 | [1.04, 1.14] | 1.09 | [1.04, 1.14] |
| 0 | FC{u}[0] | 20 | 22.4 | 22.7 | [21.1, 23.8] | 0.931 | [0.884, 0.979] | 1 | [1, 1] | None | None |
| 0 | FC{u}[oracle] | 20 | 22.4 | 22.7 | [21.1, 23.8] | 0.931 | [0.884, 0.979] | 1 | [1, 1] | 1 | [1, 1] |
| 0 | GP-UCB | 20 | 24.1 | 24.2 | [23, 25.2] | None | None | 1.07 | [1.02, 1.13] | 1.07 | [1.02, 1.13] |
| 0 | GP-UCB[d/3] | 20 | 24.5 | 24.5 | [23.4, 25.6] | 1.02 | [0.983, 1.05] | 1.09 | [1.04, 1.14] | 1.09 | [1.04, 1.14] |
| 0 | GP-UCB{u} | 20 | 22.4 | 22.7 | [21.1, 23.8] | 0.931 | [0.884, 0.979] | None | None | 1 | [1, 1] |
| 1 | FC[0] | 20 | 25.3 | 25.4 | [24.1, 26.4] | 0.2 | [0.163, 0.257] | 0.204 | [0.166, 0.263] | 1.15 | [1.1, 1.19] |
| 1 | FC[oracle] | 20 | 199 | 201 | [171, 227] | 1.58 | [1.39, 1.87] | 1.61 | [1.4, 1.93] | 9.03 | [7.82, 10.2] |
| 1 | FC{u}[0] | 20 | 22 | 22.3 | [21, 23.1] | 0.175 | [0.145, 0.221] | 0.178 | [0.148, 0.226] | None | None |
| 1 | FC{u}[oracle] | 20 | 26.5 | 26.7 | [25, 28.2] | 0.21 | [0.169, 0.274] | 0.214 | [0.171, 0.281] | 1.2 | [1.15, 1.26] |
| 1 | GP-UCB | 20 | 126 | 143 | [98.8, 153] | None | None | 1.02 | [0.992, 1.06] | 5.73 | [4.53, 6.88] |
| 1 | GP-UCB[d/3] | 20 | 127 | 144 | [98.1, 155] | 1 | [0.98, 1.01] | 1.02 | [0.993, 1.06] | 5.74 | [4.49, 6.95] |
| 1 | GP-UCB{u} | 20 | 124 | 141 | [96.7, 151] | 0.981 | [0.947, 1.01] | None | None | 5.62 | [4.42, 6.77] |
| 2 | FC[0] | 20 | 24.9 | 24.4 | [23.4, 26.4] | 0.171 | [0.144, 0.212] | 0.175 | [0.145, 0.217] | 1.1 | [1.03, 1.16] |
| 2 | FC[oracle] | 20 | 199 | 202 | [171, 228] | 1.37 | [1.25, 1.54] | 1.4 | [1.26, 1.6] | 8.78 | [7.57, 9.96] |
| 2 | FC{u}[0] | 20 | 22.7 | 23.1 | [21.6, 23.7] | 0.157 | [0.134, 0.188] | 0.159 | [0.136, 0.193] | None | None |
| 2 | FC{u}[oracle] | 20 | 27.5 | 27.2 | [26.2, 28.9] | 0.19 | [0.16, 0.232] | 0.193 | [0.162, 0.238] | 1.21 | [1.17, 1.26] |
| 2 | GP-UCB | 20 | 145 | 147 | [120, 170] | None | None | 1.02 | [1, 1.05] | 6.39 | [5.33, 7.45] |
| 2 | GP-UCB[d/3] | 20 | 146 | 148 | [121, 171] | 1.01 | [1, 1.01] | 1.03 | [1.01, 1.06] | 6.43 | [5.35, 7.51] |
| 2 | GP-UCB{u} | 20 | 142 | 148 | [117, 167] | 0.981 | [0.954, 0.999] | None | None | 6.27 | [5.19, 7.36] |
| 4 | FC[0] | 20 | 25.2 | 25 | [24.2, 26.2] | 0.174 | [0.148, 0.211] | 0.177 | [0.149, 0.217] | 1.1 | [1.05, 1.16] |
| 4 | FC[oracle] | 20 | 197 | 198 | [169, 225] | 1.36 | [1.23, 1.53] | 1.38 | [1.24, 1.58] | 8.61 | [7.32, 9.85] |
| 4 | FC{u}[0] | 20 | 22.9 | 22.6 | [21.6, 24.2] | 0.158 | [0.134, 0.191] | 0.161 | [0.136, 0.196] | None | None |
| 4 | FC{u}[oracle] | 20 | 29.8 | 29.4 | [28.4, 31.3] | 0.206 | [0.172, 0.252] | 0.209 | [0.174, 0.258] | 1.3 | [1.24, 1.37] |
| 4 | GP-UCB | 20 | 145 | 147 | [120, 170] | None | None | 1.02 | [1, 1.05] | 6.33 | [5.22, 7.45] |
| 4 | GP-UCB[d/3] | 20 | 146 | 148 | [121, 171] | 1.01 | [1, 1.01] | 1.03 | [1.01, 1.06] | 6.38 | [5.24, 7.52] |
| 4 | GP-UCB{u} | 20 | 142 | 148 | [117, 167] | 0.981 | [0.954, 0.999] | None | None | 6.22 | [5.1, 7.35] |

## Limitations

- Exploratory screening (20-30 seeds); Wave-0 gate INCONCLUSIVE, so no result here supports a paper claim.
- Finite-arm exact engine, synthetic objectives; K <= 128, T <= 512.
- Theory-configured RCGP-UCB widths are vacuous at these T (see reports/A_wave0); '{u}' variants use the upstream practical schedule beta_t = max(1.7 sqrt(2 log(t+1)), 1) without the Psi factor (no guarantee).

## Next jobs allowed

- A3-A9
