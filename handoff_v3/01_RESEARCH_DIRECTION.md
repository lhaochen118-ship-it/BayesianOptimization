# 01 — Research Direction: FRPE-RCGP

## Main question
Can GP-BO handle (i) at most C corrupted rounds, (ii) arbitrary corruption magnitude, (iii) corruption hidden inside the P-IMQ plateau, while obtaining an additive corruption-dependent regret term?

## Prior-art boundary
- Fast-Slow GP-UCB (AISTATS 2020): unknown bounded cumulative additive corruption; not unbounded-magnitude FREQ.
- RGP-PE (NeurIPS 2022): rare switching, repeated actions, phased elimination; additive \(C\gamma_T^{3/2}\) under bounded cumulative additive corruption.
- RCGP-UCB (ICML 2026): frequency-constrained corruption with possibly unbounded magnitude; does not establish the new replication-dilution/rare-switching theorem.
- Robust Thompson Sampling (AISTATS 2026): stochastic MAB/contextual linear bandits under total-magnitude poisoning; not nonparametric GP with FREQ count.
- RCaGP (NeurIPS 2025): robust computation-aware GP approximation; include in scaling/approximation boundary.
- PE/HP-GP-TS (NeurIPS 2026): adaptive GP prior selection; not the present main problem.
- Cai & Scarlett (ICML 2021): GP-bandit lower bounds; adapt methodology but prove the exact FREQ model.

Do not claim “first” until full papers, appendices, references and follow-up work are audited.

## Why this is different from stopped branches
- No plateau-flag count estimator: prior tests show in-plateau corruption is invisible.
- No old MS-FRCGP \(\Psi(C)\) layer: it caused clean-regime failure.
- No DPD hyperprior predictive-score update: persistent indirect corruption drift broke the regret proof.
- No Gibbs trajectory smoothing: not competitive in the existing tests.
- Use repeated queries and precision aggregation to dilute in-plateau corruption, while P-IMQ limits very large outlier influence.

## Main algorithm
FRPE-RCGP uses epochs:
1. Build a batch of distinct candidate points using only input/kernel geometry.
2. Rarely switch the candidate point during design construction.
3. Repeat each selected point.
4. Convert observations to RCGP pseudo-observations \((\widetilde y_i,v_i)\).
5. Aggregate repeated observations by precision.
6. Fit an epoch-local heteroscedastic GP posterior.
7. Eliminate only at epoch boundaries using robust confidence bounds.

Within-epoch query design must not depend on current-epoch rewards.

## New mathematical mechanism
For each repeated point x:
\[
S_x=\sum_{i:x_i=x}v_i^{-1},\quad
\bar v_x=S_x^{-1},\quad
\bar y_x=S_x^{-1}\sum_{i:x_i=x}\widetilde y_i/v_i.
\]
Let C_x be corrupted count among n_x repetitions. Prove:
\[
|\bar c_x|/\sqrt{\bar v_x}\le Z_{\rm rep}C_x/\sqrt{n_x}.
\]

## Target hierarchy
Primary conjecture:
\[
R_T\le\widetilde O(\sqrt{T\gamma_T}+Z_{\rm rep}C\gamma_T).
\]
Conservative fallback:
\[
R_T\le\widetilde O(\sqrt{T\gamma_T}+Z_{\rm rep}C\gamma_T^{3/2}).
\]
Do not assume either exponent. Derive the phase sum.

## Budget-free corollary
For a proved rate \(\widetilde O(\sqrt{T\gamma_T}+Z_{\rm rep}CG(\gamma_T))\), set:
\[
C_{\rm cap}(T)=\left\lfloor
\frac{\sqrt{T\gamma_T}}{Z_{\rm rep}G(\gamma_T)}
\right\rfloor.
\]
The algorithm then does not need true C and has clean-order regret when C≤C_cap. This is a conservative robustness-radius guarantee, not full adaptation to arbitrary C.

## Secondary question
After the known-cap theorem passes, test a multi-cap FRPE master. The old M3C result is promising empirical evidence but no regret theorem. Smoothness adaptation is out of scope for the first paper.
