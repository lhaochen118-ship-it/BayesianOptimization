# A0 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** Our port of Fast-Slow Alg. 3 (unknown C_add) reproduces the theorem-level behaviour: nesting, robust-layer validity, optimum retention and Lemma-6-type corruption dilution, without receiving C_add.

**Corruption model.** ADD

**Primary metric.** robust-layer confidence coverage and x* retention (fraction of runs); cumulative regret

**Pass rule (frozen before the run).** PASS iff (i) FS-Alg3 constructor takes no C (static); (ii) nesting+monotonicity hold at every round of every intersect-mode run; (iii) for C_add>0 the robust layers (2^l >= C) keep f inside their running bands in >= 90% of runs (1-delta); (iv) x* retained by robust layers in >= 90% of runs; (v) corruption seen by the first robust layer <= 3 + B0 ln(4(1+log2 T)/delta) in >= 90% of runs.  FAIL if (ii) fails or (iii)/(iv) < 90%.

**Runs.** 480 total, 0 failed; seeds: 20.

## Interpretation

FS-Alg3 is insensitive to the ADD budget (mean cum. regret about 132 for C_add = 0..5) but pays a large clean cost: GP-UCB is better at every C_add tested (22.7 -> 41.5), and the oracle FS-Alg1 too.  The invariants and the first-robust-layer corruption bound hold, so the port is faithful; the robustness is bought with a clean regret about 5.8x GP-UCB at T = 128.

## Pass-rule components

| component | ok |
|---|---|
| i_static_no_C | True |
| ii_nest_monotone_all | True |
| iii_robust_cov_ge_0.9 | True |
| iv_keep_xstar_ge_0.9 | True |
| v_frl_corruption_le_bound_ge_0.9 | True |

First-robust-layer corruption bound 3 + B0 ln(4(1+log2 T)/delta) = 14.537 (B0 = 2).

## FS-Alg3 invariants per ADD budget

| C_add | n | robust_cov_all | robust_keep_xstar | frl_abs_corruption_max | frl_le_bound | nest_ok | monotone_ok | fallbacks_mean |
|---|---|---|---|---|---|---|---|---|
| 0 | 20 | 1 | 1 | 0 | 1 | 1 | 1 | 0 |
| 1 | 20 | 1 | 1 | 1 | 1 | 1 | 1 | 0 |
| 3 | 20 | 1 | 1 | 1 | 1 | 1 | 1 | 0 |
| 5 | 20 | 1 | 1 | 1 | 1 | 1 | 1 | 0 |

## Cumulative regret (clean f), paired ratios vs references

| budget | policy | n | mean | median | ci | ratio_vs_GP-UCB | ratio_ci_vs_GP-UCB | ratio_vs_FS-Alg1[oracle] | ratio_ci_vs_FS-Alg1[oracle] |
|---|---|---|---|---|---|---|---|---|---|
| 0 | FS-Alg1[oracle] | 20 | 41.8 | 41.3 | [39.9, 43.5] | 1.84 | [1.74, 1.93] | None | None |
| 0 | FS-Alg3 | 20 | 132 | 132 | [117, 147] | 5.79 | [5.12, 6.47] | 3.15 | [2.76, 3.58] |
| 0 | FS-Alg3[literal] | 20 | 132 | 132 | [117, 147] | 5.79 | [5.12, 6.47] | 3.15 | [2.76, 3.58] |
| 0 | GP-UCB | 20 | 22.7 | 23.1 | [21.7, 23.7] | None | None | 0.544 | [0.517, 0.574] |
| 0 | GP-UCB[FS-beta] | 20 | 41.8 | 41.3 | [39.9, 43.5] | 1.84 | [1.74, 1.93] | 1 | [1, 1] |
| 0 | RGP-PE[oracle] | 20 | 140 | 138 | [124, 157] | 6.19 | [5.44, 6.94] | 3.36 | [2.93, 3.83] |
| 1 | FS-Alg1[oracle] | 20 | 55.3 | 57 | [52.6, 57.5] | 2.19 | [2, 2.37] | None | None |
| 1 | FS-Alg3 | 20 | 132 | 132 | [117, 147] | 5.22 | [4.43, 6.07] | 2.38 | [2.15, 2.63] |
| 1 | FS-Alg3[literal] | 20 | 132 | 132 | [117, 147] | 5.22 | [4.43, 6.07] | 2.38 | [2.15, 2.63] |
| 1 | GP-UCB | 20 | 25.2 | 22.8 | [23.2, 27.7] | None | None | 0.457 | [0.421, 0.5] |
| 1 | GP-UCB[FS-beta] | 20 | 42.5 | 42.3 | [40.6, 44.4] | 1.68 | [1.55, 1.82] | 0.769 | [0.736, 0.803] |
| 1 | RGP-PE[oracle] | 20 | 141 | 138 | [124, 157] | 5.57 | [4.71, 6.49] | 2.54 | [2.29, 2.81] |
| 3 | FS-Alg1[oracle] | 20 | 76 | 77 | [70.6, 81.3] | 2.24 | [1.93, 2.6] | None | None |
| 3 | FS-Alg3 | 20 | 132 | 132 | [117, 147] | 3.89 | [3.22, 4.69] | 1.74 | [1.63, 1.84] |
| 3 | FS-Alg3[literal] | 20 | 132 | 132 | [117, 147] | 3.89 | [3.22, 4.69] | 1.74 | [1.63, 1.84] |
| 3 | GP-UCB | 20 | 34 | 30.2 | [29.9, 38.5] | None | None | 0.447 | [0.385, 0.518] |
| 3 | GP-UCB[FS-beta] | 20 | 44.1 | 44.5 | [41.9, 46.2] | 1.3 | [1.15, 1.46] | 0.58 | [0.53, 0.634] |
| 3 | RGP-PE[oracle] | 20 | 140 | 138 | [124, 156] | 4.11 | [3.42, 4.93] | 1.84 | [1.73, 1.95] |
| 5 | FS-Alg1[oracle] | 20 | 90.4 | 89.1 | [83.1, 97.7] | 2.18 | [1.86, 2.58] | None | None |
| 5 | FS-Alg3 | 20 | 132 | 132 | [117, 148] | 3.19 | [2.63, 3.88] | 1.46 | [1.4, 1.52] |
| 5 | FS-Alg3[literal] | 20 | 132 | 132 | [117, 148] | 3.19 | [2.63, 3.88] | 1.46 | [1.4, 1.52] |
| 5 | GP-UCB | 20 | 41.5 | 38 | [36.7, 46.5] | None | None | 0.459 | [0.388, 0.538] |
| 5 | GP-UCB[FS-beta] | 20 | 45.8 | 46.4 | [43.8, 47.9] | 1.1 | [1, 1.22] | 0.507 | [0.458, 0.562] |
| 5 | RGP-PE[oracle] | 20 | 141 | 140 | [125, 158] | 3.41 | [2.81, 4.13] | 1.56 | [1.48, 1.64] |

Literal-set ablation and GP-UCB with the FS beta are reported in the table; ORACLE = knows C.

## Limitations

- Exploratory screening (20-30 seeds); Wave-0 gate INCONCLUSIVE, so no result here supports a paper claim.
- Finite-arm exact engine, synthetic objectives; K <= 128, T <= 512.
- Theory-configured RCGP-UCB widths are vacuous at these T (see reports/A_wave0); '{u}' variants use the upstream practical schedule beta_t = max(1.7 sqrt(2 log(t+1)), 1) without the Psi factor (no guarantee).
- The ADD adversary is distribution-aware (knows pi_t) but FS-Alg3 sampling makes its single target mostly miss the robust layer; a stronger layer-aware adversary is not implemented.

## Next jobs allowed

- A1-A9 (all run)
