# FRPE/F8 - test report

**Status: PASS**  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** FREQ count lower bound: a count-C, in-plateau, non-anticipating adversary makes the first C rounds uninformative, so max_j E R_T >= C Delta / 2 for every algorithm; realised count <= C; KL accounting KL(P_0||P_j) = Delta^2/(2 sigma^2) E_0[(N_j - C)_+].

**Corruption model.** FREQ (REP-valued, counted as FREQ rounds)

**Primary metric.** realised count; first-C-round identity across instances; max_j regret vs C Delta/2

**Pass rule (frozen before the run).** count <= C always; identical first-C actions; bound respected in every cell

**Runs.** 1440 total, 0 failed; seeds: 20.

|                         |     0 |     1 |   max_over_instances |   lower_bound_C_Delta_over_2 | respects_bound   |
|:------------------------|------:|------:|---------------------:|-----------------------------:|:-----------------|
| ('FC[0]', 128, 0)       |  1.85 |  2.05 |                 2.05 |                          0   | True             |
| ('FC[0]', 128, 1)       |  2    |  2.2  |                 2.2  |                          0.5 | True             |
| ('FC[0]', 128, 2)       |  2.85 |  2.9  |                 2.9  |                          1   | True             |
| ('FC[0]', 128, 4)       |  4.85 |  4.5  |                 4.85 |                          2   | True             |
| ('FC[0]', 256, 0)       |  2.15 |  2.2  |                 2.2  |                          0   | True             |
| ('FC[0]', 256, 1)       |  2.15 |  2.35 |                 2.35 |                          0.5 | True             |
| ('FC[0]', 256, 2)       |  2.9  |  2.95 |                 2.95 |                          1   | True             |
| ('FC[0]', 256, 4)       |  4.85 |  4.5  |                 4.85 |                          2   | True             |
| ('FC[0]', 512, 0)       |  2.6  |  2.25 |                 2.6  |                          0   | True             |
| ('FC[0]', 512, 1)       |  2.45 |  2.6  |                 2.6  |                          0.5 | True             |
| ('FC[0]', 512, 2)       |  3    |  3.05 |                 3.05 |                          1   | True             |
| ('FC[0]', 512, 4)       |  4.85 |  4.5  |                 4.85 |                          2   | True             |
| ('FRPE[cap=0]', 128, 0) | 21.75 | 31.6  |                31.6  |                          0   | True             |
| ('FRPE[cap=0]', 128, 1) | 21.75 | 31.6  |                31.6  |                          0.5 | True             |
| ('FRPE[cap=0]', 128, 2) | 21.75 | 31.6  |                31.6  |                          1   | True             |
| ('FRPE[cap=0]', 128, 4) | 21.75 | 31.6  |                31.6  |                          2   | True             |
| ('FRPE[cap=0]', 256, 0) | 21.75 | 32.45 |                32.45 |                          0   | True             |
| ('FRPE[cap=0]', 256, 1) | 21.75 | 32.45 |                32.45 |                          0.5 | True             |
| ('FRPE[cap=0]', 256, 2) | 21.75 | 32.45 |                32.45 |                          1   | True             |
| ('FRPE[cap=0]', 256, 4) | 21.75 | 32.45 |                32.45 |                          2   | True             |
| ('FRPE[cap=0]', 512, 0) | 22.5  | 32.45 |                32.45 |                          0   | True             |
| ('FRPE[cap=0]', 512, 1) | 22.5  | 32.45 |                32.45 |                          0.5 | True             |
| ('FRPE[cap=0]', 512, 2) | 22.5  | 32.45 |                32.45 |                          1   | True             |
| ('FRPE[cap=0]', 512, 4) | 22.5  | 32.45 |                32.45 |                          2   | True             |
| ('GP-UCB', 128, 0)      |  1.8  |  1.8  |                 1.8  |                          0   | True             |
| ('GP-UCB', 128, 1)      |  1.95 |  2.1  |                 2.1  |                          0.5 | True             |
| ('GP-UCB', 128, 2)      |  2.85 |  2.85 |                 2.85 |                          1   | True             |
| ('GP-UCB', 128, 4)      |  4.75 |  4.95 |                 4.95 |                          2   | True             |
| ('GP-UCB', 256, 0)      |  2.1  |  2.1  |                 2.1  |                          0   | True             |
| ('GP-UCB', 256, 1)      |  2.05 |  2.25 |                 2.25 |                          0.5 | True             |
| ('GP-UCB', 256, 2)      |  2.9  |  2.9  |                 2.9  |                          1   | True             |
| ('GP-UCB', 256, 4)      |  4.75 |  4.95 |                 4.95 |                          2   | True             |
| ('GP-UCB', 512, 0)      |  2.2  |  2.35 |                 2.35 |                          0   | True             |
| ('GP-UCB', 512, 1)      |  2.2  |  2.45 |                 2.45 |                          0.5 | True             |
| ('GP-UCB', 512, 2)      |  2.9  |  3    |                 3    |                          1   | True             |
| ('GP-UCB', 512, 4)      |  4.75 |  4.95 |                 4.95 |                          2   | True             |

## Limitations

- Two-instance (Le Cam) version only; no kernel-dependent (gamma) factor in the lower bound.
- Identity of first-C actions is checked for deterministic policies with common noise streams.

## Next jobs allowed

- T3 sharpening: a gamma-dependent FREQ lower bound (bump packing, M instances)
