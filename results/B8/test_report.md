# B8 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** Robust per-prior posteriors (RCGP) matter separately from robust weights.

**Corruption model.** FREQ

**Primary metric.** cumulative regret (clean f), paired

**Pass rule (frozen before the run).** PASS iff the RCGP surrogate improves regret over the GP surrogate (same score) with paired CI excluding 1 in corrupted cells.

**Runs.** 720 total, 0 failed; seeds: 20.

## Interpretation

Posterior ablation: the RCGP surrogate cuts regret to 0.18-0.33x of the GP surrogate with the same score (all CIs exclude 1) - the dominant effect.  Robust weights on a non-robust posterior (HP-GP-TS[DPD]) do not help.

## Pass-rule components

| component | ok |
|---|---|
| A=100,C=3: log,eta=1] RCGP/GP | True |
| A=100,C=3: DPD(a=0.1),eta=1] RCGP/GP | True |
| A=10000,C=3: log,eta=1] RCGP/GP | True |
| A=10000,C=3: DPD(a=0.1),eta=1] RCGP/GP | True |

A=100,C=3: log,eta=1] RCGP/GP: 0.325 CI [0.26312744235378366, 0.4075263364946621]
A=100,C=3: DPD(a=0.1),eta=1] RCGP/GP: 0.257 CI [0.21472179102978128, 0.31397785330141714]
A=10000,C=3: log,eta=1] RCGP/GP: 0.251 CI [0.20693127599042374, 0.3159022131696112]
A=10000,C=3: DPD(a=0.1),eta=1] RCGP/GP: 0.183 CI [0.15832063875424388, 0.2143921940413233]

## Regret table

| A_over_sigma | budget | policy | n | mean | ci | ratio/HP-RCGP-TS | ci/HP-RCGP-TS | ratio/HP-GP-TS | ci/HP-GP-TS | ratio/RCGP-TS | ci/RCGP-TS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 0 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.577 | [0.47, 0.689] | 0.577 | [0.47, 0.689] | 1 | [1, 1] |
| 100 | 0 | GP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.676 | [0.574, 0.791] | 0.676 | [0.574, 0.791] | 1.17 | [1.07, 1.34] |
| 100 | 0 | GP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 2.06 | [1.3, 3.01] | 2.06 | [1.3, 3.01] | 3.56 | [2.18, 5.41] |
| 100 | 0 | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 26.1 | [20.9, 31.3] | 0.948 | [0.866, 1.02] | 0.948 | [0.866, 1.02] | 1.64 | [1.39, 2.03] |
| 100 | 0 | HP-GP-TS[log,eta=1] | 20 | 27.5 | [21.4, 33.5] | 1 | [1, 1] | None | None | 1.73 | [1.45, 2.13] |
| 100 | 0 | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 26.1 | [20.9, 31.3] | 0.948 | [0.866, 1.02] | 0.948 | [0.866, 1.02] | 1.64 | [1.39, 2.03] |
| 100 | 0 | HP-RCGP-TS[log,eta=1] | 20 | 27.5 | [21.4, 33.5] | None | None | 1 | [1, 1] | 1.73 | [1.45, 2.13] |
| 100 | 0 | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.577 | [0.47, 0.689] | 0.577 | [0.47, 0.689] | None | None |
| 100 | 0 | RCGP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | 0.676 | [0.574, 0.791] | 0.676 | [0.574, 0.791] | 1.17 | [1.07, 1.34] |
| 100 | 0 | RCGP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 2.06 | [1.3, 3.01] | 2.06 | [1.3, 3.01] | 3.56 | [2.18, 5.41] |
| 100 | 3 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 95.2 | [72.2, 123] | 2.67 | [2.1, 3.33] | 0.867 | [0.789, 0.942] | 4.87 | [3.97, 5.93] |
| 100 | 3 | GP-TS[true prior, ORACLE] | 20 | 139 | [114, 165] | 3.91 | [3.16, 4.67] | 1.27 | [1.08, 1.54] | 7.13 | [5.6, 9.3] |
| 100 | 3 | GP-TS[worst fixed] | 20 | 195 | [164, 227] | 5.46 | [4.56, 6.43] | 1.77 | [1.47, 2.19] | 9.97 | [7.96, 12.7] |
| 100 | 3 | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 111 | [87.3, 139] | 3.11 | [2.52, 3.78] | 1.01 | [0.972, 1.05] | 5.67 | [4.66, 6.92] |
| 100 | 3 | HP-GP-TS[log,eta=1] | 20 | 110 | [84.8, 139] | 3.08 | [2.45, 3.8] | None | None | 5.62 | [4.45, 7.02] |
| 100 | 3 | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 28.4 | [23.1, 33.7] | 0.798 | [0.684, 0.896] | 0.259 | [0.214, 0.323] | 1.46 | [1.27, 1.68] |
| 100 | 3 | HP-RCGP-TS[log,eta=1] | 20 | 35.7 | [32.2, 39.1] | None | None | 0.325 | [0.263, 0.408] | 1.82 | [1.55, 2.23] |
| 100 | 3 | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.5 | [15.2, 24.1] | 0.548 | [0.448, 0.647] | 0.178 | [0.142, 0.225] | None | None |
| 100 | 3 | RCGP-TS[true prior, ORACLE] | 20 | 25.2 | [19.3, 31.4] | 0.707 | [0.576, 0.84] | 0.23 | [0.192, 0.278] | 1.29 | [1.14, 1.48] |
| 100 | 3 | RCGP-TS[worst fixed] | 20 | 87.7 | [57, 125] | 2.46 | [1.66, 3.37] | 0.798 | [0.599, 0.984] | 4.49 | [3.41, 5.6] |
| 1.000e+04 | 3 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 102 | [74.8, 133] | 2.89 | [2.21, 3.64] | 0.724 | [0.568, 0.899] | 5.29 | [4.29, 6.32] |
| 1.000e+04 | 3 | GP-TS[true prior, ORACLE] | 20 | 187 | [154, 222] | 5.31 | [4.42, 6.19] | 1.33 | [1.13, 1.59] | 9.72 | [8.03, 12] |
| 1.000e+04 | 3 | GP-TS[worst fixed] | 20 | 248 | [213, 285] | 7.04 | [6.33, 7.81] | 1.76 | [1.47, 2.14] | 12.9 | [10.9, 15.6] |
| 1.000e+04 | 3 | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 149 | [114, 185] | 4.23 | [3.36, 5.13] | 1.06 | [1, 1.11] | 7.74 | [6.48, 9.31] |
| 1.000e+04 | 3 | HP-GP-TS[log,eta=1] | 20 | 140 | [109, 173] | 3.99 | [3.17, 4.83] | None | None | 7.3 | [6.1, 8.81] |
| 1.000e+04 | 3 | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 27.2 | [21.7, 32.7] | 0.773 | [0.648, 0.888] | 0.194 | [0.167, 0.228] | 1.41 | [1.21, 1.64] |
| 1.000e+04 | 3 | HP-RCGP-TS[log,eta=1] | 20 | 35.2 | [32, 38.2] | None | None | 0.251 | [0.207, 0.316] | 1.83 | [1.52, 2.29] |
| 1.000e+04 | 3 | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.2 | [14.9, 23.8] | 0.546 | [0.437, 0.659] | 0.137 | [0.114, 0.164] | None | None |
| 1.000e+04 | 3 | RCGP-TS[true prior, ORACLE] | 20 | 23.7 | [18.3, 29.2] | 0.672 | [0.541, 0.802] | 0.168 | [0.144, 0.197] | 1.23 | [1.1, 1.4] |
| 1.000e+04 | 3 | RCGP-TS[worst fixed] | 20 | 80.8 | [50.3, 118] | 2.3 | [1.45, 3.29] | 0.576 | [0.409, 0.747] | 4.2 | [2.98, 5.46] |

## Limitations

- Exploratory screening (20 seeds); B Wave-0 INCONCLUSIVE, so nothing here supports a paper claim.
- 1-D finite arms (K = 32/64), T = 128, synthetic f ~ GP(0, k_{p*}) with p* drawn uniformly from the bank.
- eta = 1 for every hyperprior method (not tuned); the theoretical eta of PE-GP-TS is used as published.
- 'best fixed prior in hindsight' is a per-seed oracle (minimum over the bank after the fact): ORACLE.

## Next jobs allowed

- B9
