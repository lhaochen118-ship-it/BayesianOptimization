# 00 — Agent Mission and Execution Contract

## 1. Mission

Act as a mathematical AI researcher and research engineer. Turn three proposed Bayesian Optimization directions into reproducible, falsifiable experiments and carefully separated algorithm implementations:

- **A — JARBO:** Influence-Geometry Robust Bayesian Optimization.
- **B — MABO:** Minimax-Adaptive Bayesian Optimization.
- **C — FRG-BO:** Fisher–RKHS Geometry Bayesian Optimization.

The goal is not to maximize job count or produce three complicated algorithms. The goal is to establish whether any direction has a mathematically valid, genuinely new and empirically useful contribution.

## 2. Scientific maturity labels

Every claim and implementation must be labelled as one of:

1. **Established:** follows from a standard result under stated assumptions.
2. **Derived in this project:** fully proved in the project, with assumptions and proof recorded.
3. **Conjectured:** plausible but not proved.
4. **Empirical heuristic:** implemented and evaluated, but without a guarantee.
5. **Oracle diagnostic:** uses hidden clean labels, corruption masks or true nuisance parameters; never deployable.

Never present an empirical heuristic as a theorem. Never present an oracle diagnostic as a deployable method.

## 3. Research questions

### JARBO
Can a data-observable influence estimate produce a mathematically valid, less conservative uncertainty certificate than a bound based mainly on corruption count?

The most important unresolved item is the **observable influence certificate**. The exact Gaussian identity is not itself a proof that hidden-corruption influence can be estimated safely online.

### MABO
What are the BO-specific minimax lower bounds under unknown smoothness and sparse adversarial corruption? Can an adaptive policy approach an oracle that knows smoothness and corruption budget?

Regression lower bounds cannot simply be copied into adaptive BO. Account for the policy's adaptive query trajectory.

### FRG-BO
Does robust posterior-induced Fisher geometry provide a new theoretical or practical benefit beyond existing Fisher trust-region BO, including FITR?

A Fisher metric or Fisher trust region alone is not a novel contribution. The branch must establish a differentiating result, such as robustness/stability guarantees, a new effective-dimension result, or a validated algorithmic advantage.

## 4. Non-negotiable rules

1. Inspect the target repository and current branch before writing files.
2. Do not overwrite existing code, branches, data or experiment outputs.
3. Pin all external baselines to exact commits or releases.
4. Preserve upstream RCGP; build adapters rather than modifying its source.
5. Use paired seeds and identical objective/noise/corruption schedules across methods.
6. The algorithm must not receive hidden corruption labels, clean observations or true corruption magnitudes.
7. Oracle variants may use hidden information only for diagnostics and must be labelled ORACLE.
8. Use float64 for mathematical identity checks.
9. Use Cholesky solves for SPD systems; do not explicitly invert matrices in production code.
10. Log numerical failures; do not silently discard unstable runs.
11. Do not launch a dependent job if its gate fails.
12. Do not run dense hyperparameter sweeps.
13. Do not fabricate results, theorem statements, citations or paper claims.
14. Negative results must be preserved and reported.
15. Re-check novelty against primary papers before making a submission claim.

## 5. Definition of done

A test is complete only when it has:
- A frozen configuration.
- A run manifest with commit, environment and seeds.
- Raw per-run outputs.
- Aggregated metrics and uncertainty intervals.
- A report stating hypothesis, method, result, limitations and decision.
- A machine-readable status file conforming to `schemas/status.schema.json`.

A research direction is not complete merely because code runs. It must also have a mathematical status, an empirical status and a prior-art assessment.

## 6. Initial actions

1. Inspect the target repository.
2. Record `git status`, branch, remotes and commit.
3. Inspect the external RCGP repository at the pinned commit.
4. Run its original tests and one documented experiment without modifying it.
5. Create the new project structure only after repository inspection.
6. Start Wave 0.
