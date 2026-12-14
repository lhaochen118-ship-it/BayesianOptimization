# J0 — Official RCGP Reproduction (v1.0)

**Status: INCONCLUSIVE on the frozen PASS rule. Decision: baseline USABLE (J3/J5 allowed) with a documented caveat.**

## What was run
- **Code:** EZZERG/RCGP at the pinned commit `68bd978dfe4de28aed02184efc64ea343cfa9afc`, unmodified (`git status --porcelain` empty after the runs).
- **Environment:** `uv sync` from the upstream `uv.lock` (torch 2.8.0, botorch 0.15.1, gpytorch 1.14, numpy 1.26.4, scipy 1.12.0, Python 3.12). The only environment addition is the system tool `swig`, needed to build `box2d-py` (a gymnasium extra).
- **Hardware:** Kaggle CPU, 2 independent sessions on different accounts: run A and run B.
- **Experiment:** the original `experiments/synthetic/forrester_adversarial.py` with its own config. 10 seeds, 100 iterations + 5 initial points. Time-budget corruption with C = T^{1/3}, adversarial strategy, magnitude ±20 (standardised), noise std 1. Methods: GP, RCGP, A2RCGP, Student-t, DiagnosticGP.

## Results
| Check | Result |
|---|---|
| `uv sync` | OK (with `swig` installed) |
| `uv run pytest tests -q` | **FAIL**: collection error (`tests/test_evaluators.py` imports the missing module `bo_framework.evaluators`). Ignoring that file gives 27 failed, 1 passed, 1 error (e.g. `PlateauIMQ.__init__() got an unexpected keyword argument 'sigma'`). Reproduced identically in a local container, so it is the upstream state, not our environment. |
| Original Forrester script | runs to completion in both sessions (≈75 min each) |
| Reproducibility A vs B | **bitwise identical** for all 50 (model, seed) runs: max |ΔX| = 0, max |Δ cumulative regret| = 0 |

Final cumulative regret over 10 seeds (run A; run B identical):

| Method | Mean | Median | Std | 95 % CI (mean) | Mean final simple regret |
|---|---|---|---|---|---|
| A2RCGP | 273.0 | 227.5 | 91.6 | [216.2, 329.8] | 0.000 |
| RCGP | 338.1 | 282.8 | 147.4 | [246.7, 429.4] | 0.000 |
| DiagnosticGP | 436.6 | 455.0 | 79.7 | [387.2, 486.1] | 0.000 |
| Student-t | 727.5 | 448.7 | 540.3 | [392.6, 1062.3] | 1.479 |
| GP | 730.3 | 552.6 | 425.0 | [466.9, 993.7] | 0.028 |

Figures: `figures/regret_comparison_multiseed.png`, `figures/regret_simple_multiseed.png`. Per-run data: `individual_runs.csv`. Original config: `original_config.json`.

## Interpretation
The robust methods (A2RCGP, RCGP) roughly halve cumulative regret relative to GP under this adversarial Forrester setting. This is qualitatively consistent with the paper's claim. The exact published numbers have **not** been compared, because the paper PDF has not yet been read; this is listed as an open deviation. The upstream unit-test suite is stale relative to the library API at this commit. The models used by the experiment scripts run and are deterministic.

## Deviations / limitations
- The frozen PASS rule requires the original tests to pass, and they do not (an upstream issue; we did not modify upstream).
- No numeric comparison with the published tables yet.
- `environment.txt` captured the Kaggle system packages, not the uv venv. The authoritative versions are those in the upstream `uv.lock` listed above.

## Decision
The baseline is trustworthy for our purposes: it is unmodified, runs, is bitwise reproducible and behaves qualitatively as claimed. **J3 and J5 are allowed**, carrying the caveat "upstream tests stale". Our adapter (`src/bo_research/baselines/rcgp_adapter.py`) uses exactly the upstream `rcgp_kwargs` of this script.
