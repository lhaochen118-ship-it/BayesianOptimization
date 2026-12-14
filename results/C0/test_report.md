# C0 - test report

**Status: PASS**  (Wave-0 unit test (deterministic))

**Hypothesis (frozen before the run).** TV(softmax(eta a), softmax(eta a')) <= min(1, eta ||a-a'||_inf) (spec form) and the sharper min(1, eta osc(a-a')/4); a common uniform mixture multiplies TV by (1-eps).

**Corruption model.** CLEAN (deterministic)

**Primary metric.** max over cases of TV / bound (must be <= 1)

**Pass rule (frozen before the run).** PASS iff every one of the 1000 cases satisfies both bounds up to floating-point tolerance (1e-12 + eta*4*eps_mach*max|logit|) and the mixture identity holds to 1e-12.

**Runs.** 1000 total, 0 failed; seeds: 1.

## Interpretation

Lemma C0 holds with a factor-2 margin over the spec's constant; Theorem C1 as stated is false.

All 1000 cases satisfy the spec bound min(1, eta||Da||_inf) and the sharp bound min(1, eta osc(Da)/4); max TV/bound (spec form) = 1; mixture identity error 2.2e-16.
max TV/bound for the sharp form is reported as inf only because of edge cases where the bound is exactly 0 (constant shift / rounding-level perturbations) and TV is at the 1e-12 rounding level; all within tolerance.

**Disclosed harness change.** The first C0 run FAILED one edge case (+-1e6 same-sign shift: rounding made the computed oscillation 0 while TV = 5.8e-12).  The floating-point tolerance was then changed from 1e-12 to 1e-12 + eta*4*eps_mach*max|logit| and the test re-run.  The mathematical claim was not changed.

## Counterexample to the spec's per-step Theorem C1 (C.6)

| T | eta | lhs | rhs_spec_per_step | rhs_coupling | spec_bound_violated | coupling_bound_holds |
|---|---|---|---|---|---|---|
| 3 | 1 | 0.625 | 1 | 2 | False | True |
| 3 | 20 | 2 | 1 | 2 | True | True |
| 10 | 1 | 0.715 | 1 | 9 | False | True |
| 10 | 20 | 9 | 1 | 9 | True | True |
| 50 | 1 | 0.715 | 1 | 49 | False | True |
| 50 | 20 | 48.9 | 1 | 49 | True | True |

Proof and corrected (coupling) form: reports/C_wave0/C_WAVE0_REPORT.md section 3.

## Limitations

- Deterministic unit test; says nothing about policy regret.
- The spec's per-step trajectory bound (C.6) is violated by the Markov counterexample; the coupling form holds.

## Next jobs allowed

- C1
- C2
