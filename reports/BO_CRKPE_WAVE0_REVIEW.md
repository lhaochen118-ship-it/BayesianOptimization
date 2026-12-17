# CR-KPE · Wave 0 independent proof and protocol audit
Date: 2026-12-17. Starting research SHA: `6ee27af2d227b6f8995593d91a837c92e3f340c0`. Code here is a finite prototype. This is not a passed submission gate.

## Theory decisions
- **T1–T3: PASS on this exact-arithmetic proof review.** Fixed/public cap, exact kernel with bounded diagonal and fixed RKHS norm, block choices measurable at block start, upper under conditional sub-Gaussian clean noise; no clean-draw selection by the learner. Conservatism in greedy/tie/elimination numerics is distinct from exact-arithmetic claims. With approximation errors eps_i per greedy score, rederive a D bound with additive sup eps_i; using the measured D preserves the finite certificate when the matrix solve is accurate. A numerical elimination margin contributes the next block length times that margin. Do not promote floating-point results to an unconditional asymptotic theorem.
- **T4: PASS on this exact model review.** Positive iid Gaussian scale; randomized *value-aware* replacement with pathwise count; learner private seeds not observed. First discrepancy can arise on replacement attempt C+1, not before, by stopping. Lower from a smooth bump family and maximal Gaussian coupling plus the standard clean result. No claim for QA-additive, zero noise or RBF. An optional QA-overwrite mixture with tail TV loss is promising but out of the frozen proof/benchmark.
- **P01: provisionally no exact collision among 18 checked sources; not a priority claim.** Strongest overlap: known maximum-variance design + clipping + uniform MIG can be seen as standard synthesis. Matched result for Matérn smoothness above one in this specific FREQ-VA model, and perhaps a separately checked unknown-cap frontier, matter more than a fixed-lambda Cγ upper.
- **Gate:** no blind run yet. A second proof review and preregistered practical checks remain. Out-of-contract caps are never counted as theorem failures. Pilot does not serve as a substitute for either review or confirmatory data.

| Primary source | Narrow novelty comparison |
|---|---|
| [Ezzerg et al.](https://arxiv.org/pdf/2511.15315) | Definition 1 / Theorems 4–5: count-based robust RCGP, different upper, no matching lower of the proposed form. |
| [Bogunovic et al.](https://arxiv.org/pdf/2202.01850) | Algorithm 1 / Theorem 3 / Table 1: robust phased elimination in ADD. |
| [Cai & Scarlett](https://arxiv.org/pdf/2008.08757) | §4.6 Matérn ADD lower, determinism/model distinctions. |
| [Fast–Slow GP-UCB](https://proceedings.mlr.press/v108/bogunovic20a/bogunovic20a.pdf) | §5 unknown total magnitude; not this count model. |
| [Kang et al.](https://arxiv.org/pdf/2305.18543) | §4–5; Lipschitz exponents can overlap for nu below one. |
| [Li & Scarlett](https://proceedings.mlr.press/v151/li22a/li22a.pdf) | Fixed-in-epoch max-variance/pruning is not novel. |
| [Vakili et al.](https://proceedings.mlr.press/v130/vakili21a.html) | Information gain, ingredient. |
| [Janz et al.](https://arxiv.org/pdf/2608.24450) | Corollary 7 provides uniform-in-lambda Matérn IG, not a contribution here. |
| [Scarlett et al.](https://proceedings.mlr.press/v65/scarlett17a/scarlett17a.pdf) | Clean Gaussian Matérn lower used. |
| [Ma & Scarlett](https://arxiv.org/pdf/2610.11082) | Extended clean case. |
| [He et al.](https://arxiv.org/pdf/2205.06811) | Linear ADD confidence weighting; finite-kernel clipped comparator. |
| [Ye et al.](https://proceedings.mlr.press/v202/ye23d/ye23d.pdf) | Contextual ADD and eluder geometry. |
| [Han & Scarlett](https://proceedings.mlr.press/v162/han22f/han22f.pdf) | Kernel attack construction in ADD. |
| [Persistent misspecification](https://arxiv.org/pdf/2605.05967) | Overlap in Fourier/Taylor proof tool, not sparse replacements. |
| [Time-varying adversarial RKHS payoff](https://arxiv.org/pdf/2605.10299) | Different latent objective and regret. |
| [Robust satisficing](https://arxiv.org/pdf/2506.01625) | Input perturbations and threshold objective. |
| [Chen et al.](https://arxiv.org/pdf/2010.04157) | Kernelizable robust regression/contextual bandits with Bernoulli Huber contamination; not pathwise count Matérn. |
| [Liu & Singh](https://proceedings.mlr.press/v206/liu23c.html) | Clean unknown regularity trade-off; related methodology, not unknown corruption. |

## Verification boundary
Two-arm S10 checks on newly implemented code do not rerun the full F12 benchmark. Saved prior reports remain untouched. S11 binomial intervals are per protocol, not universal coverage or evidence of low regret. S14 timings measure evaluator overhead and not end-to-end training. ADD missing action-probability now fails closed in the new protocol; legacy F0 report remains uncorrected and excluded. Stage-0 arithmetic/coverage does not license a practical dominance claim.
