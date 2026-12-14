# A9 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** All branch-A methods run in O(K^2) per step (A2: O(K^3)) with no numerical failure.

**Corruption model.** FREQ

**Primary metric.** ms per step, peak memory

**Pass rule (frozen before the run).** PASS iff no failures and ms/step grows at most linearly in history size for every method

**Runs.** 84 total, 0 failed; seeds: 3.

## Runtime (single process, K = 64)

| policy | T | ms_per_step | peak_MB |
|---|---|---|---|
| A2[0] | 128 | 0.762 | 0.622 |
| A2[0] | 256 | 1.09 | 0.698 |
| A2[0] | 512 | 0.814 | 0.83 |
| A2[0] | 1024 | 0.888 | 1.1 |
| FC[0] | 128 | 0.231 | 0.487 |
| FC[0] | 256 | 0.285 | 0.543 |
| FC[0] | 512 | 0.206 | 0.666 |
| FC[0] | 1024 | 0.242 | 0.913 |
| FC[oracle] | 128 | 0.226 | 0.576 |
| FC[oracle] | 256 | 0.293 | 0.708 |
| FC[oracle] | 512 | 0.253 | 0.875 |
| FC[oracle] | 1024 | 0.238 | 1.15 |
| GP-UCB | 128 | 0.174 | 0.456 |
| GP-UCB | 256 | 0.207 | 0.501 |
| GP-UCB | 512 | 0.147 | 0.612 |
| GP-UCB | 1024 | 0.176 | 0.832 |
| MS-FRCGP | 128 | 0.43 | 0.352 |
| MS-FRCGP | 256 | 0.484 | 0.665 |
| MS-FRCGP | 512 | 0.385 | 1.04 |
| MS-FRCGP | 1024 | 0.449 | 1.47 |
| MS-FRCGP{u} | 128 | 0.398 | 0.35 |
| MS-FRCGP{u} | 256 | 0.395 | 0.617 |
| MS-FRCGP{u} | 512 | 0.344 | 0.929 |
| MS-FRCGP{u} | 1024 | 0.408 | 1.3 |
| RGP-PE[oracle] | 128 | 0.23 | 0.692 |
| RGP-PE[oracle] | 256 | 0.268 | 0.734 |
| RGP-PE[oracle] | 512 | 0.503 | 0.857 |
| RGP-PE[oracle] | 1024 | 0.769 | 1.08 |

log-log slope of ms/step in T: {"A2[0]": 0.025, "FC[0]": -0.027, "FC[oracle]": 0.002, "GP-UCB": -0.046, "MS-FRCGP": -0.014, "MS-FRCGP{u}": -0.01, "RGP-PE[oracle]": 0.614}

## Limitations

- Single machine (container CPU); absolute times are machine-specific.

## Next jobs allowed

- -
