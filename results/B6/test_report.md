# B6 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** With the true kernel outside the bank, compare to the best fixed prior in hindsight.

**Corruption model.** CLEAN/FREQ

**Primary metric.** cumulative regret (clean f), paired

**Pass rule (frozen before the run).** PASS iff results complete; comparator = best fixed prior in hindsight (descriptive).

**Runs.** 600 total, 0 failed; seeds: 20.

## Interpretation

True kernel (Matern-1/2) outside the bank, C = 3: best fixed RCGP-TS in hindsight (ORACLE) 47.1; among the selectors HP-RCGP-TS[log] 58.6 < DPD(0.3) 62.4 < DPD(0.1) 73.9 << HP-GP-TS 171.  DPD is not the best selector here.

## Pass-rule components

| component | ok |
|---|---|
| results_complete | True |

True kernel Matern-1/2 (ls 0.1) is outside the bank; pstar is None, comparator = best fixed prior in hindsight (ORACLE).

## Regret table

| budget | policy | n | mean | ci | ratio/HP-RCGP-TS | ci/HP-RCGP-TS | ratio/HP-GP-TS | ci/HP-GP-TS | ratio/RCGP-TS | ci/RCGP-TS |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 27.4 | [22.2, 33.9] | 0.58 | [0.391, 0.794] | 0.58 | [0.391, 0.794] | 1 | [1, 1] |
| 0 | GP-TS[worst fixed] | 20 | 125 | [88.6, 169] | 2.64 | [2.1, 3.32] | 2.64 | [2.1, 3.32] | 4.55 | [3.15, 6.77] |
| 0 | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 47.1 | [35.6, 63.6] | 0.997 | [0.973, 1.02] | 0.997 | [0.973, 1.02] | 1.72 | [1.24, 2.57] |
| 0 | HP-GP-TS[log,eta=1] | 20 | 47.2 | [35.8, 63.6] | 1 | [1, 1] | None | None | 1.72 | [1.26, 2.56] |
| 0 | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 47.1 | [35.6, 63.6] | 0.997 | [0.973, 1.02] | 0.997 | [0.973, 1.02] | 1.72 | [1.24, 2.57] |
| 0 | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 41.4 | [35.3, 47.8] | 0.876 | [0.608, 1.16] | 0.876 | [0.608, 1.16] | 1.51 | [1.26, 1.82] |
| 0 | HP-RCGP-TS[log,eta=1] | 20 | 47.2 | [35.8, 63.6] | None | None | 1 | [1, 1] | 1.72 | [1.26, 2.56] |
| 0 | MAP-prior-GP-TS[log] | 20 | 44.8 | [34.9, 57.2] | 0.948 | [0.595, 1.43] | 0.948 | [0.595, 1.43] | 1.63 | [1.19, 2.28] |
| 0 | PE-GP-TS | 20 | 41.7 | [36.1, 48.4] | 0.882 | [0.607, 1.17] | 0.882 | [0.607, 1.17] | 1.52 | [1.33, 1.75] |
| 0 | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 27.4 | [22.2, 33.9] | 0.58 | [0.391, 0.794] | 0.58 | [0.391, 0.794] | None | None |
| 0 | RCGP-TS[worst fixed] | 20 | 125 | [88.6, 169] | 2.64 | [2.1, 3.32] | 2.64 | [2.1, 3.32] | 4.55 | [3.15, 6.77] |
| 3 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 156 | [132, 183] | 2.67 | [2.06, 3.43] | 0.914 | [0.843, 0.98] | 3.32 | [2.4, 4.65] |
| 3 | GP-TS[worst fixed] | 20 | 263 | [221, 309] | 4.49 | [3.5, 5.81] | 1.54 | [1.36, 1.73] | 5.6 | [4.09, 7.86] |
| 3 | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 162 | [141, 184] | 2.77 | [2.09, 3.57] | 0.948 | [0.891, 0.994] | 3.44 | [2.41, 4.93] |
| 3 | HP-GP-TS[log,eta=1] | 20 | 171 | [153, 189] | 2.92 | [2.2, 3.79] | None | None | 3.63 | [2.54, 5.17] |
| 3 | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 73.9 | [53.5, 98.6] | 1.26 | [0.999, 1.66] | 0.432 | [0.317, 0.561] | 1.57 | [1.24, 2.1] |
| 3 | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 62.4 | [48.6, 82.1] | 1.06 | [0.896, 1.31] | 0.365 | [0.291, 0.462] | 1.33 | [1.12, 1.67] |
| 3 | HP-RCGP-TS[log,eta=1] | 20 | 58.6 | [44.2, 80.6] | None | None | 0.343 | [0.264, 0.454] | 1.25 | [1.06, 1.53] |
| 3 | MAP-prior-GP-TS[log] | 20 | 177 | [154, 203] | 3.01 | [2.43, 3.75] | 1.03 | [0.969, 1.11] | 3.75 | [2.82, 5.12] |
| 3 | PE-GP-TS | 20 | 186 | [162, 208] | 3.17 | [2.39, 4.1] | 1.09 | [1.01, 1.17] | 3.94 | [2.77, 5.63] |
| 3 | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 47.1 | [32.9, 69.3] | 0.803 | [0.655, 0.941] | 0.275 | [0.193, 0.393] | None | None |
| 3 | RCGP-TS[worst fixed] | 20 | 157 | [124, 197] | 2.68 | [2.18, 3.39] | 0.92 | [0.774, 1.08] | 3.34 | [2.61, 4.46] |

## Limitations

- Exploratory screening (20 seeds); B Wave-0 INCONCLUSIVE, so nothing here supports a paper claim.
- 1-D finite arms (K = 32/64), T = 128, synthetic f ~ GP(0, k_{p*}) with p* drawn uniformly from the bank.
- eta = 1 for every hyperprior method (not tuned); the theoretical eta of PE-GP-TS is used as published.
- 'best fixed prior in hindsight' is a per-seed oracle (minimum over the bank after the fact): ORACLE.

## Next jobs allowed

- B9
