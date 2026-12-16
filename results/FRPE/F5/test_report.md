# FRPE/F5 - test report

**Status: INCONCLUSIVE**  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** Ablations isolate the mechanisms: removing P-IMQ hurts at huge magnitude; removing repeats or precision weighting hurts in-plateau.

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** descriptive (no gate)

**Runs.** 1080 total, 0 failed; seeds: 20.

### Mean cumulative regret per cell (20 paired seeds unless stated)

|                          |   FC[0] |   FRPE-abl[equal avg] |   FRPE-abl[no P-IMQ] |   FRPE-abl[no rare switch] |   FRPE-abl[no repeat] |   FRPE-abl[practical,no P-IMQ] |   FRPE[C,KNOWN-CAP] |   FRPE[C,practical] |   GP-UCB |
|:-------------------------|--------:|----------------------:|---------------------:|---------------------------:|----------------------:|-------------------------------:|--------------------:|--------------------:|---------:|
| ('matern32', 0, 0.5)     |    49.6 |                 190.6 |                190.6 |                      344.7 |                 346.1 |                           77.4 |               190.6 |                77.4 |     48.6 |
| ('matern32', 4, 0.5)     |    99.3 |                 233.5 |                233.5 |                      349.9 |                 350.2 |                          184.1 |               233.5 |               184.1 |    103.9 |
| ('matern32', 4, 10000.0) |    49.7 |                 331   |                331   |                      349.9 |                 350.2 |                          313.6 |               233.5 |               184.1 |    402.6 |
| ('rbf', 0, 0.5)          |    26.9 |                 167.2 |                167.2 |                      258.8 |                 261.1 |                           59.9 |               167.2 |                59.9 |     26.4 |
| ('rbf', 4, 0.5)          |    87.5 |                 197.4 |                197.4 |                      372.8 |                 370.2 |                          190.4 |               197.4 |               190.4 |     87.6 |
| ('rbf', 4, 10000.0)      |    27.1 |                 453.8 |                453.8 |                      372.8 |                 370.2 |                          440.2 |               197.4 |               190.4 |    502.7 |

### Paired ratio FRPE[C,KNOWN-CAP] / FC[0] (corrupted cells; < 1 favours FRPE)

| kernel   |   C |       r |   ratio |    lo |    hi |
|:---------|----:|--------:|--------:|------:|------:|
| matern32 |   4 |     0.5 |   2.351 | 2.002 | 2.743 |
| matern32 |   4 | 10000   |   4.701 | 3.828 | 5.61  |
| rbf      |   4 |     0.5 |   2.257 | 1.82  | 2.912 |
| rbf      |   4 | 10000   |   7.289 | 6.13  | 8.699 |

### Clean regret: FRPE[C,KNOWN-CAP] (= cap 0 when C = 0) / best clean baseline

|                      |   FRPE_clean_over_best_clean |
|:---------------------|-----------------------------:|
| ('matern32', 0, 0.5) |                        3.926 |
| ('rbf', 0, 0.5)      |                        6.335 |

### FRPE diagnostics (all cells)

| policy                       |   coverage |   opt_retained |   final_active |   last_nmin |   last_width |
|:-----------------------------|-----------:|---------------:|---------------:|------------:|-------------:|
| FRPE-abl[equal avg]          |   0.666667 |       0.666667 |         40.283 |      32.692 |       40.28  |
| FRPE-abl[no P-IMQ]           |   0.666667 |       0.666667 |         40.283 |      32.692 |       40.28  |
| FRPE-abl[no rare switch]     |   1        |       1        |         57.35  |       1.958 |       60.049 |
| FRPE-abl[no repeat]          |   1        |       1        |         57.35  |       1.317 |       73.606 |
| FRPE-abl[practical,no P-IMQ] |   0.333333 |       0.666667 |         22.283 |      67.575 |        5.035 |
| FRPE[C,KNOWN-CAP]            |   1        |       1        |         59.425 |       1.675 |       63.697 |
| FRPE[C,practical]            |   0.666667 |       1        |         39.125 |       8.783 |        7.485 |


## Limitations

- Finite arms; d in [1], K in [64], T in [512] (from the run rows); sigma = 0.25, ||f||_k = 1.5. [Corrected 2026-12-16: the earlier text 'd = 1 unless stated; T <= 1000' was a stale template.]
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
