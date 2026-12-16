# FRPE/F4 - test report

**Status: INCONCLUSIVE**  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** Adversary information matrix: theorem claimed for oblivious/query-adaptive only; value-adaptive reported as a stress test.

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** descriptive (no gate)

**Runs.** 1200 total, 0 failed; seeds: 20.

### Mean cumulative regret per cell (20 paired seeds unless stated)

|                                             |   A2[C,ORACLE] |   FC[0] |   FC[C,ORACLE] |   FC{u}[0] |   FRPE[C,KNOWN-CAP] |   FRPE[C,practical] |   FRPE[budget-free] |   GP-TS |   GP-UCB |   RGP-PE[C,practical] |
|:--------------------------------------------|---------------:|--------:|---------------:|-----------:|--------------------:|--------------------:|--------------------:|--------:|---------:|----------------------:|
| ('matern32', 4, 'plateau_target')           |          350.5 |    99.3 |          348.6 |      100.1 |               233.5 |               184.1 |               190   |    96.8 |    103.9 |                 296.4 |
| ('matern32', 4, 'plateau_target_oblivious') |          350.3 |    51.3 |          348.2 |       47   |               233.5 |               184.2 |               192   |    24.3 |     50.6 |                 290.1 |
| ('matern32', 4, 'plateau_target_value')     |          350.5 |    93.7 |          348.6 |       90.6 |               233.5 |               182.6 |               191   |    85.1 |     85.7 |                 295.4 |
| ('rbf', 4, 'plateau_target')                |          374.2 |    87.5 |          373.2 |       78.2 |               197.4 |               190.4 |               170.5 |   136.8 |     87.6 |                 226.5 |
| ('rbf', 4, 'plateau_target_oblivious')      |          374.1 |    28.1 |          373.2 |       24.1 |               197.8 |               192   |               168.8 |    14.8 |     24.7 |                 219.9 |
| ('rbf', 4, 'plateau_target_value')          |          374.1 |    69.9 |          373.2 |       63.2 |               197.8 |               191.2 |               174.3 |    99.3 |     66.2 |                 226.8 |

### Paired ratio FRPE[C,KNOWN-CAP] / FC[0] (corrupted cells; < 1 favours FRPE)

| kernel   |   C | adversary                |   ratio |    lo |    hi |
|:---------|----:|:-------------------------|--------:|------:|------:|
| matern32 |   4 | plateau_target           |   2.351 | 2.002 | 2.743 |
| matern32 |   4 | plateau_target_oblivious |   4.551 | 3.679 | 5.485 |
| matern32 |   4 | plateau_target_value     |   2.492 | 2.023 | 3.047 |
| rbf      |   4 | plateau_target           |   2.257 | 1.798 | 2.891 |
| rbf      |   4 | plateau_target_oblivious |   7.038 | 5.867 | 8.379 |
| rbf      |   4 | plateau_target_value     |   2.827 | 2.21  | 3.717 |

### FRPE diagnostics (all cells)

| policy            |   coverage |   opt_retained |   final_active |   last_nmin |   last_width |
|:------------------|-----------:|---------------:|---------------:|------------:|-------------:|
| FRPE[C,KNOWN-CAP] |      1     |              1 |         64     |       1.5   |       91.171 |
| FRPE[C,practical] |      0.875 |              1 |         52.992 |       1.5   |       10.228 |
| FRPE[budget-free] |      0.55  |              1 |         50.167 |       2.025 |        8.754 |


## Limitations

- Finite arms; d in [1], K in [64], T in [512] (from the run rows); sigma = 0.25, ||f||_k = 1.5. [Corrected 2026-12-16: the earlier text 'd = 1 unless stated; T <= 1000' was a stale template.]
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
