# C1 - test report

**Status: PASS**  (EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request))

**Hypothesis (frozen before the run).** A single corrupted observation has a magnitude-free effect on the FC-RCGP acquisition and Gibbs policy (bounded by the derived Lambda), but not on the GP one.

**Corruption model.** CLEAN history + one FREQ corruption

**Primary metric.** ||Da||_inf, TV(pi, pi'), Lambda

**Pass rule (frozen before the run).** (post hoc, derived from spec C.7) PASS iff in every case |Da| <= Lambda (magnitude-free FC-RCGP bound), TV <= min(1, eta||Da||) and TV <= magnitude-free bound.

**Runs.** 3600 total, 0 failed; seeds: 30.

## Interpretation

A single corrupted observation moves the GP-UCB acquisition linearly in A (mean ||Da|| 0.08 -> 799 from A/sigma = 1 to 1e4) but FC-RCGP's by at most a magnitude-free Lambda (0.73-0.75 for A/sigma >= 100); TV at eta = 1 is 0.97 (GP) vs 0.09 (RCGP) at 1e4.  The influence does NOT decay in dt (C1), which is what makes the cumulative coupling bound vacuous.

**Pass-rule disclosure.** The config of this test did not record a pass rule before the run; the rule below was fixed after the raw data existed, before this analysis, from the spec C.7 purpose.

| component | ok |
|---|---|
| dA_le_Lambda_all | True |
| ok_spec_all | True |
| ok_magfree_all | True |



## Means at eta = 1 (all K, dt, magnitudes)

| surrogate | A_over_sigma | K | eta | dt | dA | tv | Lam | n |
|---|---|---|---|---|---|---|---|---|
| gp | 100 | 32 | 1 | 0 | 4.91 | 0.257 | nan | 30 |
| gp | 100 | 32 | 1 | 5 | 4.68 | 0.245 | nan | 30 |
| gp | 100 | 32 | 1 | 10 | 4.53 | 0.238 | nan | 30 |
| gp | 100 | 32 | 1 | 20 | 4.11 | 0.212 | nan | 30 |
| gp | 100 | 32 | 1 | 40 | 3.78 | 0.192 | nan | 30 |
| gp | 100 | 64 | 1 | 0 | 8.35 | 0.279 | nan | 30 |
| gp | 100 | 64 | 1 | 5 | 8.18 | 0.267 | nan | 30 |
| gp | 100 | 64 | 1 | 10 | 8.06 | 0.258 | nan | 30 |
| gp | 100 | 64 | 1 | 20 | 7.84 | 0.246 | nan | 30 |
| gp | 100 | 64 | 1 | 40 | 7.51 | 0.233 | nan | 30 |
| gp | 100 | 128 | 1 | 0 | 5.75 | 0.25 | nan | 30 |
| gp | 100 | 128 | 1 | 5 | 5.61 | 0.235 | nan | 30 |
| gp | 100 | 128 | 1 | 10 | 5.43 | 0.226 | nan | 30 |
| gp | 100 | 128 | 1 | 20 | 5.08 | 0.205 | nan | 30 |
| gp | 100 | 128 | 1 | 40 | 4.88 | 0.183 | nan | 30 |
| rcgp | 100 | 32 | 1 | 0 | 0.206 | 0.0256 | 1.01 | 30 |
| rcgp | 100 | 32 | 1 | 5 | 0.203 | 0.0254 | 0.876 | 30 |
| rcgp | 100 | 32 | 1 | 10 | 0.203 | 0.0256 | 0.72 | 30 |
| rcgp | 100 | 32 | 1 | 20 | 0.163 | 0.0186 | 0.645 | 30 |
| rcgp | 100 | 32 | 1 | 40 | 0.155 | 0.0175 | 0.504 | 30 |
| rcgp | 100 | 64 | 1 | 0 | 0.745 | 0.0902 | 1.41 | 30 |
| rcgp | 100 | 64 | 1 | 5 | 0.745 | 0.0906 | 1.33 | 30 |
| rcgp | 100 | 64 | 1 | 10 | 0.746 | 0.0911 | 1.23 | 30 |
| rcgp | 100 | 64 | 1 | 20 | 0.739 | 0.0908 | 1.12 | 30 |
| rcgp | 100 | 64 | 1 | 40 | 0.69 | 0.0815 | 0.99 | 30 |
| rcgp | 100 | 128 | 1 | 0 | 0.426 | 0.0567 | 0.854 | 30 |
| rcgp | 100 | 128 | 1 | 5 | 0.341 | 0.0423 | 0.742 | 30 |
| rcgp | 100 | 128 | 1 | 10 | 0.318 | 0.0384 | 0.676 | 30 |
| rcgp | 100 | 128 | 1 | 20 | 0.315 | 0.0384 | 0.517 | 30 |
| rcgp | 100 | 128 | 1 | 40 | 0.312 | 0.0388 | 0.412 | 30 |

## Limitations

- Exploratory screening; C Wave-0 INCONCLUSIVE (spec Theorem C1 false as stated; corrected coupling form vacuous for constant eta), so nothing here supports a paper claim.
- Finite-arm exact engine (C1, C2, C4-C6) and the M1 bump family (C3, C7); synthetic objectives only.

## Next jobs allowed

- C3-C7
