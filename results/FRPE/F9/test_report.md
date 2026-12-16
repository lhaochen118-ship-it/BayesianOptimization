# FRPE/F9 - test report

**Status: PASS**  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** Runtime/numerical scaling with K: time and failure rate logged.

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** no failures

**Runs.** 160 total, 0 failed; seeds: 10.

### Mean cumulative regret per cell (10 paired seeds)

|          |   A2[C,ORACLE] |   FC[0] |   FRPE[C,KNOWN-CAP] |   GP-UCB |
|:---------|---------------:|--------:|--------------------:|---------:|
| (32, 2)  |          413.3 |    69.8 |               228.1 |     73.6 |
| (64, 2)  |          374.1 |    58.7 |               196.4 |     69.4 |
| (128, 2) |          438.9 |    58.3 |               236.6 |     50.1 |
| (256, 2) |          400.3 |    56.5 |               212.4 |     56.6 |

### Paired ratio FRPE[C,KNOWN-CAP] / FC[0] (corrupted cells; < 1 favours FRPE)

|   K |   C |   ratio |    lo |    hi |
|----:|----:|--------:|------:|------:|
|  32 |   2 |   3.268 | 2.475 | 4.536 |
|  64 |   2 |   3.348 | 2.132 | 5.605 |
| 128 |   2 |   4.059 | 2.907 | 5.723 |
| 256 |   2 |   3.762 | 2.678 | 5.771 |

### FRPE diagnostics (all cells)

| policy            |   coverage |   opt_retained |   final_active |   last_nmin |   last_width |
|:------------------|-----------:|---------------:|---------------:|------------:|-------------:|
| FRPE[C,KNOWN-CAP] |          1 |              1 |            120 |           2 |       42.278 |


## Limitations

- Finite arms; d in [1], K in [32, 64, 128, 256], T in [512] (from the run rows); sigma = 0.25, ||f||_k = 1.5. [Corrected 2026-12-16: the earlier text 'd = 1 unless stated; T <= 1000' was a stale template.]
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
