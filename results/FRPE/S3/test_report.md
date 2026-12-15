# FRPE/S3 - test report

**Status: PASS**  (EXPLORATORY (smoke))

**Hypothesis (frozen before the run).** Individual sequential conditioning on (ytilde_i, v_i) equals the grouped precision-aggregated posterior (a_x = sum 1/v_i, b_x = sum ytilde_i/v_i).

**Corruption model.** heterogeneous v (1x to ~1e3x sigma^2)

**Primary metric.** max abs error of mean and covariance

**Pass rule (frozen before the run).** <= 1e-9 for all 1000 batches

**Runs.** 1000 total, 0 failed; seeds: 1.

|       |    batch |         K |         n |   mean_err |   cov_err |
|:------|---------:|----------:|----------:|-----------:|----------:|
| count | 1000     | 1000      | 1000      |   1000     |      1000 |
| mean  |  499.5   |   35.84   |  100.963  |      1e-12 |         0 |
| std   |  288.819 |   22.7426 |   56.9619 |      1e-12 |         0 |
| min   |    0     |    8      |    5      |      0     |         0 |
| 25%   |  249.75  |    8      |   50      |      0     |         0 |
| 50%   |  499.5   |   32      |  102.5    |      1e-12 |         0 |
| 75%   |  749.25  |   64      |  150      |      1e-12 |         0 |
| max   |  999     |   64      |  199      |      4e-12 |         0 |

## Limitations

- Values up to 100 in magnitude; rank-1 path without periodic refresh.

## Next jobs allowed

- S4
