# 02 — Common Experimental Protocol

## 1. Search spaces

Normalize continuous inputs to \([0,1]^d\). Use dimensions selectively:
- \(d=1\): basic validation.
- \(d=2\): geometry and visualization.
- \(d=6\): moderate-dimensional test.
- \(d=10\): dimensional scaling.
- \(d=20\): stress test.
- \(d=50\): FRG-BO only after smaller-dimensional gates pass.

## 2. Benchmark functions

| Function | Dimension | Purpose |
|---|---:|---|
| Forrester | 1 | RCGP reproduction and 1-D robustness |
| Branin | 2 | Multimodal optimization |
| Hartmann6 | 6 | Moderate-dimensional optimization |
| Ackley | 10, 20 | High-dimensional stress test |
| Synthetic GP sample | 2, 6, 10 | Posterior identity and calibration |
| Anisotropic quadratic | 10, 20, 50 | Geometric/effective-dimension tests |

Use the same objective realization for all methods in a paired comparison. Save synthetic GP function seeds and parameters.

For benchmarks without known analytical optima, create a high-accuracy reference optimum using dense sampling and multi-start optimization. Report the reference procedure and residual uncertainty. Never use a different reference optimum for different methods.

## 3. Observation model

\[
y_t=f(x_t)+\epsilon_t+c_t,\qquad
\epsilon_t\sim\mathcal N(0,\sigma^2).
\]

The algorithm receives only \((x_t,y_t)\). The experiment logger may retain clean values and corruption labels, but these must not be exposed to the policy.

```python
class CorruptionProcess:
    def corrupt(self, t, x, clean_y, history):
        # Return policy-visible observed_y separately from logger-only metadata.
        ...
```

## 4. Corruption regimes

- **C0 Clean:** \(c_t=0\).
- **C1 Random sparse:** choose at most \(C\) indices uniformly; add \(+A\) or \(-A\).
- **C2 Periodic:** corrupt every \(q\)-th observation until budget is exhausted.
- **C3 Adaptive adversarial:** after seeing the queried location and, in the strongest declared setting, clean objective value, choose a corruption sign designed to mislead the optimizer.
- **C4 Leverage-targeted:** select high-leverage observations. Use as a diagnostic; do not use future information in an online adversary.

Always specify whether the adversary is oblivious or adaptive and what information it can see.

## 5. Corruption budgets and magnitudes

For total query budget \(T\), select regimes from:

\[
C\in\{0,\lfloor T^{1/7}\rfloor,\lfloor T^{1/4}\rfloor,
\lfloor T^{1/3}\rfloor,\lfloor\sqrt T\rfloor\}.
\]

Use normalized corruption magnitudes \(A\in\{10,100,1000\}\). Use \(10^6\) only for numerical stress tests.

## 6. Initialization and query budgets

Use Sobol initialization:

\[
n_{init}=\min(20,\max(5,2d+1)).
\]

Initial observations count toward total budget.
- Pilot: \(T=100\).
- Confirmation: \(T=200\).
- Minimax scaling: \(T\in\{64,128,256\}\).

## 7. Seeds

- Pilot: 5 seeds.
- Main screening: 20 seeds.
- Confirmation: 30 seeds.

Use paired seeds across methods. A seed must determine the same objective realization, initial Sobol design, noise sequence and corruption schedule across compared algorithms. For adaptive corruption, policy-specific queried points necessarily differ; document the adversary's policy and random stream.

## 8. Baselines

| ID | Method | Role |
|---|---|---|
| B-GP | Standard GP-UCB | Non-robust baseline |
| B-EI | Expected Improvement | Standard BO reference |
| B-TS | GP Thompson Sampling | Alternative exploration |
| B-RCGP-S | Stable RCGP-UCB | Main robust baseline |
| B-RCGP-A | Adaptive RCGP-UCB | Main adaptive robust baseline |
| B-A2 | A2RCGP | Additional robust baseline |
| B-ORACLE | Clean GP-UCB | Hidden-clean diagnostic only |
| B-STUDENT | Student-t GP | Optional robustness baseline |
| B-FITR | FITR | Required FRG-BO comparator |

Use the official RCGP implementation and preserve its original configuration before making adapters or extensions. Confirm exact algorithm variants and paper settings from the primary source.

## 9. Metrics

Cumulative and simple regret:
\[
R_T=\sum_{t=1}^T[f(x^*)-f(x_t)],
\qquad
r_T=f(x^*)-\max_{t\leq T}f(x_t).
\]

Posterior RMSE:
\[
RMSE=\sqrt{\frac1N\sum_i(\mu(x_i)-f(x_i))^2}.
\]

Coverage:
\[
Coverage=\frac1N\sum_i\mathbf1\{f(x_i)\in[L(x_i),U(x_i)]\}.
\]

Outlier detection: precision, recall, F1, AUPRC, false-positive rate.

Runtime: wall-clock time, model-fit time, acquisition optimization time, Cholesky count, peak RAM/VRAM, condition number.

Regret must use the clean objective, never the corrupted observed value.

## 10. Numerical rules

- Float64 for theorem/identity verification.
- Use Cholesky solves for SPD systems.
- Do not explicitly form \(S^{-1}\) in production code.
- Add adaptive jitter only with a logged policy.
- Record condition numbers and failed Cholesky attempts.
- Do not silently drop unstable runs.
- Separate numerical precision tests from performance tests.
- Use the same acquisition optimizer budget across methods.
- Cache matrices only when the cache remains mathematically valid.

## 11. Statistical analysis

For each comparison report mean and median cumulative regret, standard deviation, 95% confidence interval, paired bootstrap interval, win rate, simple regret and runtime.

Use paired analysis because seeds and environments are matched. Do not select only favorable seeds. Do not hide failed runs. Predefine the primary metric for each test before running it.
