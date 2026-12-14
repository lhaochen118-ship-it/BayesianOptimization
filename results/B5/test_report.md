# B5 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** When priors agree on the queried region, no method identifies the true prior; regret is unaffected.

**Corruption model.** CLEAN/FREQ

**Primary metric.** cumulative regret (clean f), paired

**Pass rule (frozen before the run).** PASS iff results complete and no method's final true-prior weight is reported as an identification claim when the priors agree on >= 90% of queries (descriptive).

**Runs.** 440 total, 0 failed; seeds: 20.

## Interpretation

Indistinguishable priors: final true-prior weights 0.35-0.67 (no identification).  Clean regret is the same for all selectors (16.8-19.2); under C = 3 the RCGP-surrogate selectors stay at 21.5-23.6 vs about 100-109 for GP ones.

## Pass-rule components

| component | ok |
|---|---|
| results_complete | True |

Final weight on the true prior (mean) per policy and budget: {"HP-GP-TS[DPD(a=0.1),eta=1]|C=0": 0.641, "HP-GP-TS[DPD(a=0.1),eta=1]|C=3": 0.508, "HP-GP-TS[log,eta=1]|C=0": 0.665, "HP-GP-TS[log,eta=1]|C=3": 0.485, "HP-RCGP-TS[DPD(a=0.1),eta=1]|C=0": 0.641, "HP-RCGP-TS[DPD(a=0.1),eta=1]|C=3": 0.662, "HP-RCGP-TS[DPD(a=0.3),eta=1]|C=0": 0.623, "HP-RCGP-TS[DPD(a=0.3),eta=1]|C=3": 0.651, "HP-RCGP-TS[log,eta=1]|C=0": 0.665, "HP-RCGP-TS[log,eta=1]|C=3": 0.352}
The two priors differ only near x = 0.9 (localised extra variance), so most queries do not separate them; weights are NOT reported as identification.

## Regret table

| budget | policy | n | mean | ci | ratio/HP-RCGP-TS | ci/HP-RCGP-TS | ratio/HP-GP-TS | ci/HP-GP-TS | ratio/RCGP-TS | ci/RCGP-TS |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 14.7 | [13.1, 16.6] | 0.791 | [0.674, 0.906] | 0.791 | [0.674, 0.906] | 1 | [1, 1] |
| 0 | GP-TS[true prior, ORACLE] | 20 | 15.6 | [13.8, 17.5] | 0.834 | [0.703, 0.968] | 0.834 | [0.703, 0.968] | 1.05 | [1.02, 1.1] |
| 0 | GP-TS[worst fixed] | 20 | 18.5 | [16.8, 20.4] | 0.993 | [0.825, 1.16] | 0.993 | [0.825, 1.16] | 1.26 | [1.15, 1.41] |
| 0 | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 18.6 | [15.9, 22.3] | 0.996 | [0.977, 1.01] | 0.996 | [0.977, 1.01] | 1.26 | [1.1, 1.47] |
| 0 | HP-GP-TS[log,eta=1] | 20 | 18.7 | [15.8, 22.5] | 1 | [1, 1] | None | None | 1.26 | [1.1, 1.48] |
| 0 | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 18.6 | [15.9, 22.3] | 0.996 | [0.977, 1.01] | 0.996 | [0.977, 1.01] | 1.26 | [1.1, 1.47] |
| 0 | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 19.2 | [15.9, 24.2] | 1.03 | [0.983, 1.09] | 1.03 | [0.983, 1.09] | 1.3 | [1.11, 1.6] |
| 0 | HP-RCGP-TS[log,eta=1] | 20 | 18.7 | [15.8, 22.5] | None | None | 1 | [1, 1] | 1.26 | [1.1, 1.48] |
| 0 | MAP-prior-GP-TS[log] | 20 | 16.8 | [14.2, 20.2] | 0.901 | [0.711, 1.11] | 0.901 | [0.711, 1.11] | 1.14 | [0.948, 1.42] |
| 0 | PE-GP-TS | 20 | 17.3 | [16.1, 18.4] | 0.927 | [0.783, 1.08] | 0.927 | [0.783, 1.08] | 1.17 | [1.04, 1.32] |
| 0 | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 14.7 | [13.1, 16.6] | 0.791 | [0.674, 0.906] | 0.791 | [0.674, 0.906] | None | None |
| 0 | RCGP-TS[true prior, ORACLE] | 20 | 15.6 | [13.8, 17.5] | 0.834 | [0.703, 0.968] | 0.834 | [0.703, 0.968] | 1.05 | [1.02, 1.1] |
| 0 | RCGP-TS[worst fixed] | 20 | 18.5 | [16.8, 20.4] | 0.993 | [0.825, 1.16] | 0.993 | [0.825, 1.16] | 1.26 | [1.15, 1.41] |
| 3 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 93.7 | [74.9, 114] | 3.97 | [3.15, 5.09] | 0.879 | [0.741, 0.987] | 4.49 | [3.6, 5.61] |
| 3 | GP-TS[true prior, ORACLE] | 20 | 102 | [83.4, 121] | 4.32 | [3.45, 5.45] | 0.955 | [0.874, 1.03] | 4.88 | [3.93, 6.04] |
| 3 | GP-TS[worst fixed] | 20 | 104 | [85.8, 124] | 4.42 | [3.56, 5.56] | 0.979 | [0.899, 1.05] | 5 | [4.05, 6.18] |
| 3 | HP-GP-TS[DPD(a=0.1),eta=1] | 20 | 99.6 | [82.2, 118] | 4.22 | [3.34, 5.41] | 0.934 | [0.818, 0.998] | 4.78 | [3.88, 5.9] |
| 3 | HP-GP-TS[log,eta=1] | 20 | 107 | [89.6, 125] | 4.52 | [3.65, 5.66] | None | None | 5.11 | [4.16, 6.3] |
| 3 | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 22.8 | [18.3, 28.6] | 0.967 | [0.933, 0.999] | 0.214 | [0.171, 0.266] | 1.09 | [0.944, 1.3] |
| 3 | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 21.5 | [18.3, 25.8] | 0.911 | [0.792, 1.01] | 0.202 | [0.166, 0.244] | 1.03 | [0.933, 1.15] |
| 3 | HP-RCGP-TS[log,eta=1] | 20 | 23.6 | [19, 29.6] | None | None | 0.221 | [0.177, 0.274] | 1.13 | [0.986, 1.33] |
| 3 | MAP-prior-GP-TS[log] | 20 | 107 | [89.2, 126] | 4.52 | [3.72, 5.58] | 1 | [0.92, 1.11] | 5.12 | [4.19, 6.24] |
| 3 | PE-GP-TS | 20 | 109 | [86.9, 135] | 4.63 | [3.89, 5.6] | 1.03 | [0.877, 1.2] | 5.24 | [4.17, 6.54] |
| 3 | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 20.9 | [17.3, 26.1] | 0.884 | [0.751, 1.01] | 0.196 | [0.159, 0.241] | None | None |
| 3 | RCGP-TS[true prior, ORACLE] | 20 | 24.2 | [19.6, 29.8] | 1.03 | [0.891, 1.19] | 0.227 | [0.185, 0.274] | 1.16 | [1.07, 1.27] |
| 3 | RCGP-TS[worst fixed] | 20 | 26.9 | [22.1, 33.4] | 1.14 | [0.994, 1.3] | 0.252 | [0.209, 0.303] | 1.29 | [1.21, 1.38] |

## Limitations

- Exploratory screening (20 seeds); B Wave-0 INCONCLUSIVE, so nothing here supports a paper claim.
- 1-D finite arms (K = 32/64), T = 128, synthetic f ~ GP(0, k_{p*}) with p* drawn uniformly from the bank.
- eta = 1 for every hyperprior method (not tuned); the theoretical eta of PE-GP-TS is used as published.
- 'best fixed prior in hindsight' is a per-seed oracle (minimum over the bank after the fact): ORACLE.

## Next jobs allowed

- B9
