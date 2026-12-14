# C2 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** A single corrupted observation has a magnitude-free effect on the FC-RCGP acquisition and Gibbs policy (bounded by the derived Lambda), but not on the GP one.

**Corruption model.** CLEAN history + one FREQ corruption

**Primary metric.** ||Da||_inf, TV(pi, pi'), Lambda

**Pass rule (frozen before the run).** (post hoc, derived from spec C.7) PASS iff in every case |Da| <= Lambda (magnitude-free FC-RCGP bound), TV <= min(1, eta||Da||) and TV <= magnitude-free bound; and RCGP influence saturates in A/sigma (mean ||Da|| at 1e4 <= 1.1 x at 1e2) while GP grows (>= 50x).

**Runs.** 4800 total, 0 failed; seeds: 30.

## Interpretation

A single corrupted observation moves the GP-UCB acquisition linearly in A (mean ||Da|| 0.08 -> 799 from A/sigma = 1 to 1e4) but FC-RCGP's by at most a magnitude-free Lambda (0.73-0.75 for A/sigma >= 100); TV at eta = 1 is 0.97 (GP) vs 0.09 (RCGP) at 1e4.  The influence does NOT decay in dt (C1), which is what makes the cumulative coupling bound vacuous.

**Pass-rule disclosure.** The config of this test did not record a pass rule before the run; the rule below was fixed after the raw data existed, before this analysis, from the spec C.7 purpose.

| component | ok |
|---|---|
| dA_le_Lambda_all | True |
| ok_spec_all | True |
| ok_magfree_all | True |
| rcgp_saturates_ratio_1e4_vs_1e2_le_1.1 | True |
| gp_grows_ratio_ge_50 | True |

RCGP mean ||Da|| ratio A=1e4 vs 1e2: 1.019; GP ratio: 100.0.

## Means at eta = 1 (all K, dt, magnitudes)

| surrogate | A_over_sigma | K | eta | dt | dA | tv | Lam | n |
|---|---|---|---|---|---|---|---|---|
| gp | 1 | 64 | 1 | 0 | 0.0835 | 0.00735 | nan | 30 |
| gp | 1 | 64 | 1 | 5 | 0.0818 | 0.00716 | nan | 30 |
| gp | 1 | 64 | 1 | 10 | 0.0806 | 0.00703 | nan | 30 |
| gp | 1 | 64 | 1 | 20 | 0.0784 | 0.0068 | nan | 30 |
| gp | 1 | 64 | 1 | 40 | 0.0751 | 0.00631 | nan | 30 |
| gp | 10 | 64 | 1 | 0 | 0.835 | 0.0532 | nan | 30 |
| gp | 10 | 64 | 1 | 5 | 0.818 | 0.0516 | nan | 30 |
| gp | 10 | 64 | 1 | 10 | 0.806 | 0.0504 | nan | 30 |
| gp | 10 | 64 | 1 | 20 | 0.784 | 0.0485 | nan | 30 |
| gp | 10 | 64 | 1 | 40 | 0.751 | 0.0457 | nan | 30 |
| gp | 100 | 64 | 1 | 0 | 8.35 | 0.279 | nan | 30 |
| gp | 100 | 64 | 1 | 5 | 8.18 | 0.267 | nan | 30 |
| gp | 100 | 64 | 1 | 10 | 8.06 | 0.258 | nan | 30 |
| gp | 100 | 64 | 1 | 20 | 7.84 | 0.246 | nan | 30 |
| gp | 100 | 64 | 1 | 40 | 7.51 | 0.233 | nan | 30 |
| gp | 1.000e+04 | 64 | 1 | 0 | 835 | 0.97 | nan | 30 |
| gp | 1.000e+04 | 64 | 1 | 5 | 818 | 0.97 | nan | 30 |
| gp | 1.000e+04 | 64 | 1 | 10 | 806 | 0.969 | nan | 30 |
| gp | 1.000e+04 | 64 | 1 | 20 | 784 | 0.967 | nan | 30 |
| gp | 1.000e+04 | 64 | 1 | 40 | 751 | 0.962 | nan | 30 |
| rcgp | 1 | 64 | 1 | 0 | 0.0835 | 0.00735 | 1.41 | 30 |
| rcgp | 1 | 64 | 1 | 5 | 0.0818 | 0.00716 | 1.33 | 30 |
| rcgp | 1 | 64 | 1 | 10 | 0.0806 | 0.00703 | 1.23 | 30 |
| rcgp | 1 | 64 | 1 | 20 | 0.0784 | 0.0068 | 1.12 | 30 |
| rcgp | 1 | 64 | 1 | 40 | 0.0751 | 0.00631 | 0.99 | 30 |
| rcgp | 10 | 64 | 1 | 0 | 0.835 | 0.0532 | 1.41 | 30 |
| rcgp | 10 | 64 | 1 | 5 | 0.818 | 0.0516 | 1.33 | 30 |
| rcgp | 10 | 64 | 1 | 10 | 0.806 | 0.0504 | 1.23 | 30 |
| rcgp | 10 | 64 | 1 | 20 | 0.784 | 0.0485 | 1.12 | 30 |
| rcgp | 10 | 64 | 1 | 40 | 0.751 | 0.0457 | 0.99 | 30 |
| rcgp | 100 | 64 | 1 | 0 | 0.745 | 0.0902 | 1.41 | 30 |
| rcgp | 100 | 64 | 1 | 5 | 0.745 | 0.0906 | 1.33 | 30 |
| rcgp | 100 | 64 | 1 | 10 | 0.746 | 0.0911 | 1.23 | 30 |
| rcgp | 100 | 64 | 1 | 20 | 0.739 | 0.0908 | 1.12 | 30 |
| rcgp | 100 | 64 | 1 | 40 | 0.69 | 0.0815 | 0.99 | 30 |
| rcgp | 1.000e+04 | 64 | 1 | 0 | 0.759 | 0.0928 | 1.41 | 30 |
| rcgp | 1.000e+04 | 64 | 1 | 5 | 0.76 | 0.0932 | 1.33 | 30 |
| rcgp | 1.000e+04 | 64 | 1 | 10 | 0.76 | 0.0937 | 1.23 | 30 |
| rcgp | 1.000e+04 | 64 | 1 | 20 | 0.753 | 0.0934 | 1.12 | 30 |
| rcgp | 1.000e+04 | 64 | 1 | 40 | 0.703 | 0.0837 | 0.99 | 30 |

## Limitations

- Exploratory screening; C Wave-0 INCONCLUSIVE (spec Theorem C1 false as stated; corrected coupling form vacuous for constant eta), so nothing here supports a paper claim.
- Finite-arm exact engine (C1, C2, C4-C6) and the M1 bump family (C3, C7); synthetic objectives only.

## Next jobs allowed

- C3-C7
