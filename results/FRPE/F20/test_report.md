# FRPE/F20 - test report

**Status: INCONCLUSIVE**  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** D21 (frozen before the run): full-horizon certifier budget (cf=1) lowers corrupted-cell regret of the rc=5 and D15 hybrids vs the same hybrids in F16 (seeds 0-9), at a clean cost <= 1.2x of the same hybrid.

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** descriptive (no gate)

**Runs.** 80 total, 0 failed; seeds: 20.

### Mean cumulative regret per cell (20 paired seeds unless stated)

|             |   HYB[FC0+Med,rho=0.25,rc=1,ra=5,cf=1] |   HYB[FC0+Med,rho=0.25,rc=5,cf=1] |
|:------------|---------------------------------------:|----------------------------------:|
| (50000, 0)  |                                  379.6 |                             596.2 |
| (50000, 8)  |                                 1545.5 |                            1938.3 |
| (50000, 64) |                                 4893.9 |                            4762   |
| (200000, 8) |                                 4124.1 |                            2581.1 |


## Limitations

- Finite arms, d = 1 unless stated; T <= 1000; sigma = 0.25, ||f||_k = 1.5.
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
