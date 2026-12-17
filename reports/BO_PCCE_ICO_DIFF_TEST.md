# PCCE-ICO-DIFF: capped Gaussian pair evidence, design and mechanism probe
Development only, no Wave 0 or transfer reuse. A new small prospective Gaussian
mechanism grid fixes 256 seeds [20261217,5133,i], n∈{512,1536} reads per finalist,
σ=.25, mean contrast Δ∈{0,.075,.12,.18,.30}, midpoint {0,.9}, public cap {0,32,64}.
All methods use identical noisy observations and edit slots in each replay.
Compare no edits, nonadaptive late replacements and offline replacement of
positive-arm reads corresponding to the C highest clean paired differences.
The last is strictly stronger than an online attacker and a finite mechanism
stress, not claimed representative. C=0 suppresses duplicate attack labels.
Primary comparator exact robust sign test; additionally fixed offset sign and
raw clipped signed LCB. α=.05 per method and direction; never postselect a
method. No cross-cell independence claim; only 256 independent seed clusters.

## Proof obligation and new architecture

For equal-variance Gaussian observations, freeze disjoint pairs (one read
of challenger and one of baseline per pair) before their block responses.
Define clean D=(Y_challenger−Y_baseline)/(sqrt(2)σ), with stochastic upper
bound N(0,1) under f_challenger≤f_baseline. Unknown common reward level
cancels. With X=clip(D,−a,a), λ>0, set

    ψ_a(λ) = log{ Φ(−a)[exp(−aλ)+exp(aλ)]
                    + exp(λ²/2)[Φ(a−λ)−Φ(−a−λ)] }.

This is the exact log MGF under the boundary null, via completing the square
on the truncated normal. The clean exp(λ ΣX−n ψ_a(λ)) is a nonnegative null
supermartingale at precommitted block boundaries; a fixed mixture remains
valid. Each changed individual observation changes at most one paired score
within a tested direction. The dirty clipped sum minus top_C(X_dirty+a)
is therefore ≤ the clean clipped sum *pathwise*, even for offline
value-aware replacements. Plug it into each clean e-value; the dirty
mixture is dominated by its corresponding clean mixture (not itself claimed
to be a supermartingale). Markov for a fixed endpoint or Ville anytime gives
valid rejection for a registered direction. For multiple candidates after
data selection, split δ across all possible tested directed pairs or register
the comparison and use only later observations, not a posteriori favorite
score. Do not adapt the epoch pairing after seeing either constituent read.
The portfolio in this pilot mixes equally over a∈{.65,1.25,2} and λ∈{.1,.2,.4,.8,1.4}.

Fixed-cut exact comparator: pick threshold c in normalized difference units;
clean success probability p0=1−Φ(c) under the boundary null. Let k be the
smallest integer with P(Bin(n,p0)≥k)≤α. Reject only if dirty count ≥k+C.
Against actual D∼N(Δ/(sqrt(2)σ),1), worst-case robust power is at least
P(Bin(n,p1)≥k+2C), p1=1−Φ(c−Δ/(sqrt(2)σ)). Exact for an offline adversary
that reduces successes and can replace one read into an arbitrary value.
The gap p1−p0 is maximized by c=Δ/(2sqrt(2)σ), the decision surface for
two simple normals and a prospective tuning target. Maximizing this gap is
not exactly maximizing finite-n power because null variance also moves,
and Δ is not observed; a prespecified grid can be combined by α splitting
or predictable design, not optimized on validation outcomes.

Unlike raw reward clipping, the paired score cost scales with local noise
and a, not common reward level or the bound B on function size. Limitations:
requires direct repeatable pairs and therefore can waste scarce reads in a
correlated transductive design; only assesses the named challenger vs
baseline. To integrate, run an ICO policy with fixed decision-linked
candidate and baseline, keep its original decisions unchanged until fresh
certificate; pair one marginalized baseline read per challenger read, charge
the cumulative regret of all replacement sampling, and accept no switch if
guard or ranking is inconclusive. Compare to equal-pairs sign and clipped
magnitude LCB, and include exact-binomial and clean-known-σ controls.
This is not a priority claim for clipped scores or normal-mixture e-values.

## Outcome and choice for the next round

140 profiles × 256 common latent seed tapes = 35,840 scenario replays;
noise is shared across profiles and methods. Positive Δ (28,672 cases):
18,924 magnitude mixture, 21,286 exact zero-cut sign, 21,576 exact
nonzero cut and 10,857 raw witness. Exact c=.2 vs c=0 paired counts:
464 wins / 28,034 ties / 174 losses. This cutoff gain is modest (+1.01 pp),
unlike the separation from raw clipping. At public C=64 in 12,288 positive
cases, c=.2 / c=0 / mixture / raw = 7,432 / 7,240 / 5,966 / 1,896;
nonzero versus zero cut = 262 / 11,956 / 70 paired. At n=1,536, C=64,
gap .12 and midpoint .9, offline edits: 252 each exact sign test, 183
mixture, and 0 raw. At n=512, same gap/cap, no method certifies under
active edits. At Δ=0, each exact-cut test has 42 observed false positives
of 7,168; mixture 0 and raw 32. Neither exact-cut test dominates the other
on individual false positives. The edits in this probe are downward and
not a null false-promotion adversary; zero false positives there does not
demonstrate adversarial type-I control. Type-I control follows from the
theorem, not an estimate from seed-correlated pooled counts.

**Advance the exact difference quantile, not the clipped magnitude mixture.**
Before the block, choose a practically relevant detectable target gap (not
true unknown Δ), count cap, per-direction α, and desired power. Enumerate
exact Binomial-tail sample budgets over a prospective cutoff grid. If the
required reads do not fit the reservation, abstain or mark any choice as
unverified. This is a power reserve policy; never borrow latent values to
tune the pair or threshold. At C=64, α=.05 and σ=.25, 80% offline
worst-case fixed-endpoint power requires:

| Target gap | n (zero cut) | n (c=.2) | n (target-midpoint cut) |
|---:|---:|---:|---:|
| .075 | 2221 | 2218 | 2208 |
| .120 | 1301 | 1281 | 1281 |
| .180 | 839 | 813 | 812 |
| .300 | 513 | 481 | 469 |

n pairs cost 2n physical queries. Fifteen null MGF values verified by
independent quadrature and 12 exact binomial threshold edge checks passed.
Run experiments/crkpe/ico_diff_budget.py and
experiments/crkpe/ico_diff_test_probe.py with --out paths that do not exist.
No old benchmark, BO-trajectory, holdout or release claim.
