# GAP2 near-tie topology fixture

The old K=32 generator used iid uniform 1D nodes and an RKHS draw of normalized norm 1.5. Best/runner-up gap, location, and kernel correlation co-varied by seed. The new generator changes geometry while keeping the exact reward vector identical under a matched seed. The old generator remains available unchanged via `regime="rkhs"` with fresh instance IDs.

## Protocol

- Interface: `make_instance({"kernel":"matern32","K":32,"instance":935101,"regime":"near-tie-correlated","gap":0.025}) -> Kmat,f`. Policy observes only the Gram matrix and the outcome transcript; never expose the truth vector, permutation, metadata, or attacker decisions.
- Kernel: Matérn-3/2 or Matérn-5/2, d=1, length .20, zero jitter. Arm count from 4 through 32. Both topologies use exactly the same randomized order, edge-band decoys, and their smooth rewards. The first latent role is the best, the second is runner-up; arm IDs are separately permuted.
- Correlated top pair positions .45 and .55 vs separated pair .25 and .75. Their rewards are .56 and .56−gap. Other arms sit inside [0,.10] or [.90,1], and have much lower rewards (≤.21). Register a subset of the gaps .0125, .025, .075 **before policy results**, or use the default .025. The same task seed/replicate should key the exogenous tape for both geometries and both policies.
- Fixed exact target gap across regimes, not fixed realized RKHS norm. The common upper bound is B=1.5. Norm varies with interpolation geometry and is logged as audit metadata. The generic regime passes no gap and retains incidental gaps.
- These are mechanism fixtures, not domain-representativeness evidence. Even off the same reward vector, the topology also changes distances from the two promising arms to the decoys; do not attribute any effect *only* to their mutual separation.

## Proof of the finite RKHS contract

For distinct inputs and strictly positive definite Matérn Gram K, the minimum-norm interpolant is `f_interp(x) = k(x,X)^T K^{-1} y`. Its norm squared is `y^T K^{-1} y`. Cholesky K=LL^T gives this value as `||L^{-1} y||²`. The generator rejects inputs whose fixed reward vector exceeds B; no data-dependent rescaling or regeneration is allowed. Tolerance affects only the floating-point check of prescribed gap, not the construction. Correlation differs between topologies but the drift/noise-free values at each role do not.

## Why these gaps

For a sanity intuition only, with iid Gaussian noise sigma=.25, a balanced oracle observing only the top two options has gap standard error approximately `2 sigma/sqrt(T)`. At T=511/2047 this is .0221/.0111. Thus .0125 and .025 probe ambiguity and .075 is a positive-control separation; actual learn-then-select policies and count corruption can be much harder. This heuristic is not a claim of confidence coverage, positive result, or regret guarantee.

## Fixture smoke

Run `OPENBLAS_NUM_THREADS=1 python smoke_gap2_data.py`, adding `--legacy` with the repo root on PYTHONPATH. Verify all 768 pairs are exact paired rewards, prescribed-gap unique winners, and in the common norm ball; the generic reference 256-case bitwise comparison distinguishes a true new fixture from accidentally rewriting the old benchmark.
