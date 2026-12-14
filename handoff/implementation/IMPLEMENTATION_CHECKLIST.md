# Implementation Checklist

## Stage 0 — Repository safety
- [ ] Inspect repository, branch, remotes, commit and working tree.
- [ ] Preserve existing work.
- [ ] Create dedicated research branch.
- [ ] Pin RCGP dependency/commit.
- [ ] Record Python and dependency versions.

## Stage 1 — Shared infrastructure
- [ ] Objective interface.
- [ ] Corruption interface with strict policy/logger separation.
- [ ] Sobol initialization.
- [ ] Seed manager.
- [ ] Experiment runner.
- [ ] Raw CSV and JSON logging.
- [ ] Run manifest and status schema validation.
- [ ] Regret and runtime metrics.
- [ ] Tiny end-to-end smoke test.

## Stage 2 — Wave 0
- [ ] J0 RCGP reproduction.
- [ ] J1 fixed-hyperparameter Gaussian identity.
- [ ] M1 bump family and adaptive KL diagnostic.
- [ ] F1 Fisher metric verification.
- [ ] F2 FITR reproduction/prior-art audit.
- [ ] Wave 0 decision report.

## Stage 3 — Wave 1
- [ ] J2 geometry versus corruption count.
- [ ] J3 observable influence estimators.
- [ ] M2 corruption lower-bound diagnostic.
- [ ] M3 oracle adaptation gap.
- [ ] F3 Fisher geometry under corruption.
- [ ] Wave 1 decision report.

## Stage 4 — Wave 2
- [ ] J4 certificate coverage and sharpness.
- [ ] J5 JARBO pilot.
- [ ] M4 minimax scaling.
- [ ] F4 robust Fisher BO pilot.
- [ ] Wave 2 decision report.

## Stage 5 — Wave 3
- [ ] J6 ablations and confirmation.
- [ ] M3 confirmation.
- [ ] F4 confirmation.
- [ ] Final mathematical verification.
- [ ] Final experiment report.
- [ ] Prior-art and novelty audit.
- [ ] Paper recommendation.

## Completion rule
Do not check a box based on code existence alone. The test must run, produce artifacts, pass its acceptance criteria and have a report.
