# B0 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** HP-GP-TS and PE-GP-TS reproduce their clean qualitative behaviour: close to the true-prior oracle, better than a misspecified fixed prior, no access to the true prior.

**Corruption model.** CLEAN

**Primary metric.** cumulative regret (clean)

**Pass rule (frozen before the run).** PASS iff (i) no policy receives p* (static); (ii) for both banks HP-GP-TS and PE-GP-TS mean regret <= the mean regret of the worst fixed prior and paired ratio vs true-prior oracle CI lower end <= 1.5.

**Runs.** 480 total, 0 failed; seeds: 20.

## Interpretation

Clean reproduction: HP-GP-TS and PE-GP-TS stay between the true-prior oracle and the worst fixed prior in every bank/K cell; neither receives p*.

## Pass-rule components

| component | ok |
|---|---|
| i_no_true_prior_access_static | True |
| ii_HP-GP-TS[log,eta=1]_M4_K32 | True |
| ii_PE-GP-TS_M4_K32 | True |
| ii_HP-GP-TS[log,eta=1]_M4_K64 | True |
| ii_PE-GP-TS_M4_K64 | True |
| ii_HP-GP-TS[log,eta=1]_two_ls_K32 | True |
| ii_PE-GP-TS_two_ls_K32 | True |
| ii_HP-GP-TS[log,eta=1]_two_ls_K64 | True |
| ii_PE-GP-TS_two_ls_K64 | True |

| bank | K | policy | mean | worst_fixed_mean | ratio_vs_true_prior | ci |
|---|---|---|---|---|---|---|
| M4 | 32 | HP-GP-TS[log,eta=1] | 21.7 | 68.4 | 1.15 | [0.904, 1.53] |
| M4 | 32 | PE-GP-TS | 29.4 | 68.4 | 1.56 | [1.29, 1.94] |
| M4 | 64 | HP-GP-TS[log,eta=1] | 27.5 | 56.6 | 1.48 | [1.26, 1.74] |
| M4 | 64 | PE-GP-TS | 29.3 | 56.6 | 1.57 | [1.36, 1.91] |
| two_ls | 32 | HP-GP-TS[log,eta=1] | 19.3 | 63.5 | 0.914 | [0.806, 1.05] |
| two_ls | 32 | PE-GP-TS | 25 | 63.5 | 1.19 | [1.04, 1.4] |
| two_ls | 64 | HP-GP-TS[log,eta=1] | 23.7 | 63.9 | 1.14 | [1.03, 1.28] |
| two_ls | 64 | PE-GP-TS | 30.4 | 63.9 | 1.46 | [1.25, 1.76] |

## All policies

| bank | K | policy | n | mean | ci | ratio/GP-TS | ci/GP-TS |
|---|---|---|---|---|---|---|---|
| M4 | 32 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 12.4 | [10.3, 14.5] | 0.659 | [0.537, 0.815] |
| M4 | 32 | GP-TS[true prior, ORACLE] | 20 | 18.8 | [14.2, 24] | None | None |
| M4 | 32 | GP-TS[worst fixed] | 20 | 68.4 | [44.6, 97.5] | 3.63 | [2.65, 4.72] |
| M4 | 32 | HP-GP-TS[log,eta=1] | 20 | 21.7 | [16.3, 28.5] | 1.15 | [0.904, 1.53] |
| M4 | 32 | MAP-prior-GP-TS[log] | 20 | 22 | [14.3, 30.8] | 1.17 | [0.945, 1.34] |
| M4 | 32 | PE-GP-TS | 20 | 29.4 | [26.6, 31.9] | 1.56 | [1.29, 1.94] |
| M4 | 64 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 15.9 | [11.9, 20] | 0.854 | [0.748, 0.937] |
| M4 | 64 | GP-TS[true prior, ORACLE] | 20 | 18.6 | [14.6, 22.9] | None | None |
| M4 | 64 | GP-TS[worst fixed] | 20 | 56.6 | [33.3, 87.3] | 3.04 | [1.91, 4.46] |
| M4 | 64 | HP-GP-TS[log,eta=1] | 20 | 27.5 | [21.4, 33.5] | 1.48 | [1.26, 1.74] |
| M4 | 64 | MAP-prior-GP-TS[log] | 20 | 28.2 | [18.1, 40] | 1.51 | [1.06, 2.07] |
| M4 | 64 | PE-GP-TS | 20 | 29.3 | [27.2, 31.6] | 1.57 | [1.36, 1.91] |
| two_ls | 32 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 16.3 | [12.1, 20.7] | 0.774 | [0.625, 0.923] |
| two_ls | 32 | GP-TS[true prior, ORACLE] | 20 | 21.1 | [16.3, 26.1] | None | None |
| two_ls | 32 | GP-TS[worst fixed] | 20 | 63.5 | [37.1, 94.5] | 3.01 | [1.79, 4.5] |
| two_ls | 32 | HP-GP-TS[log,eta=1] | 20 | 19.3 | [15.8, 22.7] | 0.914 | [0.806, 1.05] |
| two_ls | 32 | MAP-prior-GP-TS[log] | 20 | 19.5 | [15.1, 23.8] | 0.924 | [0.822, 1.04] |
| two_ls | 32 | PE-GP-TS | 20 | 25 | [21.2, 29.6] | 1.19 | [1.04, 1.4] |
| two_ls | 64 | GP-TS[best fixed in hindsight, ORACLE] | 20 | 19.7 | [15.1, 24] | 0.947 | [0.86, 1] |
| two_ls | 64 | GP-TS[true prior, ORACLE] | 20 | 20.8 | [16.3, 25.1] | None | None |
| two_ls | 64 | GP-TS[worst fixed] | 20 | 63.9 | [44, 86.6] | 3.07 | [2.23, 4.13] |
| two_ls | 64 | HP-GP-TS[log,eta=1] | 20 | 23.7 | [19.1, 28.2] | 1.14 | [1.03, 1.28] |
| two_ls | 64 | MAP-prior-GP-TS[log] | 20 | 36.7 | [19, 64.9] | 1.77 | [1.03, 3.13] |
| two_ls | 64 | PE-GP-TS | 20 | 30.4 | [26.3, 35] | 1.46 | [1.25, 1.76] |

## Limitations

- Exploratory screening (20 seeds); B Wave-0 INCONCLUSIVE, so nothing here supports a paper claim.
- 1-D finite arms (K = 32/64), T = 128, synthetic f ~ GP(0, k_{p*}) with p* drawn uniformly from the bank.
- eta = 1 for every hyperprior method (not tuned); the theoretical eta of PE-GP-TS is used as published.
- 'best fixed prior in hindsight' is a per-seed oracle (minimum over the bank after the fact): ORACLE.

## Next jobs allowed

- B1-B9
