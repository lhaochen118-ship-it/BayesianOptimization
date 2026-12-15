# 06 — Implementation Contract

## Proposed module tree

```text
src/bo_research/frpe/
  __init__.py
  p_imq_constants.py
  precision_aggregation.py
  replication_dilution.py
  design_schedule.py
  epoch_posterior.py
  confidence.py
  elimination.py
  algorithm.py
  budget_cap.py
  diagnostics.py

experiments/
  frpe_s0_pimq_crosscheck.py
  frpe_s1_influence_constants.py
  frpe_s2_replication_dilution.py
  frpe_s3_precision_identity.py
  frpe_s4_clean_coverage.py
  frpe_s5_in_plateau.py
  frpe_s6_magnitude.py
  frpe_s7_rare_switching.py
  frpe_s8_leakage.py
  frpe_finite_screen.py
  frpe_continuous_screen.py
  frpe_budget_free.py
  frpe_lower_bound.py
  frpe_analyze.py

configs/FRPE/{smoke,screening,confirmation}/
results/FRPE/<TEST>/<RUN_ID>/
  config.yaml, manifest.json, raw_results.csv, metrics.json,
  status.json, test_report.md, figures/
```

## Existing code to reuse

| Existing path | Reuse |
|---|---|
| `src/bo_research/core/finite_gp.py` | `ArmPosterior`, `pimq_terms`, kernels, exact precision aggregation |
| `src/bo_research/corruption/freq_env.py` | `FiniteEnv`, `Logger`, FREQ adversaries, random-stream separation |
| `src/bo_research/budget_free/rcgp_layer.py` | `FCModel` as fixed-centre epoch surrogate, after reset semantics review |
| `src/bo_research/budget_free/rcgp_theory_config.py` | RCGP constants; adapt only after stating RKHS/prior assumptions |
| `src/bo_research/mabo/bump_construction.py` | lower-bound family and M1/M2 diagnostics |
| `src/bo_research/mabo/policies.py` | GP-UCB/GP-TS baselines |

## Required interfaces

```python
@dataclass(frozen=True)
class PIMQConstants:
    plateau: float
    shape: float
    sigma: float
    A1: float
    A2: float
    Z_rep: float

def compute_pimq_constants(plateau, function_deviation_bound,
                           shape, sigma) -> PIMQConstants:
    # Deterministic one-dimensional suprema; no data-dependent tuning.
    ...

def precision_aggregate(y_tilde, variance, arm_ids, n_arms):
    # Return per-arm precision, precision-weighted target, and counts.
    ...

def replication_dilution_bound(n, c_count, A1, A2, sigma):
    # Return Z_rep*c_count/sqrt(n); never reads hidden masks.
    ...

class FRPERCGP:
    def ask(self):
        # Return next finite-domain arm.
        ...

    def tell(self, arm, observed_reward):
        # Update active observation batch; no logger access.
        ...

    def diagnostics(self):
        # Epoch, active-set size, n_min and numerical status.
        ...
```

The actual algorithm may expose a batch API, but no-reward-dependent-within-epoch design must be testable.

## Data contracts
Policy-facing record: `(t, arm_id, observed_reward)`.
Logger-only record: `clean_reward, clean_noisy_reward, corruption_value, corrupted_flag, adversary_info_set`.
Policy never receives logger-only record.

## Numerical rules
- Float64 for theorem diagnostics and exact finite-arm GP.
- Cholesky first; fixed declared jitter schedule only.
- Every jitter/fallback logged.
- NaN/Inf ends run as numerical failure.
- Never replace failed query with random arm without marking failure.
- Compare rank-1 updates with exact recomputation.
- Verify individual pseudo-observations equal precision-aggregated posterior.

## Runtime assertions
At every epoch:
- v_i >= sigma²; all \bar v_x>0;
- precision stats match stored a_x,b_x;
- active set nonempty and nested;
- n_h(x)>=n_min,h;
- within-epoch design independent of current-epoch rewards;
- no logger object reachable from policy object graph.

## Output contract
Each run saves immutable config, repo/upstream commit, environment versions, separate seeds, adversary model/information set, queries/observed rewards, logger-only clean/corruption metadata, cumulative/simple regret, active-set sizes, repeat counts/precision, posterior mean/variance, confidence coverage, runtime/numerical events and status.json.

No PASS if raw data or exact config is missing.
