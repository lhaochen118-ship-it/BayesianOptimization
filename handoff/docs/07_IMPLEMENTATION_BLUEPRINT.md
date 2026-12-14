# 07 — Implementation Blueprint: What the Agent Must Code

## 1. Package architecture

```text
src/bo_research/
├── objectives/
│   ├── base.py
│   ├── forrester.py
│   ├── branin.py
│   ├── hartmann.py
│   ├── ackley.py
│   ├── synthetic_gp.py
│   └── bump_family.py
├── corruption/
│   ├── base.py
│   ├── clean.py
│   ├── random_sparse.py
│   ├── periodic.py
│   ├── adaptive.py
│   └── leverage_targeted.py
├── baselines/
│   ├── gp_ucb.py
│   ├── expected_improvement.py
│   ├── thompson_sampling.py
│   ├── rcgp_adapter.py
│   ├── a2rcgp_adapter.py
│   ├── student_t_gp.py
│   └── fitr_adapter.py
├── jarbo/
│   ├── gaussian_conditioning.py
│   ├── influence_oracle.py
│   ├── influence_estimators.py
│   ├── certificate.py
│   ├── acquisition.py
│   └── policy.py
├── mabo/
│   ├── bump_construction.py
│   ├── smoothness_checks.py
│   ├── adaptive_kl.py
│   ├── fano_diagnostics.py
│   ├── corruption_adversary.py
│   ├── expert_bank.py
│   └── aggregation.py
├── frg_bo/
│   ├── fisher_metric.py
│   ├── metric_diagnostics.py
│   ├── trust_region.py
│   └── policy.py
├── diagnostics/
│   ├── numerical.py
│   ├── coverage.py
│   └── outlier_detection.py
├── metrics/
│   ├── regret.py
│   ├── posterior.py
│   ├── classification.py
│   └── runtime.py
└── experiment_runner/
    ├── runner.py
    ├── seeds.py
    ├── logger.py
    ├── manifests.py
    └── aggregation.py
```

## 2. Core interfaces

### Objective

```python
class Objective:
    def evaluate(self, x):
        # Return clean objective value.
        ...
    def optimum(self):
        # Return known or numerically verified optimum.
        ...
    def domain(self):
        # Return normalized bounds.
        ...
```

### Corruption process

```python
class CorruptionProcess:
    def corrupt(self, t, x, clean_y, history):
        # Separate policy-visible observed value from evaluator-only metadata.
        ...
```

Recommended result object:

```python
@dataclass
class CorruptionResult:
    observed_y: float
    logger_metadata: dict  # Never pass this to policy/model.
```

### BO policy

```python
class BOPolicy:
    def initialize(self, initial_X, initial_y):
        ...
    def propose(self):
        # Return next x using only policy-visible history.
        ...
    def update(self, x, observed_y):
        ...
```

### Experiment runner

```python
def run_experiment(objective, policy_factory, corruption_factory, config, seed):
    # 1. Create deterministic RNG streams.
    # 2. Create Sobol initial design.
    # 3. Evaluate clean objective.
    # 4. Corrupt observation.
    # 5. Give policy only observed value.
    # 6. Keep clean value and corruption metadata in evaluator logger.
    # 7. Continue to budget.
    # 8. Compute clean regret and diagnostics.
    # 9. Save raw results and manifest.
    ...
```

## 3. Mathematical helper functions to implement first

1. `solve_spd(S, b)`: Cholesky solve with logged jitter policy.
2. `conditional_covariance(K_AA, K_AB, K_BB)`: Schur-complement calculation.
3. `gaussian_conditioning_delta(...)`: fixed-hyperparameter identity.
4. `compute_influence(g, S)`: \(\sqrt{g^\top S^{-1}g}\).
5. `compute_geometric_factor(u, S)`: \(\sqrt{u^\top S^{-1}u}\).
6. `loo_standardized_residuals(...)`.
7. `fisher_metric_gaussian(...)`.
8. `principal_angles(...)`.
9. `adaptive_trajectory_kl(...)`.
10. `make_compact_bump(...)` and `verify_smoothness(...)`.

Each helper needs unit tests and mathematical tests.

## 4. Test-to-code mapping

| Test | Modules that must exist |
|---|---|
| J0 | `baselines/rcgp_adapter.py`, `experiment_runner/` |
| J1 | `jarbo/gaussian_conditioning.py`, `diagnostics/numerical.py` |
| J2 | `jarbo/influence_oracle.py`, leverage diagnostics |
| J3 | `jarbo/influence_estimators.py`, `diagnostics/outlier_detection.py` |
| J4 | `jarbo/certificate.py`, `diagnostics/coverage.py` |
| J5 | `jarbo/acquisition.py`, `jarbo/policy.py` |
| J6 | ablation config factory, runtime metrics |
| M1 | `mabo/bump_construction.py`, `mabo/smoothness_checks.py`, `mabo/adaptive_kl.py` |
| M2 | `mabo/corruption_adversary.py`, adaptive policy logger |
| M3 | `mabo/expert_bank.py`, `mabo/aggregation.py` |
| M4 | scaling aggregation and log-log analysis |
| F1 | `frg_bo/fisher_metric.py`, numerical diagnostics |
| F2 | `baselines/fitr_adapter.py` |
| F3 | `frg_bo/metric_diagnostics.py` |
| F4 | `frg_bo/trust_region.py`, `frg_bo/policy.py` |

## 5. Important implementation details

### JARBO
- The J1 oracle partition is test-only.
- Use fixed hyperparameters in exact identity test.
- Implement LOO estimator without leaking hidden corruption labels.
- Separate influence proxy from certificate object.
- Certificate API must explicitly state assumptions and calibration status.
- Oracle acquisition variants must be tagged `oracle=True`.

### MABO
- Implement compactly supported bump functions with explicit smoothness parameter.
- Validate support separation.
- Adaptive KL must use sequential policy trajectory.
- Keep adversary information set explicit.
- Distinguish additive and replacement corruption.
- Expert score convention (reward vs loss) must be explicit.

### FRG-BO
- Use autodiff for \(\nabla\mu\) and \(\nabla\log\sigma\).
- Add damping only as configured and log it.
- Report rank, eigenvalues and condition number.
- Do not call a local ellipsoid an exact geodesic ball.
- Match FITR optimizer budgets in comparisons.

## 6. Required tests

### Unit tests
Shapes/dtype, bounds/normalization, deterministic seeds, corruption policy isolation, Cholesky correctness, metric symmetry, serialization and manifest writing.

### Mathematical tests
J1 identity, J1 Cauchy–Schwarz bound, bump smoothness/support, adaptive KL sanity checks against non-adaptive special case, Fisher PSD and finite-difference gradient check.

### Integration tests
One tiny end-to-end run for each direction, one clean run, one sparse-corruption run, and verification that raw/summary artifacts are written.

## 7. Do not over-engineer before gates

Implement shared infrastructure and minimum modules needed for Wave 0 first. Add later modules only when their gate passes. Do not implement all proposed algorithms before validating underlying hypotheses.
