# B7 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** The score (log / clipped log / DPD) matters, holding the robust surrogate fixed.

**Corruption model.** FREQ

**Primary metric.** cumulative regret (clean f), paired

**Pass rule (frozen before the run).** PASS iff DPD (0.1 or 0.3) beats the log score with paired CI excluding 1 at A/sigma=1e4.

**Runs.** 320 total, 0 failed; seeds: 20.

## Interpretation

Score ablation (RCGP surrogate fixed): DPD (alpha 0.1 or 0.3) / log = 0.77 (CI [0.65, 0.89]) at A = 1e4 sigma (PASS of the frozen rule), BUT the simple clipped log score (k = 3) is better still (25.4 vs DPD 27.1-27.2 vs log 35.2; best fixed RCGP-TS in hindsight 19.2).  The gain comes from bounding the score, not from DPD specifically.

## Pass-rule components

| component | ok |
|---|---|
| DPD_beats_log_at_1e4 | True |

A=10000: HP-RCGP-TS[DPD(a=0.1),eta=1] / log: 0.773 CI [0.648165116601015, 0.8883611307545709]
A=10000: HP-RCGP-TS[DPD(a=0.3),eta=1] / log: 0.771 CI [0.6605366271196222, 0.8791059107820253]

## Regret table

| A_over_sigma | policy | n | mean | ci | w_true | ratio/HP-RCGP-TS | ci/HP-RCGP-TS | ratio/RCGP-TS | ci/RCGP-TS |
|---|---|---|---|---|---|---|---|---|---|
| 100 | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 28.4 | [23.1, 33.7] | 0.833 | 0.798 | [0.684, 0.896] | 1.46 | [1.27, 1.68] |
| 100 | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 29 | [23.5, 34.5] | 0.813 | 0.813 | [0.698, 0.919] | 1.48 | [1.26, 1.77] |
| 100 | HP-RCGP-TS[cliplog,eta=1] | 20 | 25.9 | [20.9, 31] | 0.81 | 0.727 | [0.623, 0.82] | 1.33 | [1.14, 1.55] |
| 100 | HP-RCGP-TS[log,eta=1] | 20 | 35.7 | [32.2, 39.1] | 0.25 | None | None | 1.82 | [1.55, 2.23] |
| 100 | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.5 | [15.2, 24.1] | None | 0.548 | [0.448, 0.647] | None | None |
| 100 | RCGP-TS[true prior, ORACLE] | 20 | 25.2 | [19.3, 31.4] | None | 0.707 | [0.576, 0.84] | 1.29 | [1.14, 1.48] |
| 100 | RCGP-TS[worst fixed] | 20 | 87.7 | [57, 125] | None | 2.46 | [1.66, 3.37] | 4.49 | [3.41, 5.6] |
| 1.000e+04 | HP-RCGP-TS[DPD(a=0.1),eta=1] | 20 | 27.2 | [21.7, 32.7] | 0.881 | 0.773 | [0.648, 0.888] | 1.41 | [1.21, 1.64] |
| 1.000e+04 | HP-RCGP-TS[DPD(a=0.3),eta=1] | 20 | 27.1 | [22.3, 32] | 0.785 | 0.771 | [0.661, 0.879] | 1.41 | [1.22, 1.64] |
| 1.000e+04 | HP-RCGP-TS[cliplog,eta=1] | 20 | 25.4 | [20.3, 30.6] | 0.823 | 0.722 | [0.61, 0.82] | 1.32 | [1.13, 1.56] |
| 1.000e+04 | HP-RCGP-TS[log,eta=1] | 20 | 35.2 | [32, 38.2] | 0.25 | None | None | 1.83 | [1.52, 2.29] |
| 1.000e+04 | RCGP-TS[best fixed in hindsight, ORACLE] | 20 | 19.2 | [14.9, 23.8] | None | 0.546 | [0.437, 0.659] | None | None |
| 1.000e+04 | RCGP-TS[true prior, ORACLE] | 20 | 23.7 | [18.3, 29.2] | None | 0.672 | [0.541, 0.802] | 1.23 | [1.1, 1.4] |
| 1.000e+04 | RCGP-TS[worst fixed] | 20 | 80.8 | [50.3, 118] | None | 2.3 | [1.45, 3.29] | 4.2 | [2.98, 5.46] |

## Limitations

- Exploratory screening (20 seeds); B Wave-0 INCONCLUSIVE, so nothing here supports a paper claim.
- 1-D finite arms (K = 32/64), T = 128, synthetic f ~ GP(0, k_{p*}) with p* drawn uniformly from the bank.
- eta = 1 for every hyperprior method (not tuned); the theoretical eta of PE-GP-TS is used as published.
- 'best fixed prior in hindsight' is a per-seed oracle (minimum over the bank after the fact): ORACLE.

## Next jobs allowed

- B9
