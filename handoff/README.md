# Bayesian Optimization Research Handoff
## JARBO · MABO · FRG-BO | Version 1.0

This package is an execution specification for an AI Coding Agent. It translates the research discussion into a staged implementation and experiment plan.

**Primary repository:** https://github.com/lhaochen118-ship-it/BayesianOptimization  
**External RCGP baseline:** https://github.com/EZZERG/RCGP  
**Pinned RCGP commit:** `68bd978dfe4de28aed02184efc64ea343cfa9afc`

## Read in this order

1. `docs/00_AGENT_MISSION.md` — mission, rules and first actions.
2. `docs/01_RESEARCH_DIRECTIONS.md` — the three independent research hypotheses.
3. `docs/02_COMMON_EXPERIMENT_PROTOCOL.md` — data, corruption, benchmarks, metrics and reproducibility.
4. `docs/03_JARBO_TEST_SPEC.md` — J0–J6 test cases and pseudocode.
5. `docs/04_MABO_TEST_SPEC.md` — M1–M4 test cases and pseudocode.
6. `docs/05_FRG_BO_TEST_SPEC.md` — F1–F4 test cases and pseudocode.
7. `docs/06_WAVES_AND_DEPENDENCIES.md` — execution order, gates and parallelism.
8. `docs/07_IMPLEMENTATION_BLUEPRINT.md` — package structure, interfaces and code mapping.
9. `docs/08_REPORTING_AND_ACCEPTANCE.md` — required artifacts, statistics and stop rules.
10. `docs/09_REPOSITORY_AND_REFERENCE_NOTES.md` — repository assumptions and prior-art checklist.

Configuration templates are in `configs/`. JSON output schemas are in `schemas/`. An implementation checklist is in `implementation/`.

## Scope clarification

This ZIP contains a **research specification, test plans, pseudocode, configuration templates and reporting schemas**. It does not claim that the proposed algorithms have already been implemented, that conjectures have been proven, or that experiments have been run.

The Agent must inspect the live repositories and primary papers. If repository state differs from the notes, report the discrepancy and adapt without overwriting existing work.

## First commands

```bash
git clone https://github.com/lhaochen118-ship-it/BayesianOptimization.git
cd BayesianOptimization
git status --short --branch
git remote -v
git branch --show-current
```

Do not overwrite the default branch. Create a dedicated branch only after inspecting the working tree:

```bash
git switch -c research/bo-theory-experiments-v1
```

Start with Wave 0. Do not launch dependent experiments until their gates pass.
