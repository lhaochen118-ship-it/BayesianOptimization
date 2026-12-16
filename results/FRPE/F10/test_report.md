# FRPE/F10 - test report

**Status: FAIL**  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** Long-horizon mechanism diagnostic (T = 1e4, 5e4; K = 32): once n_min grows, FRPE[C,KNOWN-CAP] beats FC[0] under in-plateau corruption (C = 8, 64) and its clean regret approaches the best clean baseline.

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** descriptive (no gate)

**Runs.** 360 total, 0 failed; seeds: 10.

### Mean cumulative regret per cell (10 paired seeds)

|             |   FC[0] |   FC{u}[0] |   FRPE[C,KNOWN-CAP] |   FRPE[C,practical] |   GP-UCB |   RGP-PE[C,practical] |
|:------------|--------:|-----------:|--------------------:|--------------------:|---------:|----------------------:|
| (10000, 0)  |    92.5 |       92.4 |              1099   |               195.3 |     90.2 |                2864.6 |
| (10000, 8)  |   776.9 |      915.4 |              6639.7 |              1490.3 |    895.5 |                3372.3 |
| (10000, 64) |  1146.5 |     1158.4 |              6750.7 |              5934.6 |   1173.5 |                5625   |
| (50000, 0)  |   179.4 |      183.7 |              2179.2 |               346.8 |    167.6 |               12049.3 |
| (50000, 8)  |  1911.2 |     3269.3 |             15680.3 |              2009.8 |   3221.7 |               15412.9 |
| (50000, 64) |  5371.5 |     5369.9 |             27332.8 |             11078.8 |   5490   |               25674.4 |

### Paired ratio FRPE[C,KNOWN-CAP] / FC[0] (corrupted cells; < 1 favours FRPE)

|     T |   C |   ratio |    lo |     hi |
|------:|----:|--------:|------:|-------:|
| 10000 |   8 |   8.547 | 6.178 | 13.218 |
| 10000 |  64 |   5.888 | 4.624 |  7.453 |
| 50000 |   8 |   8.205 | 5.033 | 18.239 |
| 50000 |  64 |   5.089 | 4.023 |  6.616 |

### Clean regret: FRPE[C,KNOWN-CAP] (= cap 0 when C = 0) / best clean baseline

|            |   FRPE_clean_over_best_clean |
|:-----------|-----------------------------:|
| (10000, 0) |                       12.187 |
| (50000, 0) |                       13.005 |

### FRPE diagnostics (all cells)

| policy            |   coverage |   opt_retained |   final_active |   last_nmin |   last_width |
|:------------------|-----------:|---------------:|---------------:|------------:|-------------:|
| FRPE[C,KNOWN-CAP] |   1        |              1 |         17.85  |     435.833 |      102.472 |
| FRPE[C,practical] |   0.716667 |              1 |          5.817 |    2301.67  |        9.948 |


## Limitations

- Finite arms; d in [1], K in [32], T in [10000, 50000] (from the run rows); sigma = 0.25, ||f||_k = 1.5. [Corrected 2026-12-16: the earlier text 'd = 1 unless stated; T <= 1000' was a stale template.]
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
