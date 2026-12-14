# 00 — Shared Agent Protocol

## 1. Scientific operating rules

### 1.1 Do not optimize for a desired conclusion

The goal is to discover whether a branch works. A negative result is a valid outcome. Do not:
- invent novelty because the branch name sounds new;
- describe an unproved conjecture as a theorem;
- alter pass rules after seeing results;
- silently drop failed seeds or difficult benchmarks;
- tune against the test set and report it as held-out;
- compare a new method with a deliberately weak or incorrectly configured baseline;
- claim a general improvement from one objective or one dimension.

The three branches are independent. A failure in A must not invalidate B or C, and a success in one branch must not be used as evidence for another.

### 1.2 Information separation

The policy may use only:
- query history;
- observed rewards;
- public model configuration;
- its own random state.

The policy must never use:
- clean objective values after an observation is corrupted;
- true corruption masks;
- true maximizer location;
- true corruption count \(C\);
- future noise or future adversary decisions.

The environment/logger may retain these values for evaluation, but they must be passed through a separate logger-only channel. Add tests that fail if policy code reads logger metadata.

### 1.3 Reproducibility

- Pin the repository commit, external RCGP commit, Python, PyTorch, BoTorch, GPyTorch, and all package versions.
- Use float64 for theory diagnostics and exact GP calculations unless a method explicitly requires otherwise.
- Record separate random streams for objective generation, observation noise, policy sampling, and adversary randomization.
- Use common initial designs and paired seeds across baselines.
- Never let a baseline see a different objective realization or more evaluations.
- Preserve every raw run, including numerical failures. A fallback-to-random query must be logged as a policy failure, not silently counted as a valid step.

## 2. Formal problem models — do not conflate them

### Model FREQ: frequency-constrained, unbounded-magnitude corruption

\[
y_t=f(x_t)+\epsilon_t+c_t,\qquad
|\{t:c_t\ne0\}|\le C.
\]

- \(C\) is the number of corrupted rounds.
- \(c_t\) may have arbitrary finite magnitude; mathematical statements may allow an unbounded limit if the RCGP assumptions support it.
- Primary adversary: observes the past and current query \(x_t\), but not the fresh noise \(\epsilon_t\).
- Stronger adversary: may also observe the current clean noisy observation before replacing it. This is a separate, stronger stress test and must not be silently mixed into the primary theorem.

### Model ADD: bounded cumulative additive corruption

\[
y_t=f(x_t)+\epsilon_t+c_t,\qquad
\sum_{t=1}^{T}|c_t|\le C_{\rm add}.
\]

This is the model relevant to Fast-Slow GP-UCB. Its corruption budget is not the same as the frequency count \(C\).

### Model REP: replacement corruption used by M1/M2

On a selected round, the adversary replaces the observation with a draw from a reference law, e.g.
\[
y_t=f_0(x_t)+\epsilon_t.
\]
That round contributes zero conditional KL between the two hypotheses in the M1/M2 construction. This is a useful diagnostic model, not a substitute for FREQ or ADD.

### Model CLEAN

\[
y_t=f(x_t)+\epsilon_t,\quad \epsilon_t\sim N(0,\sigma^2)
\]
or the explicitly declared sub-Gaussian alternative.

Every report must name the model and adversary information set. A result under REP cannot be presented as a result under FREQ.

## 3. Objective and metrics

Use the clean objective \(f\) for all regret metrics, even when observations are corrupted.

- Cumulative regret:
  \[
  R_T=\sum_{t=1}^{T}[f(x^\star)-f(x_t)].
  \]
- Simple regret: \(r_T=f(x^\star)-\max_{t\le T}f(x_t)\).
- Best-so-far objective: \(\max_{t\le T}f(x_t)\).
- Corruption detection: precision, recall, F1, false-positive rate, false-negative rate; only where a method actually outputs a detector.
- Confidence validity: empirical coverage of the claimed posterior/confidence interval.
- Computation: wall-clock time, model-fit time, peak RAM, query optimization time, and numerical failure count.
- Adaptation gap: compare to both the true-parameter oracle and the best fixed candidate in the bank. Do not assume the true-parameter oracle is the best finite-horizon expert; M3 already showed that it may not be.

## 4. Statistics protocol

| Stage | Seeds | Purpose |
|---|---:|---|
| Unit/smoke | 3–5 | Verify code paths and invariants; no performance claim |
| Screening | 20–30 | Estimate effect size and variance |
| Confirmation | 50 | Paired confirmation of a frozen hypothesis |
| High-variance final | 100 if needed | Only when 50-seed intervals remain inconclusive |

- Use paired bootstrap intervals for paired regret differences or ratios; report 95% intervals.
- Report median and mean, not one or the other only.
- Report win rate and per-problem results, not just an aggregate score.
- Correct for multiple comparisons in confirmatory claims (Holm or a predeclared equivalent).
- Freeze the primary metric and pass rule before the confirmation wave.
- Do not interpret a confidence interval containing 1 as proof of equivalence.
- Do not declare a method better because its point estimate is lower if the paired interval is wide or crosses zero.
- Keep exploratory results labelled exploratory.

## 5. Wave gates

### Wave 0 — mathematical and prior-art falsification (CPU / reading only)

Required:
1. Read the full closest papers, not abstracts only.
2. Build a claim-by-claim prior-art table.
3. Write assumptions and the proposed theorem.
4. Search for an impossibility result or a small counterexample.
5. Derive the proof skeleton and identify every nontrivial lemma.
6. Check whether the theorem is genuinely stronger than a direct corollary of existing work.

**PASS:** no fatal counterexample found; novelty boundary is explicit; proof route is credible and independently reviewed.  
**FAIL:** theorem is already implied by prior work, assumptions make the result vacuous, or a counterexample disproves the central claim.  
**INCONCLUSIVE:** a key prior paper or proof ingredient is missing.

### Wave 1 — smoke tests

Use small finite domains first. Verify all mathematical invariants, deterministic replay, no oracle leakage, numerical stability, and the qualitative effect predicted by the theorem.

**PASS:** all invariants pass, no silent failures, and at least one preregistered nontrivial signal appears without a clean-regime collapse.  
**FAIL:** implementation violates the model, a claimed invariant fails, or the method is dominated in every intended regime.  
**INCONCLUSIVE:** too few observations or numerical instability prevents interpretation.

### Wave 2 — screening

Use 20–30 seeds, several objectives, corruption magnitudes, and at least two adversary information sets. Use a sparse, predeclared parameter grid.

**PASS:** the effect replicates, paired uncertainty is informative, and the result is not isolated to one objective.  
**FAIL:** effect disappears or is explained by a baseline/configuration bug.  
**INCONCLUSIVE:** variance remains too large; design one targeted test only.

### Wave 3 — confirmation and generalization

Use 50–100 seeds, stronger baselines, more dimensions, and a held-out benchmark set. Include BO-Arena-compatible tasks where applicable, but inject corruption through a documented wrapper because BO-Arena itself is a benchmark platform, not a corruption benchmark.

**PASS:** confirmatory intervals support the claim, theorem assumptions match code, and independent reproduction succeeds.  
**FAIL:** the claim does not survive confirmation.  
**INCONCLUSIVE:** state exactly which additional experiment would resolve it.

## 6. Benchmark and baseline policy

Required baseline set is branch-specific, but the common rules are:

- Reproduce standard GP-UCB and GP-TS.
- Reproduce official RCGP-UCB/FC-RCGP-UCB/A2-RCGP-UCB from the pinned upstream implementation.
- Include Fast-Slow GP-UCB with unknown \(C_{\rm add}\) when testing unknown corruption budgets.
- Include RGP-PE for robust elimination.
- Include PE-GP-TS and HP-GP-TS for prior selection.
- Compare on finite-domain synthetic problems first; then continuous low-dimensional problems; then selected BO-Arena/Bencher tasks.
- Use the official maintained `bo-arena` package, not the archived NeurIPS-paper ablation repository.
- The corruption wrapper must be applied identically to every method and must preserve the benchmark's evaluation budget.

## 7. Repository integration rules

Do not rewrite the existing JARBO, FRG-BO, or MABO modules. Add new, isolated packages:

```text
src/bo_research/
  budget_free/
  robust_prior/
  trajectory_stability/
experiments/
  a_*.py
  b_*.py
  c_*.py
results/
  A*/
  B*/
  C*/
reports/
  A*/
  B*/
  C*/
```

Before implementation, inspect the actual tree and existing import conventions. The names above are a proposed layout, not permission to create duplicate infrastructure.

Keep upstream RCGP read-only. Extend `rcgp_adapter.py` or add a new adapter without modifying the upstream checkout.

The existing adapter uses a Forrester-oriented configuration (`plateau_width=0.75`, empirical scale). That configuration is not automatically a theory-valid universal setting. Add a separate theory-config path and document every parameter.

## 8. Required status file

Every test must emit:

```json
{
  "test_id": "A1",
  "status": "PASS | FAIL | INCONCLUSIVE",
  "hypothesis": "...",
  "model": "FREQ | ADD | REP | CLEAN",
  "seeds": 0,
  "total_runs": 0,
  "failed_runs": 0,
  "primary_metric": "...",
  "pass_rule": "...",
  "limitations": [],
  "next_jobs_allowed": [],
  "commit": "...",
  "timestamp_utc": "..."
}
```

Do not mark a test `PASS` solely because every process exited successfully.
