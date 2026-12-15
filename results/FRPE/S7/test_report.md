# FRPE/S7 - test report

**Status: PASS**  (EXPLORATORY (smoke))

**Hypothesis (frozen before the run).** Rare-switching invariants: n_min >= ceil(l psi); switches <= 2 gamma_l/ln eta; distinct <= switches+1; epoch length <= l(1+|S|psi)+|S|; nested active sets; epoch plan fixed before its rewards.

**Corruption model.** CLEAN/FREQ (query-adaptive, C=2)

**Primary metric.** invariant checks

**Pass rule (frozen before the run).** all hold

**Runs.** 40 total, 0 failed; seeds: 5.

|                  |   n_min |   n_min_ok |   switch_ok |   distinct_ok |   len_ok |   nested_ok |
|:-----------------|--------:|-----------:|------------:|--------------:|---------:|------------:|
| (32, 1.5, False) |       1 |          1 |           1 |             1 |        1 |           1 |
| (32, 1.5, True)  |       1 |          1 |           1 |             1 |        1 |           1 |
| (32, 2.0, False) |       1 |          1 |           1 |             1 |        1 |           1 |
| (32, 2.0, True)  |       1 |          1 |           1 |             1 |        1 |           1 |
| (64, 1.5, False) |       1 |          1 |           1 |             1 |        1 |           1 |
| (64, 1.5, True)  |       1 |          1 |           1 |             1 |        1 |           1 |
| (64, 2.0, False) |       1 |          1 |           1 |             1 |        1 |           1 |
| (64, 2.0, True)  |       1 |          1 |           1 |             1 |        1 |           1 |

## Limitations

- Plan independence is enforced by construction (plan computed at epoch start, observe() asserts the planned arm); the scramble run perturbs current-epoch rewards.

## Next jobs allowed

- F1
