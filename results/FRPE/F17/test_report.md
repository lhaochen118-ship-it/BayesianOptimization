# FRPE/F17 - test report

**Status: WEAK-NEG (frozen rule not met; diagnostic hypothesis confirmed)** (auto-label overridden; see status_note in status.json)  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** D17/D18 (frozen before the run): some (rc, ra) or donation variant reaches clean ratio <= 2 vs FC[0] at T = 5e4 AND corrupted-cell CI upper <= 1.0 in every corrupted cell (FC[0] rows: F16 seeds 0-9). Diagnostic: D15 alarm fires late or never in a large share of corrupted seeds.

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** descriptive (no gate)

**Runs.** 400 total, 0 failed; seeds: 10.

### Mean cumulative regret per cell (paired seeds; count in the Runs line)

|              |   HYB[FC0+Med,rho=0.25,rc=1,ra=10] |   HYB[FC0+Med,rho=0.25,rc=1,ra=5,dn=4] |   HYB[FC0+Med,rho=0.25,rc=1,ra=5] |   HYB[FC0+Med,rho=0.25,rc=2,ra=10] |   HYB[FC0+Med,rho=0.25,rc=2,ra=5] |   HYB[FC0+Med,rho=0.25,rc=3,ra=10] |   HYB[FC0+Med,rho=0.25,rc=3,ra=5] |   HYB[FC0+Med,rho=0.25,rc=5,dn=4] |
|:-------------|-----------------------------------:|---------------------------------------:|----------------------------------:|-----------------------------------:|----------------------------------:|-----------------------------------:|----------------------------------:|----------------------------------:|
| (50000, 0)   |                              369.7 |                                  379.1 |                             371   |                              449   |                             451.2 |                              504.2 |                             503.9 |                             625.6 |
| (50000, 8)   |                             1545.5 |                                 1545.5 |                            1545.5 |                             1929.4 |                            1929.4 |                             1757.5 |                            1757.5 |                            1938.3 |
| (50000, 64)  |                             4893.9 |                                 4893.9 |                            4893.9 |                             4494.4 |                            4465.8 |                             4736.1 |                            4298.9 |                            4762   |
| (200000, 8)  |                             4124.1 |                                 4124.1 |                            4124.1 |                             2870.5 |                            2870.5 |                             2619.1 |                            2615.7 |                            2581.1 |
| (500000, 64) |                            33752.3 |                                33762.4 |                           34086.2 |                            25971.3 |                           27156.9 |                            22619.2 |                           24095.9 |                           17437.9 |


## Limitations

- Finite arms; d in [1], K in [32], T in [50000, 200000, 500000] (from the run rows); sigma = 0.25, ||f||_k = 1.5. [Corrected 2026-12-16: the earlier text 'd = 1 unless stated; T <= 1000' was a stale template.]
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
