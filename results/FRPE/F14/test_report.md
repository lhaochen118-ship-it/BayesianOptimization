# FRPE/F14 - test report

**Status: INCONCLUSIVE**  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** D11 hybrid (FC[0] restricted to an FRPE-Med certified active set, certifier on a fraction rho of rounds): regret within 1.5x of FC[0] on the F10/F11 cells (compare with results/FRPE/F10-F11 rows, same seeds), while F12 shows lock-out escape.

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** descriptive (no gate)

**Runs.** 120 total, 0 failed; seeds: 10.

### Mean cumulative regret per cell (10 paired seeds)

|             |   HYB[FC0+Med,rho=0.1] |   HYB[FC0+Med,rho=0.25] |
|:------------|-----------------------:|------------------------:|
| (10000, 0)  |                  308.7 |                   519.8 |
| (10000, 8)  |                 1015.5 |                  1765.3 |
| (10000, 64) |                 1366.4 |                  2578.6 |
| (50000, 0)  |                  787   |                   945.7 |
| (50000, 8)  |                 2436.9 |                  3361.3 |
| (50000, 64) |                 5040.3 |                  6887.8 |


## Limitations

- Finite arms; d in [1], K in [32], T in [10000, 50000] (from the run rows); sigma = 0.25, ||f||_k = 1.5. [Corrected 2026-12-16: the earlier text 'd = 1 unless stated; T <= 1000' was a stale template.]
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
