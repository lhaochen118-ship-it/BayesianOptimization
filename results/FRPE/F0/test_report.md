# FRPE/F0 - test report

**Status: PASS**  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** Baselines reproduce reference behaviour: all run without failures; GP-UCB clean regret is sublinear (R(512)/R(256) < 2); RGP-PE and FS-Alg1 run under their own ADD model.

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** GP-UCB R(512)/R(256) < 2, no failures

**Runs.** 600 total, 0 failed; seeds: 20.

### Mean cumulative regret per cell (20 paired seeds unless stated)

|                                 |   FC[0] |   FRPE[C,KNOWN-CAP] |   FS-Alg1[C,ORACLE] |   GP-UCB |   RGP-PE[C,practical] |
|:--------------------------------|--------:|--------------------:|--------------------:|---------:|----------------------:|
| (256, 0, 0.0, 'clean')          |    19.9 |               115   |                30.7 |     18.8 |                 129   |
| (256, 4, 0.5, 'plateau_target') |    56.4 |               122.3 |                78.7 |     58.1 |                 134.9 |
| (256, 8, 0.0, 'add')            |    44.9 |               123.1 |               105.9 |     47.8 |                 138.7 |
| (512, 0, 0.0, 'clean')          |    26.9 |               167.2 |                44.5 |     26.4 |                 220.4 |
| (512, 4, 0.5, 'plateau_target') |    87.5 |               197.4 |               118.1 |     87.6 |                 226.5 |
| (512, 8, 0.0, 'add')            |    59.6 |               212.1 |               171.1 |     60.8 |                 235.2 |

### Paired ratio FRPE[C,KNOWN-CAP] / FC[0] (corrupted cells; < 1 favours FRPE)

|   T |   C |   r | adversary      |   ratio |    lo |    hi |
|----:|----:|----:|:---------------|--------:|------:|------:|
| 256 |   4 | 0.5 | plateau_target |   2.167 | 1.642 | 2.932 |
| 256 |   8 | 0   | add            |   2.742 | 2.244 | 3.265 |
| 512 |   4 | 0.5 | plateau_target |   2.257 | 1.82  | 2.912 |
| 512 |   8 | 0   | add            |   3.559 | 3.013 | 4.186 |

### Clean regret: FRPE[C,KNOWN-CAP] (= cap 0 when C = 0) / best clean baseline

|                        |   FRPE_clean_over_best_clean |
|:-----------------------|-----------------------------:|
| (256, 0, 0.0, 'clean') |                        6.116 |
| (512, 0, 0.0, 'clean') |                        6.335 |

### FRPE diagnostics (all cells)

| policy            |   coverage |   opt_retained |   final_active |   last_nmin |   last_width |
|:------------------|-----------:|---------------:|---------------:|------------:|-------------:|
| FRPE[C,KNOWN-CAP] |          1 |              1 |         56.783 |       1.767 |       89.759 |


## Limitations

- Finite arms; d in [1], K in [64], T in [256, 512] (from the run rows); sigma = 0.25, ||f||_k = 1.5. [Corrected 2026-12-16: the earlier text 'd = 1 unless stated; T <= 1000' was a stale template.]
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
