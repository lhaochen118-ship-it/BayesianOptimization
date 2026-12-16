# FRPE/F11 - test report

**Status: FAIL**  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** Root-cause fix (D10): replacing the P-IMQ weighted mean by the per-arm median with an exact order-statistics width shrinks the corruption constant from Z_rep ~ 25 to ~ 2, so FRPE-Med keeps coverage and beats FRPE[C,KNOWN-CAP] in corrupted cells; whether it beats FC[0] is the open question.

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** descriptive (no gate)

**Runs.** 240 total, 0 failed; seeds: 10.

### Mean cumulative regret per cell (10 paired seeds)

|             |   FC[0] |   FRPE-Med[psi x1] |   FRPE-Med[psi x8] |   GP-UCB |
|:------------|--------:|-------------------:|-------------------:|---------:|
| (10000, 0)  |    92.5 |              893.2 |              898.7 |     90.2 |
| (10000, 8)  |   776.9 |             2743   |             2743   |    895.5 |
| (10000, 64) |  1146.5 |             5158.4 |             5158.4 |   1173.5 |
| (50000, 0)  |   179.4 |             1571.6 |             1578.7 |    167.6 |
| (50000, 8)  |  1911.2 |             4843.3 |             4821.8 |   3221.7 |
| (50000, 64) |  5371.5 |            10707.7 |            10707.7 |   5490   |

### Paired ratio FRPE-Med[psi x1] / FC[0] (corrupted cells; < 1 favours FRPE)

|     T |   C |   ratio |    lo |    hi |
|------:|----:|--------:|------:|------:|
| 10000 |   8 |   3.531 | 2.467 | 5.625 |
| 10000 |  64 |   4.499 | 3.535 | 5.735 |
| 50000 |   8 |   2.534 | 1.609 | 5.553 |
| 50000 |  64 |   1.993 | 1.561 | 2.685 |

### Clean regret: FRPE-Med[psi x1] (= cap 0 when C = 0) / best clean baseline

|            |   FRPE_clean_over_best_clean |
|:-----------|-----------------------------:|
| (10000, 0) |                        9.905 |
| (50000, 0) |                        9.379 |

### FRPE diagnostics (all cells)

| policy           |   coverage |   opt_retained |   final_active |   last_nmin |   last_width |
|:-----------------|-----------:|---------------:|---------------:|------------:|-------------:|
| FRPE-Med[psi x1] |          1 |              1 |          7.617 |     1061.53 |       10.871 |
| FRPE-Med[psi x8] |          1 |              1 |          7.65  |     1075.07 |       10.865 |


## Limitations

- Finite arms; d in [1], K in [32], T in [10000, 50000] (from the run rows); sigma = 0.25, ||f||_k = 1.5. [Corrected 2026-12-16: the earlier text 'd = 1 unless stated; T <= 1000' was a stale template.]
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
