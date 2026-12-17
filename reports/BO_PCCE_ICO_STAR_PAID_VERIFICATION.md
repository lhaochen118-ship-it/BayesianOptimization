# PCCE-ICO finite-star paid-verification diagnostic

## Scope
An offline, finite-known-hypothesis mechanism experiment, not a run of PCCE-R,
not a blind holdout and not a transfer result. This is existence and calibration
evidence, not a statement about conference acceptance or uniform Pareto gains.
No legacy benchmark/data or external compute used.

## Finite geometry
Use disjoint coordinate pairs (e_g,u_g), g=1..J. Three types of arms:
incumbent I has feature 0, direct contender Q_g has e_g, and P_g has
(-s e_g+u_g)/sqrt(2). Under theta_0, all e coordinates are -Delta.
Theta_g reverses just its own e_g coordinate to +Delta. All u coordinates
are -Delta-sqrt(2)eta. Forward s=+1 gives f_0(P_g)=-eta, then
f_g(P_g)=-eta-sqrt(2)Delta; reverse s=-1 flips which world gets the
cheap probe. I wins under theta_0 and Q_g wins under theta_g.
Overlapping signs/finite means are public in this diagnostic, so counts depend on
geometry, C, nominal reference theta_0, and fixed budget only, not the true world.
Noise is iid N(0,1) for each observation.

Compare five schedules at fixed T=Jm uniform per group: all direct,
equal Q/P uniform, TV+KL necessary-constraints-only reference-cost design,
sign-guard reference-cost design, and sign-guard minimax-over-world cost design.
For every group use n_Q direct and m-n_Q probes; choose integer allocation
by exhaustive scan, high-n_Q tie break, else direct. Pair TV per measurement
is 2Phi(Delta)-1 (direct) or 2Phi(Delta/sqrt(2))-1 (probe); one-measurement
KL is 2Delta^2 or Delta^2, respectively. Necessary constraints use
(C+1)(1-2δ) for TV and kl(1-δ,δ) for KL, neither a certificate.
The sufficient sign guard is total_group_TV/2 > C + sqrt(m log(J/δ)/2).
For cross-alt pairs, signal doubles, noise increases by sqrt(2) and C stays
fixed, so the base–alt pair guard implies the others. On the Gaussian sign
experiment each group has a score S_g = 2*#signs favoring alt_g - m.
A pair alt_g vs alt_h compares S_g-S_h; base score is 0.
Recommendation is argmax, stable lowest-ID tie break. A per-reference
δ certificate is attributed only if the guard passed, independent of
observed data; all row error rates still include non-guaranteed recommendations.

Causal VA chronological attacker sees current true draw/sign and remaining cap,
and flips the first available sign toward a preselected wrong target,
processing groups by index and direct before probe; it can replace by either
strict side of the known midpoint. It need not see any future tape.
The exact grouped implementation counts favorable opportunities per contiguous
sub-block, equal to scanning one read at a time; 200 random explicit tape
checks passed. Gaussian signs at the public midpoints have exact Bernoulli
probabilities and are sufficient for this algorithm. Nested independent
binomial increments couple the same per-arm tape prefixes across methods.
All three model IDs tested (base θ0→alt1, alt1→base, alt2→alt1), clean
and VA. Other alternatives are exchangeable except fixed chronological
attack targeting and deterministic tie order; this is not exhaustive attack power.

## Frozen grid and results
See [manifest](../results/CRKPE/PCCE_ICO_STAR/manifest.json),
[full metrics](../results/CRKPE/PCCE_ICO_STAR/summary.json), and
[row aggregates](../results/CRKPE/PCCE_ICO_STAR/raw_rows.json.gz);
paths are repository-root-relative pending integration. 1,280 geometry/budget
settings, 7,680 paired cells, 2,000 coupled sign tapes per cell, 15.36M
replications per method. Table averages are descriptive; don't treat method/cell
replications as independent across shared randomness. No out-of-cap observations.

**Mechanism, SETUP-DEPENDENT.** On the 288 positive-cap VA forward-geometry
reference cells where the guard admits probes, paid mean regret .468750→.240570
(−48.678%), direct error 462/576,000 and guarded 1,646/576,000; both well
below .1. On the same case IDs the mean of per-case maximum true-world paid
regret .585938 direct vs .778812 reference guard (+32.92%) versus .579032
cost-minimax guard (−1.18%). Maximum empirical error per cell was .0095
for direct and minimax on that slice. Reverse orientation restores direct
exactly for the selected guards in the reference VA controls. Across the full
grid, minimax mean regret improved only 1.62% (.546875→.538036) with slightly
higher mean error (2.899%→2.908%).
All 4,608 guard-passing cells had ≤1.9% maximum observed guarded error and a
per-cell exact one-sided 95% binomial upper <.1; those are not simultaneous
empirical intervals, and actual guarantee applies only to the model stated.

**Lower-only is not a certificate.** On 1,632 positive-cap VA cells passing
both TV+KL necessary inequalities but not the sign upper, 613,041/3,264,000
errors (18.782%) vs 376,520/3,264,000 (11.536%) direct. More than .1 empirical
error on 640/1,632 TV+KL cells and 348/1,632 direct cells. There were
271,881 TV+KL-wrong/direct-right and 35,360 TV+KL-right/direct-wrong
paired tapes. In the 288 favorable guarded reference cells there were
1,390 guard-wrong/direct-right and 206 guard-right/direct-wrong tapes.
These discordances are retained at cell level; no full per-tape files.

## Reproduce
Use Python 3, NumPy 2.3.5, SciPy 1.17.0, and the included pinned manifest.
From the directory with the standalone script run:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
      python -B star_mechanism.py --out new-star
    gzip -n -c new-star/raw_rows.json > new-star/raw_rows.json.gz
    sha256sum star_mechanism.py new-star/{manifest,summary,raw_rows}.json \
      new-star/raw_rows.json.gz

The original raw SHA256 is also recorded in the runner receipt; outer
SHA256SUMS covers the deterministic compressed artifact. Raw cells contain
geometry, budget, method integer counts, sufficient/necessary checks, number
wrong, paired discordance vs direct, mean simple regret, and cap telemetry.

