# GAP-DESIGN retry: three-way diagnosis (2026-12-17)

Pinned baseline: dfd7a81, BO CR1 GAP design files. This is a deterministic
small-design analysis, not a policy benchmark or a changed pass threshold.

## Three axes

- **Estimator:** same fixed schedule, compare KRR weights and an optimized
  linear witness. SLSQP supplies a feasible vector; the recomputed radius
  (or primal–dual gap if additionally audited) is the numerical evidence.
- **Design and search:** enumerate all 165 count schedules for K=4, n=8.
  For fixed ridge witness and lambda, the min over this family is exact up
  to floating point. A minimum over enumerated SLSQP outputs is not a
  certified joint optimum. Elimination widths are profiled with a symmetric
  all-pair guard no larger than the MVR point-envelope bound.
- **Objective:** a signed-interval half-width is not the same as a positive
  lower certificate for a particular gap. Use the exact one-sided
  decision-resilience formula below on a declared clipped clean tape, and
  keep that record separate from a practical policy's regret and coverage.

Results (magnitude of worst all-pair signed envelope):
| Geometry | MVR KRR | best guarded ridge counts | MVR optimized witness | best guarded enumerated witness |
| :-- | --: | --: | --: | --: |
| Orthogonal | 1.338071 | 1.338071 | 1.300000 | 1.300000 |
| Shared nuisance | .876039 | .680512 | .680000 | .680000 |
| Asymmetric | 1.365669 | .926028 | 1.232527 | .867465 |
| Rank one | .827614 | .827614 | .681066 | .681066 |

Orthogonal and rank one: no width improvement from changing the allocation
within the compared classes. Shared nuisance: the observed ridge schedule
gain disappears when the MVR estimator is separately optimized, and none of
the three true-optimum comparisons is guaranteed to resolve on the specified
tape. Asymmetric: both schedule and witness matter; the best enumerated
witness schedule guarantees one strict elimination relative to the true
optimal arm versus zero for MVR. All four fixtures were fixed before scoring.
In the orthogonal case, taking all eight probes on arm zero *worsens* the
width (1.414214 versus 1.338071), but improves the minimum robust
decision margin (-.762183 versus -1.138071). Neither resolves a gap there.
This supplies an objective-ranking reversal, not regret evidence.

## Exact one-sided resilience

Let the signed lower certificate for gap h be
 L(y)=wᵀy-A-top_C(L|w|+w⊙y) in the clipped box [-L,L]^n, with w and A
fixed before observations. Interpret L(y) as the minimum of wᵀz-A
over z within Hamming radius C of y. For a fixed clean clipped tape z0:

 min_{y:d_H(y,z0)≤C} L(y)
   = wᵀz0-A-top_{min(2C,n)}(L|w|+w⊙z0).

Triangle inequality gives inclusion in the ball of radius 2C; partition
any changed coordinate set into two pieces of size ≤C for the reverse
inclusion. An endpoint attains the min coordinatewise. The script checks
200 combinations of size, cap, w and tape against brute-force endpoints.
For distinct public assumed and realized caps replace 2C by their sum,
truncated at n. Exactness is for this box certificate, not a joint latent
RKHS feasibility claim. In planning, use only a previous-data estimate of
the tape means; even then use real certificates for eliminations and the MVR
guard to preserve the stated asymptotic envelope. Never plan from simulator
latent outcomes.

## Joint continuous exact-epigraph design with rounding bound

For a block of fractional size n, count vector n_i and each target h,
let u_i be total witness weight at arm i. The penalty is min_{tau≥0}
{k tau+sum_i (|u_i|-n_i tau)_+}, with k=min(2C,n) for the signed
half-width and coefficient L; use k=C and coefficient 2L for the
symmetric width. The full expression is not jointly convex in tau and n_i.
Freeze the per-contrast tau and noise proxy beta. Introduce
s_i≥|u_i|-n_i tau, s_i≥0, p_i≥0, u_i²≤p_i n_i and
sum_i p_i≤beta². Then the sum of B||h-Fᵀu||, U beta and the
attack term is jointly a convex epigraph. One sequential update freezes
the current witness's exact beta and tau, solves one SOCP for all contrasts,
and recomputes the full objective. The incumbent is feasible and the
new objective cannot increase, with approximate solver status checked
against an explicitly feasible recomputed incumbent. This is not a
global convergence claim.

A global but exponential certificate on a tiny family follows by taking
a proposed radius R and discretizing each contrast's beta and tau
independently at steps epsilon R/U and epsilon R/(L k), respectively,
dropping zero-cost terms. Round both up: this adds at most 2 epsilon R,
as increasing tau cannot increase the required slacks. Exhaustive frozen
choices therefore yield the advertised multiplicative approximation.
For integer rounding reserve K-1 draws, optimize at n-K+1, ceil each
nonzero count, and fill any remaining draws arbitrarily. Ceil totals
are at most n, and keeping all u_i proves the radius cannot increase:
the bias is unchanged, the noise decreases, and every tau's damage
expression decreases. Scaling an n-draw fractional solution down by
a=(n-K+1)/n raises the radius by at most 1/a: keep u_i, replace each
tau by tau/a, so slacks stay fixed, and the noise grows by a^(-1/2).
Thus this rounding with a global epsilon-grid achieves a factor at most
(1+2 epsilon) n/(n-K+1) relative to the full-budget fractional optimum.
The physical k is kept fixed throughout budget rescaling. This unguarded
approximation alone does not solve a different symmetric MVR guard;
for inherited regret use actual post-rounding check and deterministic fallback.

## Noiseless/moderate-noise count geometry (separate lower bound)

For fixed design Phi, the exact deterministic fixed-design minimax absolute
contrast-error radius at zero noise is
 B max_{|S|≤2C} ||P_{ker Phi_(S complement)} h||.
Lower: choose ±B times a unit vector attaining the displayed projection
diameter, and partition S between the two worlds so each overwrites at most
C coordinates; the transcripts can be identical. Upper: any two feasible
signals for a transcript agree outside the union of their exception
masks and have half-difference norm ≤B, so the feasible contrast diameter
is at most twice the displayed quantity; choose its midpoint.
Consequently h must survive in the row span after every 2C deletion for
exact recovery. This is a finite identifiability result, not a scalable decoder.

For iid Gaussian positive sigma, an independent lower quantity is
 max_{|S|≤2C} sup{ hᵀv : ||v||≤B, ||Phi_(S complement)v||₂≤sigma }.
The worlds ±v/8 may overwrite their complementary halves of S with
independent Gaussians matching the other world's law. On the remaining
coordinates Gaussian Pinsker TV≤1/8. This bound also holds for query-aware
pre-noise overwrites, not pre-noise additive shifts. Contrast with the
count-Minkowski modulus for small spread perturbations, not a replacement
for it. Both lower bounds are for a fixed deterministic experiment.

