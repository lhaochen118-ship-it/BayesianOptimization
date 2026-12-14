# Bayesian Optimization Research Execution Specification
## Agent entry point — v1.0

**Repository:** `lhaochen118-ship-it/BayesianOptimization`  
**Research branch inspected:** `claude/dazzling-hawking-e8usvk`  
**Specification date:** 14 December 2026  
**Status:** Research plan; no new theorem or experiment is claimed to have been completed.

## Mission

Investigate three independent research branches for robust Bayesian Optimization (BO). The objective is to discover and validate a genuinely publishable contribution, not to force a positive result.

1. **A — Budget-free RCGP-BO:** extend frequency-constrained, unbounded-magnitude robust GP-BO to an unknown corruption count with a formal regret guarantee.
2. **B — Robust prior selection:** combine prior/kernel selection with robust inference under adversarially corrupted feedback.
3. **C — Trajectory-stable BO:** quantify and control the way one corrupted observation changes future query locations and therefore future information acquisition.

Branch A is the primary candidate. Branch B and C must remain independent research tracks until their own gates are passed. Do not merge their code or claims merely to make a larger method.

## Mandatory corrections to prior claims

- Unknown corruption level is **not new in general**. Fast-Slow GP-UCB (AISTATS 2020) already gives an unknown-budget algorithm and Theorem 10 for a bounded cumulative additive corruption model.
- RCGP-UCB (ICML 2026) studies a different model: the number of corrupted observations is bounded, but corruption magnitudes may be unbounded. Its formal regret analysis uses the corruption count \(T_c\); the paper's experiments estimate \(T_c\) by counting observations outside the P-IMQ plateau. A theorem for that adaptive estimate is not provided there.
- Adaptive prior selection is also not new in general. PE-GP-TS and HP-GP-TS are prior-selection baselines (NeurIPS 2026). A robust scoring rule by itself is not a new contribution.
- The DPD score, robust Bayesian pseudo-posteriors, and RCGP are prior art. The potential contribution is the sequential decision/regret theory under adversarial corruption.
- The reported M2 amplification factor (about 3.3) is a preliminary, policy-specific diagnostic. It is not a minimax lower bound and must be revalidated with paired counterfactual trajectories.

## First actions — do these in order

1. Read `00_AGENT_PROTOCOL.md` completely.
2. Read the current repository's:
   - `OPERATING_RULES.md`
   - `reports/RESEARCH_LOG_AND_HANDOFF.md`
   - `reports/MATHEMATICAL_VERIFICATION.md`
   - `reports/PRIOR_ART_NOTES.md`
   - `reports/PAPER_RECOMMENDATION.md`
   - `src/bo_research/baselines/rcgp_adapter.py`
   - `src/bo_research/corruption/processes.py`
   - `src/bo_research/mabo/adaptive_kl.py`
   - `src/bo_research/mabo/bump_construction.py`
   - `src/bo_research/mabo/policies.py`
3. Verify the repository HEAD and branch before changing files. The branch named above is the inspected branch, not a guarantee that it remains HEAD.
4. Run the existing unit tests and reproduce only the smallest baseline checks needed to establish environment health.
5. Complete Wave 0 for A, B, and C independently. Do not start large sweeps before a written proof-feasibility and novelty review.
6. Start Wave 1 smoke tests only for branches that pass Wave 0.

## Deliverables expected from the Agent

For every wave, save:
- frozen config (`config.yaml`);
- run manifest with commit, environment, seed, and exact command;
- raw per-run data (CSV/Parquet/JSON);
- aggregate metrics and paired confidence intervals;
- figures with axes, units, and sample counts;
- `test_report.md`;
- `status.json` with `PASS`, `FAIL`, or `INCONCLUSIVE`;
- a short decision explaining which next job is allowed.

For every theorem:
- assumptions stated before proof;
- exact theorem statement;
- complete proof, not proof sketch only;
- all uses of prior lemmas cited;
- counterexample search and boundary-case checks;
- an independent proof audit.

## What counts as success

A branch is eligible for a main-track paper only if it has:
1. a defensible novelty claim against the closest work;
2. a mathematically correct theorem that is not a restatement of prior art;
3. a method whose implementation matches the theorem's assumptions;
4. controlled experiments against strong, correctly implemented baselines;
5. a clear empirical result that is not dependent on one seed or one benchmark;
6. reproducible code and a transparent negative-results record.

The requested 90% acceptance target is an ambition, not a statistically defensible probability. Never write that acceptance is guaranteed or that the paper is “90% certain” to be accepted.

## Package contents

- `00_AGENT_PROTOCOL.md`: shared mathematical, implementation, statistics, and gate rules.
- `A_BUDGET_FREE_RCGP.md`: primary research branch.
- `B_ROBUST_PRIOR_SELECTION.md`: independent prior-selection branch.
- `C_TRAJECTORY_STABILITY.md`: independent trajectory-sensitivity branch.
- `REFERENCES_AND_PRIOR_ART.md`: verified prior-art starting set.
- `EXPERIMENT_MATRIX.csv`: machine-readable first-pass test matrix.
- `BO_NeurIPS_Research_Execution_Spec_v1.pdf`: combined human-readable specification.
