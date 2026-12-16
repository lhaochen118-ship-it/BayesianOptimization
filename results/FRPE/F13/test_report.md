# FRPE/F13 - test report

**Status: PARTIAL** (crossover confirmed at T = 5e5; borderline at T = 2e5). The script's automatic label (FAIL) applied the F1 rule, which needs clean cells; F13 has none. See status.json → status_note.  (EXPLORATORY (screening))

**Hypothesis (frozen before the run).** Crossover (predicted from F10/F11 before the run): at C = 64 and T >= 2e5 FRPE-Med[KNOWN-CAP] has lower regret than FC[0] (paired 95% CI < 1), because FC[0] grows ~linearly under the plateau-target attack while FRPE-Med grows ~sqrt(T).

**Corruption model.** FREQ (primary: query-adaptive plateau-target), see config

**Primary metric.** cumulative regret; paired ratio vs FC[0]; clean ratio vs best clean

**Pass rule (frozen before the run).** descriptive (no gate)

**Runs.** 90 total, 0 failed; seeds: 10.

### Mean cumulative regret per cell (10 paired seeds)

|              |   FC[0] |   FRPE-Med[psi x1] |   GP-UCB |
|:-------------|--------:|-------------------:|---------:|
| (200000, 8)  |  3648.1 |             6263.8 |   6725.5 |
| (200000, 64) | 20930   |            15221.4 |  20611.2 |
| (500000, 64) | 52566.3 |            16510.1 |  51241.7 |

### Paired ratio FRPE-Med[psi x1] / FC[0] (corrupted cells; < 1 favours FRPE)

|      T |   C |   ratio |    lo |    hi |
|-------:|----:|--------:|------:|------:|
| 200000 |   8 |   1.717 | 0.864 | 4.994 |
| 200000 |  64 |   0.727 | 0.517 | 1.038 |
| 500000 |  64 |   0.314 | 0.229 | 0.46  |

### FRPE diagnostics (all cells)

| policy           |   coverage |   opt_retained |   final_active |   last_nmin |   last_width |
|:-----------------|-----------:|---------------:|---------------:|------------:|-------------:|
| FRPE-Med[psi x1] |          1 |              1 |          2.567 |       26212 |        7.408 |


## Limitations

- Finite arms; d in [1], K in [32], T in [200000, 500000] (from the run rows); sigma = 0.25, ||f||_k = 1.5. [Corrected 2026-12-16: the earlier text 'd = 1 unless stated; T <= 1000' was a stale template.]
- RGP-PE uses upstream practical defaults (beta = 4, b = 0.1, psi = 0.5) with C = count: its theory is for ADD.

## Next jobs allowed

- see reports/FRPE_RESEARCH_LOG_AND_HANDOFF.md
