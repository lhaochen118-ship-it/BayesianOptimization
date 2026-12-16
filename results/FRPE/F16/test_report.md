# FRPE/F16 - test report

**Status: PARTIAL (H1 PASS, H2 FAIL)** - auto-label overridden, see status_note in status.json and paired_ratios.csv  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** Confirmation (frozen before the run): H1 FRPE-Med / FC[0] paired 95% CI < 1 at T = 5e5, C = 64 on BOTH kernel families (rbf, matern32); H2 D15 triggered hybrid: corrupted-cell ratio vs FC[0] with CI upper <= 1.5 at T >= 5e4 and clean ratio <= 2 at T = 5e4.

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** descriptive (no gate)

**Runs.** 1440 total, 0 failed; seeds: 30.

### Mean cumulative regret per cell (30 paired seeds)

|                          |   FC[0] |   FRPE-Med[psi x1] |   HYB[FC0+Med,rho=0.25,rc=1,ra=5] |   HYB[FC0+Med,rho=0.25,rc=5] |
|:-------------------------|--------:|-------------------:|----------------------------------:|-----------------------------:|
| ('matern32', 50000, 0)   |   342   |             1614.6 |                             565.6 |                        830.4 |
| ('matern32', 50000, 8)   |  6439.7 |             7177   |                            4787   |                       3008.6 |
| ('matern32', 50000, 64)  |  6728.3 |            16097.2 |                            6027.2 |                       5372.6 |
| ('matern32', 200000, 8)  | 25536.2 |             8476.6 |                           14782   |                       4873.9 |
| ('matern32', 200000, 64) | 26269.6 |            23637   |                           20608.5 |                      16543.6 |
| ('matern32', 500000, 64) | 65184.7 |            24780.2 |                           47412.6 |                      24708.2 |
| ('rbf', 50000, 0)        |   152.9 |             1564.1 |                             352.8 |                        578.9 |
| ('rbf', 50000, 8)        |  2878.3 |             4920.2 |                            2181.9 |                       1971.3 |
| ('rbf', 50000, 64)       |  6194.5 |            10674.7 |                            5686.5 |                       4875.5 |
| ('rbf', 200000, 8)       |  6660.1 |             6154.8 |                            6291.7 |                       2610.3 |
| ('rbf', 200000, 64)      | 23253.7 |            15010.1 |                           17426.2 |                      15425.5 |
| ('rbf', 500000, 64)      | 58272.5 |            15966.1 |                           43849   |                      23229   |

### Paired ratio FRPE-Med[psi x1] / FC[0] (corrupted cells; < 1 favours FRPE)

| kernel   |      T |   C |   ratio |    lo |    hi |
|:---------|-------:|----:|--------:|------:|------:|
| matern32 |  50000 |   8 |   1.115 | 0.842 | 1.507 |
| matern32 |  50000 |  64 |   2.392 | 1.894 | 3.078 |
| matern32 | 200000 |   8 |   0.332 | 0.242 | 0.46  |
| matern32 | 200000 |  64 |   0.9   | 0.678 | 1.198 |
| matern32 | 500000 |  64 |   0.38  | 0.288 | 0.515 |
| rbf      |  50000 |   8 |   1.709 | 0.985 | 3.658 |
| rbf      |  50000 |  64 |   1.723 | 1.362 | 2.178 |
| rbf      | 200000 |   8 |   0.924 | 0.419 | 3.167 |
| rbf      | 200000 |  64 |   0.645 | 0.491 | 0.853 |
| rbf      | 500000 |  64 |   0.274 | 0.201 | 0.38  |

### Clean regret: FRPE-Med[psi x1] (= cap 0 when C = 0) / best clean baseline

|                        |   FRPE_clean_over_best_clean |
|:-----------------------|-----------------------------:|
| ('matern32', 50000, 0) |                        4.721 |
| ('rbf', 50000, 0)      |                       10.228 |

### FRPE diagnostics (all cells)

| policy           |   coverage |   opt_retained |   final_active |   last_nmin |   last_width |
|:-----------------|-----------:|---------------:|---------------:|------------:|-------------:|
| FRPE-Med[psi x1] |          1 |              1 |          4.044 |     20142.8 |        8.584 |


## Limitations

- Finite arms K=32, d=1; T up to 5e5; sigma=0.25, ||f||_k=1.5; plateau-target adversary.
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
