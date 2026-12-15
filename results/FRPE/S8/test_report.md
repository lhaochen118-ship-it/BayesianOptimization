# FRPE/S8 - test report

**Status: PASS**  (EXPLORATORY (smoke))

**Hypothesis (frozen before the run).** FRPE trajectories are bit-identical when logger metadata (clean value, noise, mask, c) is scrambled, and no Logger/FiniteEnv is reachable from the policy object graph.

**Corruption model.** FREQ query-adaptive C=2

**Primary metric.** trajectory identity, reachability

**Pass rule (frozen before the run).** identical and unreachable for every seed

**Runs.** 5 total, 0 failed; seeds: 5.

|   seed | identical   | logger_reachable   |
|-------:|:------------|:-------------------|
|      0 | True        | False              |
|      1 | True        | False              |
|      2 | True        | False              |
|      3 | True        | False              |
|      4 | True        | False              |

## Limitations


## Next jobs allowed

- F1
