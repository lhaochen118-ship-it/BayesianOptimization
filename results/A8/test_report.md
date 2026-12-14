# A8 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** Under kernel misspecification (true Matern-1/2 or 3/2, model RBF) the robust methods keep their ranking; theory coverage may fail.

**Corruption model.** FREQ

**Primary metric.** cumulative regret and band coverage under misspecification

**Pass rule (frozen before the run).** Descriptive boundary test: PASS iff results are complete for every cell; the ranking and coverage are reported (no superiority claim).

**Runs.** 1280 total, 0 failed; seeds: 20.

## Interpretation

Under kernel misspecification (true Matern-1/2 or 3/2, model RBF) FC[0] / FC{u}[0] remain the best robust methods; MS-FRCGP is near-linear and MS-FRCGP{u} 2-4x worse than FC[0].

Descriptive boundary test (no superiority claim).

## Coverage under misspecification

| d | true_kind | T_c | policy | band_cov | robust_cov |
|---|---|---|---|---|---|
| 1 | matern12 | 0 | A2[0] | 0 | nan |
| 1 | matern12 | 0 | FC[0] | 0 | nan |
| 1 | matern12 | 0 | FC[oracle] | 0 | nan |
| 1 | matern12 | 0 | FC{u}[0] | 0 | nan |
| 1 | matern12 | 0 | GP-UCB | 0 | nan |
| 1 | matern12 | 0 | GP-UCB{u} | 0 | nan |
| 1 | matern12 | 0 | MS-FRCGP | nan | 1 |
| 1 | matern12 | 0 | MS-FRCGP{u} | nan | 0 |
| 1 | matern12 | 4 | A2[0] | 0 | nan |
| 1 | matern12 | 4 | FC[0] | 0 | nan |
| 1 | matern12 | 4 | FC[oracle] | 1 | nan |
| 1 | matern12 | 4 | FC{u}[0] | 0 | nan |
| 1 | matern12 | 4 | GP-UCB | 0 | nan |
| 1 | matern12 | 4 | GP-UCB{u} | 0 | nan |
| 1 | matern12 | 4 | MS-FRCGP | nan | 1 |
| 1 | matern12 | 4 | MS-FRCGP{u} | nan | 0 |
| 1 | matern32 | 0 | A2[0] | 0.6 | nan |
| 1 | matern32 | 0 | FC[0] | 0.6 | nan |
| 1 | matern32 | 0 | FC[oracle] | 0.6 | nan |
| 1 | matern32 | 0 | FC{u}[0] | 0.15 | nan |
| 1 | matern32 | 0 | GP-UCB | 0.2 | nan |
| 1 | matern32 | 0 | GP-UCB{u} | 0.15 | nan |
| 1 | matern32 | 0 | MS-FRCGP | nan | 1 |
| 1 | matern32 | 0 | MS-FRCGP{u} | nan | 0.55 |
| 1 | matern32 | 4 | A2[0] | 0.6 | nan |
| 1 | matern32 | 4 | FC[0] | 0.45 | nan |
| 1 | matern32 | 4 | FC[oracle] | 1 | nan |
| 1 | matern32 | 4 | FC{u}[0] | 0.1 | nan |
| 1 | matern32 | 4 | GP-UCB | 0 | nan |
| 1 | matern32 | 4 | GP-UCB{u} | 0 | nan |
| 1 | matern32 | 4 | MS-FRCGP | nan | 1 |
| 1 | matern32 | 4 | MS-FRCGP{u} | nan | 0.75 |
| 2 | matern12 | 0 | A2[0] | 0.4 | nan |
| 2 | matern12 | 0 | FC[0] | 0.4 | nan |
| 2 | matern12 | 0 | FC[oracle] | 0.4 | nan |
| 2 | matern12 | 0 | FC{u}[0] | 0.05 | nan |
| 2 | matern12 | 0 | GP-UCB | 0.25 | nan |
| 2 | matern12 | 0 | GP-UCB{u} | 0.05 | nan |
| 2 | matern12 | 0 | MS-FRCGP | nan | 1 |
| 2 | matern12 | 0 | MS-FRCGP{u} | nan | 0.15 |
| 2 | matern12 | 4 | A2[0] | 0.2 | nan |
| 2 | matern12 | 4 | FC[0] | 0.15 | nan |
| 2 | matern12 | 4 | FC[oracle] | 1 | nan |
| 2 | matern12 | 4 | FC{u}[0] | 0.1 | nan |
| 2 | matern12 | 4 | GP-UCB | 0 | nan |
| 2 | matern12 | 4 | GP-UCB{u} | 0 | nan |
| 2 | matern12 | 4 | MS-FRCGP | nan | 1 |
| 2 | matern12 | 4 | MS-FRCGP{u} | nan | 0.45 |
| 2 | matern32 | 0 | A2[0] | 0.9 | nan |
| 2 | matern32 | 0 | FC[0] | 0.9 | nan |
| 2 | matern32 | 0 | FC[oracle] | 0.9 | nan |
| 2 | matern32 | 0 | FC{u}[0] | 0.2 | nan |
| 2 | matern32 | 0 | GP-UCB | 0.85 | nan |
| 2 | matern32 | 0 | GP-UCB{u} | 0.2 | nan |
| 2 | matern32 | 0 | MS-FRCGP | nan | 1 |
| 2 | matern32 | 0 | MS-FRCGP{u} | nan | 0.95 |
| 2 | matern32 | 4 | A2[0] | 0.85 | nan |
| 2 | matern32 | 4 | FC[0] | 0.85 | nan |
| 2 | matern32 | 4 | FC[oracle] | 1 | nan |
| 2 | matern32 | 4 | FC{u}[0] | 0.2 | nan |
| 2 | matern32 | 4 | GP-UCB | 0 | nan |
| 2 | matern32 | 4 | GP-UCB{u} | 0 | nan |
| 2 | matern32 | 4 | MS-FRCGP | nan | 1 |
| 2 | matern32 | 4 | MS-FRCGP{u} | nan | 0.95 |

## Regret

| d | true_kind | budget | policy | n | mean | median | ci | ratio_vs_GP-UCB | ratio_ci_vs_GP-UCB | ratio_vs_GP-UCB{u} | ratio_ci_vs_GP-UCB{u} | ratio_vs_FC{u}[0] | ratio_ci_vs_FC{u}[0] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | matern12 | 0 | A2[0] | 20 | 51.6 | 41.9 | [42.9, 61.7] | 1.05 | [0.987, 1.11] | 0.99 | [0.897, 1.1] | 0.99 | [0.897, 1.1] |
| 1 | matern12 | 0 | FC[0] | 20 | 51.6 | 41.9 | [42.9, 61.7] | 1.05 | [0.987, 1.11] | 0.99 | [0.897, 1.1] | 0.99 | [0.897, 1.1] |
| 1 | matern12 | 0 | FC[oracle] | 20 | 51.6 | 41.9 | [42.9, 61.7] | 1.05 | [0.987, 1.11] | 0.99 | [0.897, 1.1] | 0.99 | [0.897, 1.1] |
| 1 | matern12 | 0 | FC{u}[0] | 20 | 52.2 | 44.8 | [43.4, 62.3] | 1.06 | [0.978, 1.14] | 1 | [1, 1] | None | None |
| 1 | matern12 | 0 | GP-UCB | 20 | 49.3 | 42.2 | [41.9, 57.6] | None | None | 0.945 | [0.88, 1.02] | 0.945 | [0.88, 1.02] |
| 1 | matern12 | 0 | GP-UCB{u} | 20 | 52.2 | 44.8 | [43.4, 62.3] | 1.06 | [0.978, 1.14] | None | None | 1 | [1, 1] |
| 1 | matern12 | 0 | MS-FRCGP | 20 | 266 | 250 | [232, 302] | 5.39 | [4.41, 6.52] | 5.09 | [4.03, 6.42] | 5.09 | [4.03, 6.42] |
| 1 | matern12 | 0 | MS-FRCGP{u} | 20 | 150 | 147 | [141, 159] | 3.04 | [2.59, 3.59] | 2.87 | [2.39, 3.48] | 2.87 | [2.39, 3.48] |
| 1 | matern12 | 4 | A2[0] | 20 | 55.6 | 48.4 | [47.2, 65.3] | 0.279 | [0.225, 0.347] | 0.294 | [0.245, 0.356] | 0.986 | [0.863, 1.13] |
| 1 | matern12 | 4 | FC[0] | 20 | 56.1 | 45.3 | [47.5, 66] | 0.281 | [0.224, 0.351] | 0.297 | [0.245, 0.36] | 0.994 | [0.869, 1.14] |
| 1 | matern12 | 4 | FC[oracle] | 20 | 259 | 252 | [227, 294] | 1.3 | [1.16, 1.45] | 1.37 | [1.28, 1.47] | 4.6 | [3.66, 5.81] |
| 1 | matern12 | 4 | FC{u}[0] | 20 | 56.4 | 49.2 | [46.8, 67.2] | 0.283 | [0.219, 0.363] | 0.298 | [0.236, 0.377] | None | None |
| 1 | matern12 | 4 | GP-UCB | 20 | 199 | 177 | [171, 231] | None | None | 1.05 | [0.96, 1.18] | 3.53 | [2.76, 4.58] |
| 1 | matern12 | 4 | GP-UCB{u} | 20 | 189 | 180 | [164, 216] | 0.948 | [0.849, 1.04] | None | None | 3.35 | [2.65, 4.24] |
| 1 | matern12 | 4 | MS-FRCGP | 20 | 260 | 242 | [227, 295] | 1.3 | [1.16, 1.46] | 1.37 | [1.28, 1.47] | 4.61 | [3.67, 5.82] |
| 1 | matern12 | 4 | MS-FRCGP{u} | 20 | 152 | 144 | [141, 163] | 0.761 | [0.671, 0.858] | 0.802 | [0.727, 0.887] | 2.69 | [2.23, 3.27] |
| 1 | matern32 | 0 | A2[0] | 20 | 33.3 | 34.7 | [30, 36.5] | 1.07 | [1.02, 1.12] | 1.13 | [1.07, 1.2] | 1.13 | [1.07, 1.2] |
| 1 | matern32 | 0 | FC[0] | 20 | 33.3 | 34.7 | [30, 36.5] | 1.07 | [1.02, 1.12] | 1.13 | [1.07, 1.2] | 1.13 | [1.07, 1.2] |
| 1 | matern32 | 0 | FC[oracle] | 20 | 33.3 | 34.7 | [30, 36.5] | 1.07 | [1.02, 1.12] | 1.13 | [1.07, 1.2] | 1.13 | [1.07, 1.2] |
| 1 | matern32 | 0 | FC{u}[0] | 20 | 29.5 | 29.3 | [26.2, 32.8] | 0.947 | [0.894, 0.994] | 1 | [1, 1] | None | None |
| 1 | matern32 | 0 | GP-UCB | 20 | 31.2 | 32.7 | [28.2, 34] | None | None | 1.06 | [1.01, 1.12] | 1.06 | [1.01, 1.12] |
| 1 | matern32 | 0 | GP-UCB{u} | 20 | 29.5 | 29.3 | [26.2, 32.8] | 0.947 | [0.894, 0.994] | None | None | 1 | [1, 1] |
| 1 | matern32 | 0 | MS-FRCGP | 20 | 213 | 204 | [184, 245] | 6.85 | [6.01, 7.7] | 7.23 | [6.3, 8.17] | 7.23 | [6.3, 8.17] |
| 1 | matern32 | 0 | MS-FRCGP{u} | 20 | 112 | 108 | [103, 121] | 3.58 | [3.27, 3.95] | 3.79 | [3.41, 4.22] | 3.79 | [3.41, 4.22] |
| 1 | matern32 | 4 | A2[0] | 20 | 34.5 | 36 | [31.3, 37.7] | 0.229 | [0.198, 0.266] | 0.24 | [0.206, 0.282] | 1.13 | [1.07, 1.2] |
| 1 | matern32 | 4 | FC[0] | 20 | 34 | 35.6 | [30.5, 37.6] | 0.225 | [0.196, 0.262] | 0.237 | [0.204, 0.277] | 1.11 | [1.05, 1.18] |
| 1 | matern32 | 4 | FC[oracle] | 20 | 209 | 199 | [181, 238] | 1.38 | [1.24, 1.56] | 1.45 | [1.28, 1.66] | 6.81 | [6.03, 7.6] |
| 1 | matern32 | 4 | FC{u}[0] | 20 | 30.6 | 30.4 | [27.6, 33.5] | 0.203 | [0.178, 0.233] | 0.213 | [0.184, 0.247] | None | None |
| 1 | matern32 | 4 | GP-UCB | 20 | 151 | 134 | [129, 176] | None | None | 1.05 | [0.997, 1.14] | 4.93 | [4.3, 5.61] |
| 1 | matern32 | 4 | GP-UCB{u} | 20 | 144 | 132 | [123, 169] | 0.952 | [0.874, 1] | None | None | 4.69 | [4.05, 5.43] |
| 1 | matern32 | 4 | MS-FRCGP | 20 | 208 | 200 | [179, 239] | 1.38 | [1.23, 1.55] | 1.44 | [1.27, 1.65] | 6.78 | [5.98, 7.6] |
| 1 | matern32 | 4 | MS-FRCGP{u} | 20 | 113 | 106 | [105, 123] | 0.75 | [0.674, 0.844] | 0.787 | [0.695, 0.902] | 3.7 | [3.36, 4.06] |
| 2 | matern12 | 0 | A2[0] | 20 | 76.7 | 71.9 | [71.4, 83.6] | 1.02 | [0.953, 1.1] | 1.11 | [1, 1.21] | 1.11 | [1, 1.21] |
| 2 | matern12 | 0 | FC[0] | 20 | 76.7 | 71.9 | [71.4, 83.6] | 1.02 | [0.953, 1.1] | 1.11 | [1, 1.21] | 1.11 | [1, 1.21] |
| 2 | matern12 | 0 | FC[oracle] | 20 | 76.7 | 71.9 | [71.4, 83.6] | 1.02 | [0.953, 1.1] | 1.11 | [1, 1.21] | 1.11 | [1, 1.21] |
| 2 | matern12 | 0 | FC{u}[0] | 20 | 69.3 | 64.4 | [64.4, 75.6] | 0.919 | [0.832, 1.02] | 1 | [1, 1] | None | None |
| 2 | matern12 | 0 | GP-UCB | 20 | 75.5 | 71.1 | [69.6, 84.7] | None | None | 1.09 | [0.984, 1.2] | 1.09 | [0.984, 1.2] |
| 2 | matern12 | 0 | GP-UCB{u} | 20 | 69.3 | 64.4 | [64.4, 75.6] | 0.919 | [0.832, 1.02] | None | None | 1 | [1, 1] |
| 2 | matern12 | 0 | MS-FRCGP | 20 | 300 | 291 | [271, 329] | 3.97 | [3.49, 4.52] | 4.32 | [3.74, 4.97] | 4.32 | [3.74, 4.97] |
| 2 | matern12 | 0 | MS-FRCGP{u} | 20 | 243 | 241 | [226, 259] | 3.23 | [2.88, 3.58] | 3.51 | [3.13, 3.91] | 3.51 | [3.13, 3.91] |
| 2 | matern12 | 4 | A2[0] | 20 | 79.4 | 74.8 | [75, 85.1] | 0.365 | [0.319, 0.421] | 0.359 | [0.311, 0.413] | 0.957 | [0.795, 1.14] |
| 2 | matern12 | 4 | FC[0] | 20 | 76.8 | 74.9 | [73.5, 81.7] | 0.353 | [0.308, 0.409] | 0.347 | [0.301, 0.401] | 0.926 | [0.747, 1.12] |
| 2 | matern12 | 4 | FC[oracle] | 20 | 292 | 288 | [265, 321] | 1.34 | [1.27, 1.45] | 1.32 | [1.25, 1.4] | 3.52 | [2.88, 4.31] |
| 2 | matern12 | 4 | FC{u}[0] | 20 | 83 | 67.9 | [68.8, 103] | 0.381 | [0.309, 0.465] | 0.375 | [0.302, 0.458] | None | None |
| 2 | matern12 | 4 | GP-UCB | 20 | 218 | 208 | [188, 247] | None | None | 0.983 | [0.947, 1.02] | 2.62 | [2.15, 3.24] |
| 2 | matern12 | 4 | GP-UCB{u} | 20 | 221 | 197 | [192, 254] | 1.02 | [0.984, 1.06] | None | None | 2.67 | [2.18, 3.31] |
| 2 | matern12 | 4 | MS-FRCGP | 20 | 295 | 287 | [267, 324] | 1.35 | [1.28, 1.46] | 1.33 | [1.26, 1.41] | 3.55 | [2.9, 4.35] |
| 2 | matern12 | 4 | MS-FRCGP{u} | 20 | 241 | 238 | [223, 258] | 1.1 | [1.03, 1.2] | 1.09 | [1.01, 1.18] | 2.9 | [2.41, 3.49] |
| 2 | matern32 | 0 | A2[0] | 20 | 69.4 | 70.3 | [66.1, 73.1] | 1.02 | [0.982, 1.06] | 1.1 | [1.06, 1.14] | 1.1 | [1.06, 1.14] |
| 2 | matern32 | 0 | FC[0] | 20 | 69.4 | 70.3 | [66.1, 73.1] | 1.02 | [0.982, 1.06] | 1.1 | [1.06, 1.14] | 1.1 | [1.06, 1.14] |
| 2 | matern32 | 0 | FC[oracle] | 20 | 69.4 | 70.3 | [66.1, 73.1] | 1.02 | [0.982, 1.06] | 1.1 | [1.06, 1.14] | 1.1 | [1.06, 1.14] |
| 2 | matern32 | 0 | FC{u}[0] | 20 | 63.1 | 62.2 | [61, 65.5] | 0.928 | [0.897, 0.956] | 1 | [1, 1] | None | None |
| 2 | matern32 | 0 | GP-UCB | 20 | 68 | 68.2 | [65.5, 70.8] | None | None | 1.08 | [1.05, 1.11] | 1.08 | [1.05, 1.11] |
| 2 | matern32 | 0 | GP-UCB{u} | 20 | 63.1 | 62.2 | [61, 65.5] | 0.928 | [0.897, 0.956] | None | None | 1 | [1, 1] |
| 2 | matern32 | 0 | MS-FRCGP | 20 | 283 | 275 | [254, 313] | 4.16 | [3.72, 4.62] | 4.48 | [4.01, 4.96] | 4.48 | [4.01, 4.96] |
| 2 | matern32 | 0 | MS-FRCGP{u} | 20 | 227 | 236 | [210, 244] | 3.34 | [3.07, 3.62] | 3.6 | [3.29, 3.91] | 3.6 | [3.29, 3.91] |
| 2 | matern32 | 4 | A2[0] | 20 | 71.1 | 71.8 | [68.4, 73.6] | 0.374 | [0.333, 0.424] | 0.373 | [0.332, 0.425] | 1.12 | [1.09, 1.15] |
| 2 | matern32 | 4 | FC[0] | 20 | 71.1 | 71.4 | [68.8, 73.3] | 0.374 | [0.333, 0.425] | 0.373 | [0.333, 0.425] | 1.12 | [1.1, 1.15] |
| 2 | matern32 | 4 | FC[oracle] | 20 | 276 | 263 | [248, 305] | 1.45 | [1.34, 1.58] | 1.45 | [1.36, 1.55] | 4.34 | [3.91, 4.82] |
| 2 | matern32 | 4 | FC{u}[0] | 20 | 63.4 | 63 | [61.5, 65.3] | 0.333 | [0.294, 0.383] | 0.333 | [0.293, 0.383] | None | None |
| 2 | matern32 | 4 | GP-UCB | 20 | 190 | 191 | [165, 216] | None | None | 0.999 | [0.923, 1.06] | 3 | [2.61, 3.41] |
| 2 | matern32 | 4 | GP-UCB{u} | 20 | 191 | 199 | [165, 216] | 1 | [0.945, 1.08] | None | None | 3 | [2.61, 3.41] |
| 2 | matern32 | 4 | MS-FRCGP | 20 | 278 | 269 | [250, 308] | 1.46 | [1.35, 1.59] | 1.46 | [1.37, 1.56] | 4.38 | [3.95, 4.85] |
| 2 | matern32 | 4 | MS-FRCGP{u} | 20 | 227 | 234 | [209, 245] | 1.19 | [1.11, 1.31] | 1.19 | [1.12, 1.28] | 3.58 | [3.3, 3.87] |

## Limitations

- Exploratory screening (20-30 seeds); Wave-0 gate INCONCLUSIVE, so no result here supports a paper claim.
- Finite-arm exact engine, synthetic objectives; K <= 128, T <= 512.
- Theory-configured RCGP-UCB widths are vacuous at these T (see reports/A_wave0); '{u}' variants use the upstream practical schedule beta_t = max(1.7 sqrt(2 log(t+1)), 1) without the Psi factor (no guarantee).

## Next jobs allowed

- A9
