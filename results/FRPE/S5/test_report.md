# FRPE/S5 - test report

**Status: PASS**  (EXPLORATORY (smoke))

**Hypothesis (frozen before the run).** In-plateau corruption: the normalised aggregate bias |cbar|/sqrt(vbar) follows the C/sqrt(n) envelope (log-log slope in n between -0.75 and -0.25 for fixed C, n >= 2C).

**Corruption model.** FREQ, one arm, C corrupted out of n

**Primary metric.** stat vs Z_rep C/sqrt(n); log-log slope

**Pass rule (frozen before the run).** zero envelope violations and slope in [-0.75, -0.25] for every (a/L, C)

**Runs.** 1080 total, 0 failed; seeds: 20.

|   ratio |   C |   max_stat_over_bound |   violations |
|--------:|----:|----------------------:|-------------:|
|     0.1 |   1 |                0.0434 |            0 |
|     0.1 |   2 |                0.0434 |            0 |
|     0.1 |   4 |                0.0434 |            0 |
|     0.5 |   1 |                0.2169 |            0 |
|     0.5 |   2 |                0.2169 |            0 |
|     0.5 |   4 |                0.2169 |            0 |
|     0.9 |   1 |                0.3905 |            0 |
|     0.9 |   2 |                0.3905 |            0 |
|     0.9 |   4 |                0.3905 |            0 |

|   ratio |   C |   loglog_slope_vs_n |
|--------:|----:|--------------------:|
|     0.1 |   1 |                -0.5 |
|     0.1 |   2 |                -0.5 |
|     0.1 |   4 |                -0.5 |
|     0.5 |   1 |                -0.5 |
|     0.5 |   2 |                -0.5 |
|     0.5 |   4 |                -0.5 |
|     0.9 |   1 |                -0.5 |
|     0.9 |   2 |                -0.5 |
|     0.9 |   4 |                -0.5 |

## Limitations

- Single-arm aggregate (the lemma's object); the bandit-level effect is in F2/F3.

## Next jobs allowed

- F1-F3
