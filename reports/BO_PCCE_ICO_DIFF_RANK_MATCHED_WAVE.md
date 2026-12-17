# PCCE-DIFF-RANK: matched stock trajectories

Fresh synthetic PCCE-R trajectories with exact upstream policy source pinned
to d2296b72ebaf915c0f9f12fa8bbd35c737f19bfc. Stock method sampled all queries;
terminal overlays are read-only and an independent twin was checked at
every action. No legacy or real-data holdout was accessed.

## Method, independent episodes and controls

K=8; sigma=.25; matched Gaussian noise and true objectives across all
variants within each family/cap/attack cell. Normalized RKHS function norm
never exceeds 1.4 (registered B=1.5). Near-tie fixture raw winner gap .035,
with nearby true runner-up in the Matérn feature geometry. Separated
fixture raw gap .16 and distant true runner-up; actual gaps after common
RKHS normalization are included in each row. All-clean profiles maintain
the same public cap as corrupted profiles. QA replaces the known best
arm's late observations by a prespecified arm-value offset (true f known
to the simulator only), independent of its current noise. Front VA
decreases best-arm observations when the current noise is nonnegative.
The adversary cannot exceed the public replacement count.

Main 336 rows use T=8191, cap 0/8/32 (duplicate no-attack profiles excluded),
24 fresh independent seed clusters 38260–38283, prefix t=511, and both
geometries. The 384-row alternative makes optimistic prior success less
dominant: T=1023/4095, cap 8/32, both geometries and all three attack types,
16 separate clusters 38840–38855, prefix t=127/255. Noise is shared by seed
across profiles and horizons; rows are not independent clusters.

Freeze prefix recommendation and highest empirical unsaturated mean among
other active arms with at least two prefix readings. This chooses an
ordered comparison without using actual latent values. In each subsequent
scheduled complete PCCE-R epoch, match respective arm slots in order;
never reuse a slot within a comparison. No alternate action selection,
elimination or horizon extension. Switch only toward a certified challenger
if actual stock default equals one of the two frozen finalists.

For each of two directional alternatives and each registered cumulative
count m∈{128,384,768,1536}, test the FIRST m future matches. Threshold c is
fixed: c=.2 for DIFF-RANK or c=0 for sign. With D normalized by sqrt(2)*sigma,
clean signs 1{D>c} under the null are stochastically dominated by Bernoulli
Φ(−c). Under Gaussian independent noise, the registered first m signs can
be extended by fresh latent signs whenever too few real pairs arrive; this
shows valid tail control for the event “reaches m and rejects”, without
conditioning on reaching a random count. Within a fully scheduled block
the disjoint latent signs can be exposed in pair order; within-block
actions do not depend on partly exposed noise. Reuse no pair across
aggregations except as part of these cumulative declared looks. A pathwise
replacement can alter at most one pair sign per direction at each look.
With alpha_look=.05/8, take the smallest integer k such that
P(Binomial(m, Φ(−c))≥k)≤alpha_look, and certify only if contaminated successes
≥k+C. The union of both directions and four deterministic looks controls
false promotion per variant at .05, not simultaneous data-dependent model
selection across c. Power figures are retrospective oracle-gap references
for each look that was reached, not conditional power after reaching it.

## Outcome

| Profile suite | Cases | Stock misses | Mean stock simple regret | Mean c=0 and c=.2 simple regret | Better / worse / tied for either |
|---|---:|---:|---:|---:|---:|
| T=8191 | 336 | 2 | 0.00020833 | 0.00020833 | 0 / 0 / 336 |
| T=1023/4095 | 384 | 47 | 0.00719866 | 0.00719866 | 0 / 0 / 384 |

No changed action on 3,734,832 comparisons with stock twins. Neither new
terminal rule ever switches or decreases regret, and neither makes any
observed falsified certified comparison. 40/49 misses were near-tie
fixtures; 9 were separated at shorter budgets. C=32: 336 trajectories,
32 stock misses, zero recovered. No false-cert observation is not proof
of a zero-error rate. At cap 32 and longer horizon, one miss had 624
matched winner/default pairs but target true gap .035; its largest
attained-look worst-case power reference is approximately 1.6e−14.

Mutually exclusive first reason for each of 49 unchanged actual stock
misses: 30 below the first 128 matched reads; 10 winner absent from frozen
shortlist even though stock still retained it; 9 reached a registered
look but below nominal worst-case 80% power. None arose from stock
eliminating the true winner, from stock default absent from the shortlist,
or from having ≥80% power but no certificate. Median pairs under a
retrospective true-best-vs-stock oracle are 697 for the two main misses
and 44 for shorter-period misses: even giving the passive rule the winning
identity cannot guarantee adequate evidence. Oracle pairing informs the
diagnosis only and is not used for decisions.

**WEAK-NEG / no passive terminal benefit in the two tried setups.**
The estimated mechanism benefit from controlled pair sampling does not
carry over automatically to passive PCCE-R trajectories. Reassess active
guarded budget transfer or do not attempt a terminal promotion: longer
forecasted verification budget and near-best set retention need a fresh
registered head-to-head with matched total T. Do not treat noninferiority
from abstention as empirically corrected terminal regret or opening a
blind holdout.

## Reproducibility

Use the pinned branch source for the PCCE-R classes; summary records the
exact Git blob SHAs of pcce.py and prototype.py. A portability read using
the archived copy of those files gave byte-identical main results; it is
an artifact replay, not another benchmark observation. Use single-thread
BLAS (OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1),
PYTHONPATH=src:experiments/crkpe; execute:

    python -B -m unittest discover -s tests/crkpe -p test_ico_diff_rank.py
    python -B experiments/crkpe/ico_diff_rank_wave.py --suite main --out /tmp/fresh_main.jsonl --workers 3
    python -B experiments/crkpe/ico_diff_rank_wave.py --suite short --out /tmp/fresh_short.jsonl --workers 3
    python -B experiments/crkpe/ico_diff_rank_summary.py --main /tmp/fresh_main.jsonl --short /tmp/fresh_short.jsonl --out /tmp/fresh_summary.json

Use previously nonexistent output paths. Four tests passed, including exact
threshold equality, cap-boundary control, disjoint chronological pairing
and strict threshold handling. Replay rows are also available compressed with
deterministic gzip -n; hashes cover compressed and uncompressed files.
