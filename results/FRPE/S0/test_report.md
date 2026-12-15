# FRPE/S0 - test report

**Status: PASS**  (EXPLORATORY (smoke))

**Hypothesis (frozen before the run).** The FRPE epoch posterior (precision-aggregated P-IMQ pseudo-observations, 1000 repeated observations on 32 arms) equals the pinned upstream RobustConjugateGP posterior.

**Corruption model.** CLEAN (inside) and FREQ gross outliers (outside, |c| up to 1e4)

**Primary metric.** max |mean diff|, max |var diff| (upstream 1e-6 predictive jitter removed)

**Pass rule (frozen before the run).** mean diff < 1e-6 and var diff < 1e-9 for every seed and regime

**Runs.** 10 total, 0 failed; seeds: 5.

|   seed | regime   |   n_obs |   n_outside_plateau |   max_abs_mean_diff |   max_abs_var_diff |
|-------:|:---------|--------:|--------------------:|--------------------:|-------------------:|
|      0 | inside   |    1000 |                   0 |         8.2212e-14  |        3.55271e-15 |
|      0 | outside  |    1000 |                  60 |         1.92041e-13 |        2.33147e-15 |
|      1 | inside   |    1000 |                   0 |         1.61593e-13 |        4.10783e-15 |
|      1 | outside  |    1000 |                  60 |         7.43849e-14 |        2.77556e-15 |
|      2 | inside   |    1000 |                   0 |         9.19265e-14 |        3.44169e-15 |
|      2 | outside  |    1000 |                  60 |         1.13243e-13 |        2.9976e-15  |
|      3 | inside   |    1000 |                   0 |         1.5965e-13  |        4.55191e-15 |
|      3 | outside  |    1000 |                  60 |         1.15519e-13 |        3.33067e-15 |
|      4 | inside   |    1000 |                   0 |         3.36953e-13 |        3.9968e-15  |
|      4 | outside  |    1000 |                  60 |         1.64257e-13 |        3.66374e-15 |

## Limitations

- Fixed hyperparameters, zero prior mean, no outcome transform (as in results/checks).

## Next jobs allowed

- S1-S8
