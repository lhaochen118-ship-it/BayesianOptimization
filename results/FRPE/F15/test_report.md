# FRPE/F15 - test report

**Status: INCONCLUSIVE**  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** D11 hybrid with decaying certification share (rho_t = min(0.25, 5/sqrt(t))): clean overhead vs FC[0] smaller than the constant-rho hybrid (F14) while corrupted cells stay within 1.5x of FC[0].

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** descriptive (no gate)

**Runs.** 60 total, 0 failed; seeds: 10.

### Mean cumulative regret per cell (10 paired seeds)

|             |   HYB[FC0+Med,rho=0.25,rc=5] |
|:------------|-----------------------------:|
| (10000, 0)  |                        292.9 |
| (10000, 8)  |                        989.4 |
| (10000, 64) |                       1381.3 |
| (50000, 0)  |                        576.6 |
| (50000, 8)  |                       1850.6 |
| (50000, 64) |                       4175.4 |


## Limitations

- Finite arms; d in [1], K in [32], T in [10000, 50000] (from the run rows); sigma = 0.25, ||f||_k = 1.5. [Corrected 2026-12-16: the earlier text 'd = 1 unless stated; T <= 1000' was a stale template.]
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
