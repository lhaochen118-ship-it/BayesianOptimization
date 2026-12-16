# FRPE/F18 - test report

**Status: WEAK-NEG** (auto-label overridden; see status_note in status.json)  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** D19 (frozen before the run): with 60 seeds total (F16 seeds 0-29 + 30-59), D15 / FC[0] at rbf T = 2e5, C = 8 has CI upper <= 1.5; also report the median ratio and P(policy < FC[0]).

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** descriptive (no gate)

**Runs.** 120 total, 0 failed; seeds: 30.

### Mean cumulative regret per cell (paired seeds; count in the Runs line)

|   C |   FC[0] |   FRPE-Med[psi x1] |   HYB[FC0+Med,rho=0.25,rc=1,ra=5] |   HYB[FC0+Med,rho=0.25,rc=5] |
|----:|--------:|-------------------:|----------------------------------:|-----------------------------:|
|   8 |  5842.5 |             6553.7 |                            5180.5 |                       2484.5 |

### Paired ratio FRPE-Med[psi x1] / FC[0] (corrupted cells; < 1 favours FRPE)

|   C |   ratio |   lo |    hi |
|----:|--------:|-----:|------:|
|   8 |   1.122 | 0.62 | 2.756 |

### FRPE diagnostics (all cells)

| policy           |   coverage |   opt_retained |   final_active |   last_nmin |   last_width |
|:-----------------|-----------:|---------------:|---------------:|------------:|-------------:|
| FRPE-Med[psi x1] |          1 |              1 |          2.533 |       20283 |        6.537 |


## Limitations

- Finite arms; d in [1], K in [32], T in [200000] (from the run rows); sigma = 0.25, ||f||_k = 1.5. [Corrected 2026-12-16: the earlier text 'd = 1 unless stated; T <= 1000' was a stale template.]
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
