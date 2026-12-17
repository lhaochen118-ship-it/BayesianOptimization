# PCCE-R: exploit a predictable incumbent under an MVR contrast guard

**Decision (exploratory only, 2026-12-17).** Retain this as a separate regret branch.
It is **not** the preregistered CR1 signed-width success. At the same public cap, PCCE-R
beat Clip-K-CW-OFUL on 93/96 original-attack pairs and on 79/96 additional stress pairs;
each phase has only four distinct seeds. Do not interpret these counts as 192 independent
trials, a blind validation, minimax optimality, or an acceptance probability.

## Why this branch

Minimizing the widest contrast and minimizing regret are different. Two complete designs
can both be provably safe in the T3 sense, yet one can spend fewer queries on likely poor arms.
Use a score to propose exploitation, never to certify elimination. Keep the signed CR-KPE fit
on the entire fixed block, with its original lambda, public cap, clipping threshold and q.
Compare to **the same active set** under counterfactual MVR when screening designs, not to the
survivors produced by another run.

## Specification and proof obligations

The pinned base is BayesianOptimization at 6fa13c79351a93981f616461669a9e4ced616642.
The policy sees only public inputs and its past (arm, y). In block h with n=2^h:

1. Build the deterministic MVR schedule m of length n on A, using the base lambda.
   If n<K, the preceding block was invalid, or there is no preceding block, use m.
   A terminal incomplete block and singletons follow the base policy.
2. PCCE-v0 uses the largest preceding-block ridge estimate among survivors.
   PCCE-R maintains per-arm counts and sums over all past observations satisfying |y|<L.
   With feature rows F, these counts c, sums s, and
   \(V_p=\max(\sigma^2,10^{-6}) I+F^\top\operatorname{diag}(c)F\),
   take the first maximizer on A of
   \(\phi_i^\top V_p^{-1} F^\top s+0.6\sigma\sqrt{\phi_i^\top V_p^{-1}\phi_i}\).
   This is a hint, **not** a valid confidence bound. Saturated rows are excluded only from
   this score: they remain in the signed certificate. Filtering the ghost noise sum by
   observed y would be invalid.
3. Compute the reference arm radius
   \(b_0=(B\sqrt{\lambda}+\sigma q)\sqrt{D_0}+2L\min(C,n)D_0\),
   \(D_0=\max_{a\in A}\phi_a^\top V_m^{-1}\phi_a\).
   For shares 0.8, 0.6, 0.4, 0.2 in order, replace the last floor(share*n)
   MVR actions by the leader. Compute the guard below on this whole schedule.
   Accept the first passing share, otherwise use MVR. Actions are immutable through the block.
4. At block end use the base signed certificate on all observations and all pairwise contrasts.
   Never use the leader or pooled data to eliminate an arm directly.

**Lemma 1 (predictability).** All candidates and the accepted schedule are measurable at
block entry. Conditional on the past, all contrast weight vectors for the chosen schedule
are deterministic. The T1 ghost-noise union bound need only cover the actual block and all
registered contrasts, not the discarded designs. No current-block response enters selection.

**Lemma 2 (safe fallback).** For a candidate X let \(V=\lambda I+X^\top X\). For each
unordered pair define \(u=\phi_i-\phi_j,\ v=V^{-1}u,\ w=Xv\) and
\(r_{ij}=B\lambda\|v\|+\sigma q\|w\|_2+2L S_{\min(C,n)}(w)\), where S sums
the largest absolute coordinates **with multiplicity**. Accept only if
\(\max_{ij}r_{ij}\le (1-10^{-12})\,2b_0\).
For MVR itself \(r_{ij}\le2b_0\) without numerical slack: apply triangle inequalities
to the two arm vectors, including the top-C norm, and use T2 for each arm. Each directional
signed increment is no larger than r because the observed clipped values have magnitude
at most L. On the T1 simultaneous event, any optimum remains. For any surviving arm i,
its signed upper endpoint against the optimum is nonnegative up to implementation tolerance.
Its true gap is at most the interval diameter, at most \(2r_{i*}\le4b_0\), plus tolerance.
Hence a dyadic next block of at most 2n pulls inherits the **reference T3 gap envelope**.
This is a direct contrast argument, not a point-radius claim for X. General-domain rates
still require the spectral, discretization and event hypotheses of the base work.

**Lemma 3 (score improvement only).** Each extra replaced action goes to the maximum
pre-block score. Within this nested candidate family the first passing share therefore
maximizes the sum of scores among admissible schedules. No monotonicity of the guard is
assumed, and a better predicted sum need not give better realized regret.

**Cost.** The candidate implementation materializes all unordered pair-by-arm weights,
O(K^3) memory in the full-active case, and sorts each pair for the top-C sum. Keep this
pilot at small K. Before larger K, tile the pairs and verify the same guard, design hashes
and certificate values. Candidate D, median signed width, and pointwise confidence radii
are **not** constrained to decrease. The reference radius alone controls the worst-case
contrast argument.

## Completed paired screens

Protocol: K=24, Matérn-3/2 and 5/2, T=2047 or 8191, public cap 8 or 64, B=1.5,
sigma=.25, delta=.1. Within instance use shared noise tape by time and policy-specific
queries under CountEnv. Equal row weights; each normalized regret is R/(3T).
The ratio is 1 minus the mean normalized regret divided by the comparator mean.

| Trial | Paired wins/ties/losses | Policy | Comparator | Relative reduction |
|---|---:|---:|---:|---:|
| PCCE-v0 vs Clip-K-CW, seeds 2470–2473 | 63/0/33 | .112861 | .115995 | 2.70% |
| PCCE-R vs Clip-K-CW, same cases | 93/0/3 | .075052 | .115995 | 35.30% |
| PCCE-R vs signed MVR, same cases | 96/0/0 | .075052 | .164719 | 54.44% |
| PCCE-R vs Clip-K-CW, seeds 2600–2603 | 79/0/17 | .098399 | .123375 | 20.24% |

PCCE-v0 improved over CW on clean by 34.35% but **worsened** on QA by 15.47%
and VA by 10.05%. The pooled leader was designed after seeing this defect.
The second phase reused the cached pilot baseline records with matching tape hashes.
The later stress phase used fresh seeds and changed the attack family with no change
to the leader parameters or guard. There are four negative mean seed-level deltas
(PCCE-R minus CW) in each phase, too few independent clusters for a reliable tail claim.

| Attack | PCCE-R wins / 32 vs CW | Relative reduction |
|---|---:|---:|
| Clean at positive cap | 31 | 34.60% |
| QA replace top quarter with −L | 32 | 35.99% |
| VA top quarter, nonnegative noise, replace by clean−2L−.1 | 30 | 35.29% |
| QA replace top quarter with −.5 | 19 | 3.38% |
| QA replace the worst arm with +1 | 31 | 32.69% |
| VA top quarter, nonnegative noise, replace by clean−.75 | 29 | 24.57% |

The original overwrite attacks saturate. The leader therefore gets a useful missing-data
signal that is not generally present. The interior −.5 attack narrows the advantage to
3.38%; target this weakness, including nonconstant replacements and delayed attacks,
before pursuing any robustness claim. The stress VA shift is not guaranteed to stay inside
the clipping box for every sample. The per-trajectory attack budget remains enforced.

**Negative mechanism result.** Across the 672 eligible design blocks per phase, the median
of the ratio of the two pre-response median symmetric contrast radii (candidate / MVR,
same A and lambda) was **1.4103** and **1.4141**, respectively. This is worse, not better.
It is not the post-response signed-width endpoint and must not be booked as a CR1 PASS.
The all-pairs coarse guard held, and no optimum loss or coverage failure was observed
over 1,152 completed PCCE-R blocks per phase. These exploratory checks are separate from S11.

**Verification.** Five unit tests passed. One complete row from each of the three raw files
was replayed exactly after packaging. Independent S11 stream [20261217,2701,ix],
512 cases per profile (identity-4, T=127; clean at cap, QA, VA, VA below cap): no joint
coverage failures, optimum losses or policy failures. Per profile one-sided 95% exact
binomial upper bound .005834 < .15. This verifies the registered tiny-kernel diagnostic,
not all real attacks. Results were generated in an isolated local CPU scratch tree with
two processes and one BLAS thread per process. Initial v0 used float64 direct solve
for the guard only (preserved via direct_v0=True); PCCE-R uses float64 Cholesky throughout
the guard and scorer. A replay import failure caused by the optional plotting dependency
was handled by pinning the original pilot generator/adversary helpers in the runner.

## Reproduction

Run from the repository root. Use a fresh path only if replay is required;
published rows are under results/CRKPE/PCCE_EDA. For ordinary review, just read the
summary and raw files. The stored leader rows reuse the baseline file and do not execute
CW again. Output writers refuse to overwrite existing results.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
PYTHONPATH=src python -B -m unittest discover -s tests/crkpe -p test_pcce.py
OUT=$(mktemp -d)
for tier in pcce leader stealth; do
  python experiments/crkpe/run_pcce.py --tier "$tier" --out "$OUT" --workers 2
done
python experiments/crkpe/pcce_summary.py "$OUT"
python experiments/crkpe/pcce_s11.py --out "$OUT/s11.json" --workers 2
~~~

## Next decision, not yet evidence

Freeze PCCE-R before new seeds. On disjoint instances include a matched scorer with
saturated values retained, no bonus, and no guard as **ablations only**. Use equal cells,
seed-clustered deltas and fixed budgets. Prefer the weakest attack profile as a mandatory
noninferiority check. Do not expand to a costly long grid before mechanism and runtime review.

Separate possible refinement: when sigma>0, choose the simultaneous ghost event with strict
clean inclusion |clean|<L (the two-sided tail bound controls ≥); for sigma=0 use |observed|>L.
Observed saturation then certifies a replacement on that event. Deduct certified prior
replacements from the current public cap, and include the known current replacement set
in every candidate support, adding the largest residual signed increments on its complement.
If more forced replacements are observed than the cap permits, record a model-event failure
and do not eliminate. Keep **all** ghost coefficients. For fixed design, the support set
is a subset of the original one, so this refinement cannot widen the signed interval on
the event. Benchmark separately on both saturating and interior attacks.
