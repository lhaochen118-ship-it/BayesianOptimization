# FRPE/F7 - test report

**Status: PASS**  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** Budget-free cap: C_cap(T) is computable from public constants; covered cells (C_true <= C_cap) keep confidence coverage.

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** every covered cell keeps coverage

**Runs.** 1440 total, 0 failed; seeds: 30.

### Mean cumulative regret per cell (30 paired seeds)

|                       |   FC[0] |   FRPE[budget-free] |   FRPE[cap=0] |   GP-UCB |
|:----------------------|--------:|--------------------:|--------------:|---------:|
| ('matern32', 512, 0)  |    50.4 |               179.4 |         179.4 |     48.6 |
| ('matern32', 512, 1)  |    54.9 |               179.4 |         179.4 |     55.8 |
| ('matern32', 512, 2)  |    81.6 |               179.4 |         179.4 |     89.8 |
| ('matern32', 2048, 0) |   111.2 |               837.8 |         837.8 |    107.4 |
| ('matern32', 2048, 1) |   110.8 |               837.8 |         837.8 |    110.8 |
| ('matern32', 2048, 2) |   144   |               837.8 |         837.8 |    157.9 |
| ('rbf', 512, 0)       |    27.6 |               168.8 |         168.8 |     28   |
| ('rbf', 512, 1)       |    46   |               168.8 |         168.8 |     50.7 |
| ('rbf', 512, 2)       |    60.2 |               169.3 |         169.3 |     65.4 |
| ('rbf', 2048, 0)      |    48.2 |               451.5 |         451.5 |     48.6 |
| ('rbf', 2048, 1)      |    67.2 |               451.5 |         451.5 |     72.3 |
| ('rbf', 2048, 2)      |    95.7 |               451.9 |         451.9 |     89.3 |

### FRPE diagnostics (all cells)

| policy            |   coverage |   opt_retained |   final_active |   last_nmin |   last_width |
|:------------------|-----------:|---------------:|---------------:|------------:|-------------:|
| FRPE[budget-free] |   0.636111 |              1 |         43.583 |       6.267 |        9.165 |
| FRPE[cap=0]       |   0.636111 |              1 |         43.583 |       6.267 |        9.165 |


## Limitations

- Finite arms; d in [1], K in [64], T in [512, 2048] (from the run rows); sigma = 0.25, ||f||_k = 1.5. [Corrected 2026-12-16: the earlier text 'd = 1 unless stated; T <= 1000' was a stale template.]
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
