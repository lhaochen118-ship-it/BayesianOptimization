# FRPE/F19 - test report

**Status: PASS** (auto-label overridden; see status_note in status.json)  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** D20 exploratory (frozen before the run): at d = 2, K = 64, FRPE-Med and the rc = 5 hybrid keep the d = 1 ordering: hybrid rc = 5 / FC[0] < 1 in corrupted cells at T = 2e5, and FRPE-Med coverage = 1.0.

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** descriptive (no gate)

**Runs.** 120 total, 0 failed; seeds: 10.

### Mean cumulative regret per cell (paired seeds; count in the Runs line)

|              |   FC[0] |   FRPE-Med[psi x1] |   HYB[FC0+Med,rho=0.25,rc=5] |
|:-------------|--------:|-------------------:|-----------------------------:|
| (50000, 8)   |  9209.6 |            13585.9 |                       3125.3 |
| (50000, 64)  | 13540.4 |            24632.1 |                       5948   |
| (200000, 8)  | 33954.8 |            17247.4 |                       6151.9 |
| (200000, 64) | 50198.6 |            47465.5 |                      20492.9 |

### Paired ratio FRPE-Med[psi x1] / FC[0] (corrupted cells; < 1 favours FRPE)

|      T |   C |   ratio |    lo |    hi |
|-------:|----:|--------:|------:|------:|
|  50000 |   8 |   1.475 | 0.932 | 3.113 |
|  50000 |  64 |   1.819 | 1.548 | 2.248 |
| 200000 |   8 |   0.508 | 0.286 | 1.412 |
| 200000 |  64 |   0.946 | 0.682 | 1.381 |

### FRPE diagnostics (all cells)

| policy           |   coverage |   opt_retained |   final_active |   last_nmin |   last_width |
|:-----------------|-----------:|---------------:|---------------:|------------:|-------------:|
| FRPE-Med[psi x1] |          1 |              1 |         10.425 |     14883.4 |       12.031 |


## Limitations

- Finite arms; d in [2], K in [64], T in [50000, 200000] (from the run rows); sigma = 0.25, ||f||_k = 1.5. [Corrected 2026-12-16: the earlier text 'd = 1 unless stated; T <= 1000' was a stale template.]
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
