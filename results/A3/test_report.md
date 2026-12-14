# A3 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** The P-IMQ plateau count estimates T_c with few clean false positives but misses in-plateau corruptions (underestimation for small A/sigma).

**Corruption model.** FREQ/CLEAN

**Primary metric.** false positives (clean flagged), false negatives (corrupted unflagged), T_hat_c - T_c

**Pass rule (frozen before the run).** PASS iff diagnostics (FP, FN, FPR, FNR, count error) are complete for every cell, for both the theory plateau and the App.-I practical plateau (this test cannot make A PASS).

**Runs.** 1500 total, 0 failed; seeds: 30.

## Interpretation

T_c = 4, query-adaptive: the theory plateau has zero false positives but misses every corruption with A <= 10 sigma (count error -4); the App.-I practical plateau also misses small corruptions and produces up to 124 false positives per run at A = 1e4 sigma (corrupted values drag its data-dependent centre).  The plateau count is not an estimator of T_c.

## Detection diagnostics (means over seeds)

| policy | adversary | A_over_sigma | T_c | n | FP | FN | FPR | FNR | count_err | prac_FP | prac_FN | prac_count_err |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FC[count] | clean | 1 | 0 | 30 | 0 | 0 | 0 | nan | 0 | 4.37 | 0 | 4.37 |
| FC[count] | query_adaptive | 1 | 1 | 30 | 0 | 1 | 0 | 1 | -1 | 4.47 | 1 | 3.47 |
| FC[count] | query_adaptive | 1 | 2 | 30 | 0 | 2 | 0 | 1 | -2 | 4.27 | 2 | 2.27 |
| FC[count] | query_adaptive | 1 | 4 | 30 | 0 | 4 | 0 | 1 | -4 | 4.1 | 4 | 0.1 |
| FC[count] | query_adaptive | 10 | 1 | 30 | 0 | 1 | 0 | 1 | -1 | 3.63 | 0.3 | 3.33 |
| FC[count] | query_adaptive | 10 | 2 | 30 | 0 | 2 | 0 | 1 | -2 | 3.07 | 0.833 | 2.23 |
| FC[count] | query_adaptive | 10 | 4 | 30 | 0 | 3.97 | 0 | 1 | -3.97 | 2.5 | 2.37 | 0.133 |
| FC[count] | query_adaptive | 100 | 1 | 30 | 0 | 0 | 0 | 0 | 0 | 5.2 | 0 | 5.2 |
| FC[count] | query_adaptive | 100 | 2 | 30 | 0 | 0 | 0 | 0 | 0 | 6.07 | 0 | 6.07 |
| FC[count] | query_adaptive | 100 | 4 | 30 | 0 | 0 | 0 | 0 | 0 | 9.03 | 0 | 9.03 |
| FC[count] | query_adaptive | 1.000e+04 | 1 | 30 | 0 | 0 | 0 | 0 | 0 | 127 | 0 | 127 |
| FC[count] | query_adaptive | 1.000e+04 | 2 | 30 | 0 | 0 | 0 | 0 | 0 | 126 | 0 | 126 |
| FC[count] | query_adaptive | 1.000e+04 | 4 | 30 | 0 | 0 | 0 | 0 | 0 | 124 | 0 | 124 |
| FC[count] | value_adaptive | 1 | 1 | 30 | 0 | 1 | 0 | 1 | -1 | 4.3 | 1 | 3.3 |
| FC[count] | value_adaptive | 1 | 2 | 30 | 0 | 2 | 0 | 1 | -2 | 4.43 | 2 | 2.43 |
| FC[count] | value_adaptive | 1 | 4 | 30 | 0 | 4 | 0 | 1 | -4 | 4.47 | 4 | 0.467 |
| FC[count] | value_adaptive | 10 | 1 | 30 | 0 | 1 | 0 | 1 | -1 | 3.63 | 0.567 | 3.07 |
| FC[count] | value_adaptive | 10 | 2 | 30 | 0 | 2 | 0 | 1 | -2 | 3.2 | 1.33 | 1.87 |
| FC[count] | value_adaptive | 10 | 4 | 30 | 0 | 3.97 | 0 | 1 | -3.97 | 2.9 | 3.03 | -0.133 |
| FC[count] | value_adaptive | 100 | 1 | 30 | 0 | 0 | 0 | 0 | 0 | 5.27 | 0 | 5.27 |
| FC[count] | value_adaptive | 100 | 2 | 30 | 0 | 0 | 0 | 0 | 0 | 5.9 | 0 | 5.9 |
| FC[count] | value_adaptive | 100 | 4 | 30 | 0 | 0 | 0 | 0 | 0 | 8.67 | 0 | 8.67 |
| FC[count] | value_adaptive | 1.000e+04 | 1 | 30 | 0 | 0 | 0 | 0 | 0 | 127 | 0 | 127 |
| FC[count] | value_adaptive | 1.000e+04 | 2 | 30 | 0 | 0 | 0 | 0 | 0 | 126 | 0 | 126 |
| FC[count] | value_adaptive | 1.000e+04 | 4 | 30 | 0 | 0 | 0 | 0 | 0 | 124 | 0 | 124 |
| FC{u}[count] | clean | 1 | 0 | 30 | 0 | 0 | 0 | nan | 0 | 4.4 | 0 | 4.4 |
| FC{u}[count] | query_adaptive | 1 | 1 | 30 | 0 | 1 | 0 | 1 | -1 | 4.7 | 1 | 3.7 |
| FC{u}[count] | query_adaptive | 1 | 2 | 30 | 0 | 2 | 0 | 1 | -2 | 4.5 | 2 | 2.5 |
| FC{u}[count] | query_adaptive | 1 | 4 | 30 | 0 | 4 | 0 | 1 | -4 | 4.4 | 4 | 0.4 |
| FC{u}[count] | query_adaptive | 10 | 1 | 30 | 0 | 1 | 0 | 1 | -1 | 3.53 | 0.467 | 3.07 |
| FC{u}[count] | query_adaptive | 10 | 2 | 30 | 0 | 2 | 0 | 1 | -2 | 3.17 | 1 | 2.17 |
| FC{u}[count] | query_adaptive | 10 | 4 | 30 | 0 | 3.9 | 0 | 1 | -3.9 | 2.63 | 2.33 | 0.3 |
| FC{u}[count] | query_adaptive | 100 | 1 | 30 | 0 | 0 | 0 | 0 | 0 | 2.6 | 0 | 2.6 |
| FC{u}[count] | query_adaptive | 100 | 2 | 30 | 0 | 0 | 0 | 0 | 0 | 1.37 | 0 | 1.37 |
| FC{u}[count] | query_adaptive | 100 | 4 | 30 | 0 | 0 | 0 | 0 | 0 | 0.8 | 0 | 0.8 |
| FC{u}[count] | query_adaptive | 1.000e+04 | 1 | 30 | 0 | 0 | 0 | 0 | 0 | 127 | 0 | 127 |
| FC{u}[count] | query_adaptive | 1.000e+04 | 2 | 30 | 0 | 0 | 0 | 0 | 0 | 126 | 0 | 126 |
| FC{u}[count] | query_adaptive | 1.000e+04 | 4 | 30 | 0 | 0 | 0 | 0 | 0 | 124 | 0 | 124 |
| FC{u}[count] | value_adaptive | 1 | 1 | 30 | 0 | 1 | 0 | 1 | -1 | 4.77 | 1 | 3.77 |
| FC{u}[count] | value_adaptive | 1 | 2 | 30 | 0 | 2 | 0 | 1 | -2 | 4.73 | 2 | 2.73 |
| FC{u}[count] | value_adaptive | 1 | 4 | 30 | 0 | 4 | 0 | 1 | -4 | 4.63 | 4 | 0.633 |
| FC{u}[count] | value_adaptive | 10 | 1 | 30 | 0 | 1 | 0 | 1 | -1 | 3.73 | 0.633 | 3.1 |
| FC{u}[count] | value_adaptive | 10 | 2 | 30 | 0 | 2 | 0 | 1 | -2 | 3.37 | 1.37 | 2 |
| FC{u}[count] | value_adaptive | 10 | 4 | 30 | 0 | 4 | 0 | 1 | -4 | 2.63 | 2.97 | -0.333 |
| FC{u}[count] | value_adaptive | 100 | 1 | 30 | 0 | 0 | 0 | 0 | 0 | 2.47 | 0 | 2.47 |
| FC{u}[count] | value_adaptive | 100 | 2 | 30 | 0 | 0 | 0 | 0 | 0 | 1.37 | 0 | 1.37 |
| FC{u}[count] | value_adaptive | 100 | 4 | 30 | 0 | 0 | 0 | 0 | 0 | 0.867 | 0 | 0.867 |
| FC{u}[count] | value_adaptive | 1.000e+04 | 1 | 30 | 0 | 0 | 0 | 0 | 0 | 127 | 0 | 127 |
| FC{u}[count] | value_adaptive | 1.000e+04 | 2 | 30 | 0 | 0 | 0 | 0 | 0 | 126 | 0 | 126 |
| FC{u}[count] | value_adaptive | 1.000e+04 | 4 | 30 | 0 | 0 | 0 | 0 | 0 | 124 | 0 | 124 |

count_err = T_hat_c - T_c (plateau count minus realised corruptions); prac_* = App.-I practical plateau.
Wave-0 already shows the plateau count cannot upper-bound T_c (small-magnitude corruptions sit inside the plateau); this test quantifies it.

## Limitations

- Exploratory screening (20-30 seeds); Wave-0 gate INCONCLUSIVE, so no result here supports a paper claim.
- Finite-arm exact engine, synthetic objectives; K <= 128, T <= 512.
- Theory-configured RCGP-UCB widths are vacuous at these T (see reports/A_wave0); '{u}' variants use the upstream practical schedule beta_t = max(1.7 sqrt(2 log(t+1)), 1) without the Psi factor (no guarantee).
- Descriptive diagnostic test; cannot make A PASS.

## Next jobs allowed

- A4-A9
