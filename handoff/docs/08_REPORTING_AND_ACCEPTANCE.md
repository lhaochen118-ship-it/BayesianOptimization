# 08 — Reporting, Acceptance and Stop Rules

## 1. Per-test artifact contract

Every test directory must contain:

```text
TEST_ID/
├── config.yaml
├── run_manifest.json
├── raw_results.csv
├── aggregate_results.json
├── numerical_diagnostics.json
├── figures/
└── test_report.md
```

Also write `status.json` conforming to `schemas/status.schema.json`.

## 2. Required test report sections

1. Test ID and version.
2. Hypothesis.
3. Mathematical assumptions.
4. Dataset/objective and corruption regime.
5. Methods and exact baseline versions.
6. Configuration and seeds.
7. Raw run count and failed run count.
8. Primary and secondary metrics.
9. Results with confidence intervals.
10. Numerical failures and deviations.
11. Interpretation.
12. Limitations.
13. PASS/FAIL/INCONCLUSIVE.
14. Next dependent job allowed or blocked.

## 3. Statistical rules

- Use paired seed comparisons.
- Report mean, median, standard deviation and 95% confidence intervals.
- Use paired bootstrap intervals for differences/ratios.
- Report win rate and all failed runs.
- Do not cherry-pick seeds.
- Do not tune on confirmation seeds.
- Keep pilot and confirmation seeds separated.
- Pre-register primary metric and pass threshold in frozen config.

## 4. Research decision matrix

| Direction | Mathematical status | Experimental status | Decision |
|---|---|---|---|
| JARBO | proven / incomplete / false | pass / fail / inconclusive | continue / redesign / stop |
| MABO | proven / incomplete / false | pass / fail / inconclusive | continue / redesign / stop |
| FRG-BO | proven / incomplete / false | pass / fail / inconclusive | continue / redesign / stop |

## 5. Stop or redesign conditions

Stop or redesign if:
- Core mathematical identity is false.
- Necessary assumptions do not match intended setting.
- Observable influence proxy systematically underestimates oracle quantity.
- Coverage is achieved only with unusably wide intervals.
- Performance is not better than strong baselines.
- Improvement disappears under paired analysis.
- Apparent improvement is due to extra compute.
- Lower-bound construction is invalid.
- Adaptive KL is incorrectly calculated.
- Fisher method is only a restatement or combination of existing work.
- Novelty is already covered by a primary paper.

Do not continue a failed branch merely because implementation effort has already been spent.

## 6. Final deliverables

1. `reports/FINAL_RESEARCH_REPORT.md`
   - Findings from all tests.
   - Positive and negative results.
   - Prior-art comparison.
   - Final research decisions.

2. `reports/MATHEMATICAL_VERIFICATION.md`
   - Proven identities.
   - Full assumptions.
   - Proofs and lemmas.
   - Counterexamples.
   - Unresolved claims.

3. `reports/EXPERIMENTAL_SUMMARY.md`
   - Tables and plots.
   - Confidence intervals.
   - Runtime and resource use.
   - Reproduction commands.

4. `reports/PAPER_RECOMMENDATION.md`
   - Actual contribution.
   - Closest prior work.
   - Central theorem.
   - Experimental evidence.
   - Limitations.
   - Submission readiness.

## 7. Final scientific standard

Do not claim a method is guaranteed to outperform existing BO algorithms based only on a few experiments. Do not claim a paper is guaranteed to be accepted. The final recommendation must distinguish mathematical novelty, empirical value, engineering maturity and submission readiness.
