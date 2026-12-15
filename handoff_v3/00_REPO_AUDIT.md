# 00 — Repository Audit and Evidence Ledger

## Repository inspected
- Repository: `lhaochen118-ship-it/BayesianOptimization`
- Research branch: `claude/dazzling-hawking-e8usvk`
- External RCGP pin recorded in repo: `68bd978dfe4de28aed02184efc64ea343cfa9afc`
- Agent must re-check current HEAD before editing. Do not assume this branch is unchanged.

## Existing code to preserve

### Exact finite-arm GP/RCGP engine
`src/bo_research/core/finite_gp.py`
- `ArmPosterior` represents finite-arm GP posterior by mean/covariance.
- `add()` performs exact rank-1 conditioning.
- Repeated observations aggregate exactly by precision:
  \(a_x=\sum_i1/v_i,\ b_x=\sum_i\widetilde y_i/v_i,\ \bar y_x=b_x/a_x,\ \bar v_x=1/a_x\).
- `pimq_terms()` implements:
  \(v_i=\sigma^2(1+(e_i/c)^2)\),
  \(\widetilde y_i=y_i+2\sigma^2\operatorname{sign}(r_i)e_i/(c^2+e_i^2)\).
- This exact precision aggregation is the key primitive for FRPE-RCGP.

### Corruption environment
`src/bo_research/corruption/freq_env.py`
- Separate objective/noise/adversary/policy random streams.
- Logger-only channel stores clean rewards and corruption metadata.
- FREQ, ADD, CLEAN and REP are distinct models.
- `FreqQueryAdaptive` is the primary adversary: sees past/current query, not fresh noise.
- `FreqValueAdaptive` is a stronger stress test, not covered by the primary theorem unless separately proved.

### Existing RCGP models
`src/bo_research/budget_free/rcgp_layer.py`
- `FCModel`: fixed centre and plateau.
- `A2Model`: adaptive-centre model.
- New theorem starts with fixed-centre FC-RCGP only. Do not claim A2 coverage without another proof.

### Theory constants
`src/bo_research/budget_free/rcgp_theory_config.py`
- Transcribes finite-domain RCGP constants.
- Existing configuration uses a finite-domain GP-prior case. New theorem must explicitly choose frequentist RKHS bound \(B_k\), finite-domain GP prior, or separate the two. Do not mix assumptions.

### Old layer implementation
`src/bo_research/budget_free/layered.py`
- Ports Fast-Slow GP-UCB Algorithm 3.
- Old MS-FRCGP failed because exact RCGP theory width inherits \(\Psi(T_c)\), producing a large clean-regime penalty and impractical widths.
- Do not reuse unchanged.

### MABO/bump tools
- `src/bo_research/mabo/adaptive_kl.py`
- `src/bo_research/mabo/bump_construction.py`
- `src/bo_research/mabo/policies.py`
- `experiments/m3_adaptive_experts.py`
These are for later lower-bound/adaptation work, not evidence of an existing regret theorem.

## Previous research decisions

### A — MS-FRCGP: STOP
`reports/A_wave0/A_WAVE0_REPORT.md`, `reports/SPEC_V2_RESEARCH_LOG_AND_HANDOFF.md`
- Fast-Slow unknown-ADD reproduction passed invariants but had about 5.8x clean regret versus GP-UCB in the tested cell.
- Exact FC-RCGP-UCB with oracle \(T_c\) had very wide, practically vacuous bands.
- Plateau count missed in-plateau corruptions; practical plateau settings also produced false positives.
- MS-FRCGP had near-linear clean regret; A7 failed.
- FC-RCGP-UCB with `T_c=0` can be competitive under huge outliers but is not robust to in-plateau corruption.

### B — DPD-HP-RCGP-TS: STOP as stated
- DPD bounded one-step hyperprior score/log-odds movement.
- It did not establish a regret theorem.
- Corruption in an old observation contaminated future predictive distributions; induced drift persisted.
- DPD selector did not beat best fixed robust prior in hindsight.

### C — Gibbs-RCGP: STOP
- Softmax TV lemma was proved.
- Proposed per-step trajectory sensitivity theorem was false; a counterexample was found.
- Corrected coupling bound was vacuous.
- Gibbs randomization did not beat deterministic RCGP-UCB; clean regret cost was material.
- GP-UCB amplification did not survive common-random-number revalidation at T=512.
- GP-TS showed a policy-specific effect, not a stable main contribution.

### MABO — continue theory, not yet a theorem
`results/M3C/test_report.md`
- 30 fresh paired seeds, d=2, T=100, true C in {0,1,3} included in expert bank.
- Adaptive expert strategy had median oracle ratio 1.03 and beat fixed baseline in 5/6 cells.
- Expert weights tracked C better than smoothness.
- Limitations: true C included in bank; one horizon/dimension; one learning rate/clipping level; no regret theorem.
- Preserve as optional second-stage project.

## Run-count reconciliation
- Spec v2 summary: 28 tests and 63,214 runs.
- Merged negative-results draft: 96,594 runs across earlier and Spec v2 phases combined.
- These have different scopes. No new FRPE-RCGP run is included.

## Existing theorem notes
`reports/RCGP_TC0_ROBUSTNESS_THEORY.md`
- Theorem A: known-count, fixed-centre, magnitude-free PF-RCGP-UCB confidence/regret result. It still has regret multiplied by \(\sqrt{T\gamma_T}\), and count is an oracle input.
- Theorem B: two-arm counterexample showing FC-RCGP-UCB with \(T_c=0\) can lock out the optimum after in-plateau corruption.
- Proposition C: very large outliers can have near-zero effective influence under FC[0], while in-plateau corruption remains dangerous.
- These motivate FRPE-RCGP; they do not prove it.

## Preserve existing workshop draft
`reports/WORKSHOP_PAPER_MERGED.md` is a negative-results draft. Keep it separate; do not overwrite it with FRPE-RCGP work.

## Files Agent must re-read
`reports/RESEARCH_LOG_AND_HANDOFF.md`, `reports/RCGP_TC0_ROBUSTNESS_THEORY.md`, `reports/MATHEMATICAL_VERIFICATION.md`, `reports/PRIOR_ART_NOTES.md`, `reports/WORKSHOP_PAPER_MERGED.md`, `src/bo_research/core/finite_gp.py`, `src/bo_research/corruption/freq_env.py`, `src/bo_research/budget_free/rcgp_layer.py`, `src/bo_research/budget_free/rcgp_theory_config.py`, `src/bo_research/mabo/bump_construction.py`, `results/M3C/test_report.md`, `results/TC0_THEORY/coverage_summary.csv`.

This audit is a navigation guide, not a substitute for reading current source files.
