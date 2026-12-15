# FRPE/S4 - test report

**Status: PASS**  (EXPLORATORY (smoke))

**Hypothesis (frozen before the run).** Clean epoch-wise confidence |mu_h - f| <= beta_h sd_h holds simultaneously over all arms and epochs in at least 1 - delta of runs (adaptive-across-epoch design).

**Corruption model.** CLEAN

**Primary metric.** fraction of runs with any uncovered (arm, epoch)

**Pass rule (frozen before the run).** <= delta = 0.1

**Runs.** 60 total, 0 failed; seeds: 30.

|   K |   max_ratio |   mean_beta |   epochs |
|----:|------------:|------------:|---------:|
|  32 |     3.19307 |     6.92038 |      227 |
|  64 |     3.53411 |     6.9155  |      212 |

## Limitations

- beta_h uses the computable design log det (>= clean log det).

## Next jobs allowed

- S5-S8
