# FRPE/S2 - test report

**Status: PASS**  (EXPLORATORY (smoke))

**Hypothesis (frozen before the run).** Replication-Dilution: |cbar_x|/sqrt(vbar_x) <= Z_rep C_x/sqrt(n_x) for all n_x, C_x (incl. C_x = 0, C_x = n_x, n_x = 1), heterogeneous corruption values, on the clean event |eps| <= N.

**Corruption model.** FREQ, one arm; corrupted values in-plateau, at the two envelope maximisers, mixed, huge (1e2..1e8)

**Primary metric.** max stat/bound

**Pass rule (frozen before the run).** zero violations over >= 10,000 cases including all-corrupted

**Runs.** 49770 total, 0 failed; seeds: 10.

| mode       |   cases |   max_ratio |   violations |   sharp_violations |
|:-----------|--------:|------------:|-------------:|-------------------:|
| argmax_A1  |    9954 |    0.695864 |            0 |                  0 |
| argmax_A2  |    9954 |    0.691379 |            0 |                  0 |
| huge       |    9954 |    0.106441 |            0 |                  0 |
| in_plateau |    9954 |    0.682871 |            0 |                  0 |
| mixed      |    9954 |    0.695743 |            0 |                  0 |

## Limitations

- Clean noise drawn uniformly inside the clean event (|eps| <= N), plus plateau-edge values; the lemma is deterministic given the clean event, so the noise law is irrelevant.

## Next jobs allowed

- S3-S8
