# FRPE/S6 - test report

**Status: PASS**  (EXPLORATORY (smoke))

**Hypothesis (frozen before the run).** Far outliers (a/L >= 2): no silent numerical failure; influence within the envelope and far below it.

**Corruption model.** FREQ, one arm, C corrupted out of n

**Primary metric.** stat vs Z_rep C/sqrt(n); log-log slope

**Pass rule (frozen before the run).** all values finite and zero envelope violations

**Runs.** 1800 total, 0 failed; seeds: 20.

|     ratio |   C |   max_stat_over_bound |   violations |
|----------:|----:|----------------------:|-------------:|
|     2     |   1 |                0.2675 |            0 |
|     2     |   2 |                0.2657 |            0 |
|     2     |   4 |                0.2664 |            0 |
|    10     |   1 |                0.1247 |            0 |
|    10     |   2 |                0.1244 |            0 |
|    10     |   4 |                0.1246 |            0 |
|   100     |   1 |                0.1081 |            0 |
|   100     |   2 |                0.1081 |            0 |
|   100     |   4 |                0.1081 |            0 |
| 10000     |   1 |                0.1064 |            0 |
| 10000     |   2 |                0.1064 |            0 |
| 10000     |   4 |                0.1064 |            0 |
|     1e+08 |   1 |                0.1064 |            0 |
|     1e+08 |   2 |                0.1064 |            0 |
|     1e+08 |   4 |                0.1064 |            0 |

|     ratio |   C |   loglog_slope_vs_n |
|----------:|----:|--------------------:|
|     2     |   1 |              -0.578 |
|     2     |   2 |              -0.6   |
|     2     |   4 |              -0.637 |
|    10     |   1 |              -0.587 |
|    10     |   2 |              -0.611 |
|    10     |   4 |              -0.646 |
|   100     |   1 |              -0.587 |
|   100     |   2 |              -0.612 |
|   100     |   4 |              -0.647 |
| 10000     |   1 |              -0.587 |
| 10000     |   2 |              -0.612 |
| 10000     |   4 |              -0.647 |
|     1e+08 |   1 |              -0.587 |
|     1e+08 |   2 |              -0.612 |
|     1e+08 |   4 |              -0.647 |

## Limitations

- Single-arm aggregate (the lemma's object); the bandit-level effect is in F2/F3.

## Next jobs allowed

- F1-F3
