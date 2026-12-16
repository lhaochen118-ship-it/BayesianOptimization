# FRPE/F6 - test report

**Status: INCONCLUSIVE**  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** Horizon/dimension scaling d in {1,2,6}, T in {300,1000}: FRPE regret slope and intervals reported.

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** descriptive (no gate)

**Runs.** 1440 total, 0 failed; seeds: 20.

### Mean cumulative regret per cell (20 paired seeds unless stated)

|                   |   FC[0] |   FC[C,ORACLE] |   FRPE[C,KNOWN-CAP] |   FRPE[C,practical] |   GP-UCB |   RGP-PE[C,practical] |
|:------------------|--------:|---------------:|--------------------:|--------------------:|---------:|----------------------:|
| (64, 1, 300, 0)   |    21.4 |           21.4 |               160.5 |                43.7 |     20.4 |                 145.5 |
| (64, 1, 300, 4)   |    61.1 |          218.4 |               189.7 |               188.1 |     60.1 |                 151.4 |
| (64, 1, 1000, 0)  |    35.7 |           35.7 |               264.8 |                62.7 |     35.4 |                 382.1 |
| (64, 1, 1000, 4)  |   119.3 |          727.2 |               410.6 |               309.4 |    113.9 |                 384.4 |
| (64, 2, 300, 0)   |    62.2 |           62.2 |               203.5 |                94.6 |     59.1 |                 234.1 |
| (64, 2, 300, 4)   |   123.5 |          232.2 |               210.7 |               203.5 |    126.5 |                 234.1 |
| (64, 2, 1000, 0)  |   107.4 |          107.4 |               424.5 |               140.5 |    104.2 |                 721.4 |
| (64, 2, 1000, 4)  |   278.1 |          775.5 |               515.6 |               424.5 |    250.2 |                 737.5 |
| (128, 6, 300, 0)  |   142.7 |          142.7 |               169.7 |               147.7 |    141.1 |                 172.7 |
| (128, 6, 300, 4)  |   147.8 |          183.5 |               170.1 |               168.9 |    148   |                 172.7 |
| (128, 6, 1000, 0) |   340.6 |          340.6 |               375.2 |               281.7 |    331.7 |                 577.7 |
| (128, 6, 1000, 4) |   346.3 |          615.9 |               421.5 |               370.5 |    339.9 |                 577.7 |

### Paired ratio FRPE[C,KNOWN-CAP] / FC[0] (corrupted cells; < 1 favours FRPE)

|   K |   d |    T |   C |   ratio |    lo |    hi |
|----:|----:|-----:|----:|--------:|------:|------:|
|  64 |   1 |  300 |   4 |   3.107 | 2.498 | 3.961 |
|  64 |   1 | 1000 |   4 |   3.44  | 2.641 | 4.568 |
|  64 |   2 |  300 |   4 |   1.706 | 1.591 | 1.834 |
|  64 |   2 | 1000 |   4 |   1.854 | 1.624 | 2.2   |
| 128 |   6 |  300 |   4 |   1.15  | 1.109 | 1.199 |
| 128 |   6 | 1000 |   4 |   1.217 | 1.089 | 1.358 |

### Clean regret: FRPE[C,KNOWN-CAP] (= cap 0 when C = 0) / best clean baseline

|                   |   FRPE_clean_over_best_clean |
|:------------------|-----------------------------:|
| (64, 1, 300, 0)   |                        7.859 |
| (64, 1, 1000, 0)  |                        7.486 |
| (64, 2, 300, 0)   |                        3.445 |
| (64, 2, 1000, 0)  |                        4.074 |
| (128, 6, 300, 0)  |                        1.203 |
| (128, 6, 1000, 0) |                        1.131 |

### FRPE diagnostics (all cells)

| policy            |   coverage |   opt_retained |   final_active |   last_nmin |   last_width |
|:------------------|-----------:|---------------:|---------------:|------------:|-------------:|
| FRPE[C,KNOWN-CAP] |   1        |              1 |         80.5   |       1.6   |       54.86  |
| FRPE[C,practical] |   0.508333 |              1 |         48.167 |       7.854 |        6.239 |


## Limitations

- Finite arms; d in [1, 2, 6], K in [64, 128], T in [300, 1000] (from the run rows); sigma = 0.25, ||f||_k = 1.5. [Corrected 2026-12-16: the earlier text 'd = 1 unless stated; T <= 1000' was a stale template.]
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
