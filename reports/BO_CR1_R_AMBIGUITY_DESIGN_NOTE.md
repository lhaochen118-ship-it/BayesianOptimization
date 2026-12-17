# CR1-R V3: ambiguity-weighted simultaneous reallocation

Base: dfd7a81ed959591397d535e6d60d8586736a665f. This is a GAP-DESIGN variant,
not a PCCE policy and not a change to the ridge witness or signed estimator.
Source: src/bo_research/crkpe/gap_exchange.py.

## Exact specification

1. Start with the same block-fixed MVR schedule, active set, public cap, lambda,
   clipping and confidence parameters. Compute response-free symmetric top-C
   radius \(r^0_{ij}\) for each unordered active pair at the MVR counts.
2. If the preceding epoch completed, align its ridge prediction to the current
   active IDs, calculate \(g_i=\max_{a\in A}\hat\mu_a-\hat\mu_i\), and fix
   \(p_{ij}\propto .05+.95/(1+[\max(g_i,g_j)/\max(.5r^0_{ij},10^{-12})]^2)\).
   Identically zero contrasts receive zero weight when a valid prior is
   available. Otherwise use uniform weights. There is no true objective,
   attacker metadata, or current-block response in this rule.
3. At counts c and ridge \(V\), set
   \(d_a=\sum_{ij} p_{ij}(\phi_a^\top V^{-1}h_{ij})^2/
       \max(h_{ij}^\top V^{-1}h_{ij},10^{-12})\).
   Use the derivative identity
   \(\partial_{c_a}(h^\top V^{-1}h)=-(\phi_a^\top V^{-1}h)^2\)
   only to propose candidates, not to certify improvements. Normalize d to
   [0,1] using its range. For \(\eta\in\{.20,.55,1.1,2.2\}\), tilt all
   counts simultaneously:
   \(P_a\propto [.96c_a/n+.04/|A|]\exp(\eta\,d_a)\).
   Largest-remainder apportion n pulls. Reject duplicate count vectors.
4. Compute each proposed exact symmetric radius \(r_{ij}\) from a fresh
   float64 Cholesky. Retain only if every radius is below twice the coarse
   MVR scalar certificate by a small outward tolerance, and the exact fixed
   weighted RMS \(\sqrt{\sum p_{ij}r_{ij}^2}\) strictly improves the current
   best. At most three rounds; keep the best checked design, else MVR.
   Skip search for n<max(8,|A|), n>16384 or |A|>64.
5. Leave earliest MVR visits intact whenever possible, and replace surplus
   late visits with the missing arms interleaved at deterministic midpoint
   phases. Counts, arm order and projection directions are frozen before y.
   Apply *unmodified signed CR-KPE* to all n responses. This order preserves
   a stable MVR skeleton and minimizes gratuitous timing differences under
   query-adaptive attacks, but is not equivalent to MVR.

The proposal objective is not V2's exact maximum signed envelope. V2 uses
pair exchanges to minimize the worst all-pair symmetric signed-half-width
supremum. V3 instead moves many counts together and protects prior-ambiguous
contrasts only in its objective. The all-pair symmetric radius guard is
separate and exact. V3 does not claim monotonic improvement of the worst
signed outcome, signed median, or realized regret.

## Guarantees

Each proposal is determined at block entry. The conditional ghost-noise
argument, sparse-support corruption ball and signed elimination remain
unchanged. Since either the exact unscaled candidate radius is at most
\(2 b_{\rm MVR}\) for every pair, or the unmodified MVR design is selected,
the diameter of every signed contrast interval is at most \(4 b_{\rm MVR}\)
on the simultaneous event (with numerical tolerance). Therefore every
surviving arm has gap at most \(4 b_{\rm MVR}\) plus that tolerance, and the
same dyadic regret envelope applies. This inherits no finite regret
dominance claim. MVR admissibility follows from bounding each arm's radius
and summing the two bounds.

Multi-candidate evaluation does not require a per-candidate noise correction:
only one pre-y design is sampled. All arithmetic after observing rewards
belongs to the standard signed certificate, not allocation.

## Verification and instrumentation

Six unit tests passed: exact symmetric-radius arithmetic and signed containment
including a rank-zero fixture and caps greater than n; deterministic genuine
selection; duplicate-feature MVR fallback; no lookahead under opposite saturated
responses; exact MVR-mode parity; and ambiguity/admissible integer apportionment.
The first proposed hand fixture did not produce a candidate gain, correctly
falling back; the smoke fixture was changed to a stable seed with genuine gain.
No research parameters were changed based on that failed selection fixture.

Metadata:
- score_mvr / score_gap: **all-pair median symmetric radius**, description only;
- ambiguity_score_mvr / ambiguity_score_gap: **fixed weighted RMS** used to select;
- worst_all_gap / selected_worst_all: **unscaled maximum symmetric radius**;
- ceiling_ref: twice the scalar MVR bound;
- nominal_mvr_actions: same-state counterfactual when shadow logging is enabled.

Use the declared real signed width from shadow replay for the main endpoint,
not any pre-y score. A planted top-two contrast may also be isolated by the
evaluator when both arms are still active; this is a diagnostic rather than
an oracle input to the policy. Compare ratios on identical active sets, planned
T, cap, lambda and latent tape. Include fallbacks in the aggregate.

## Why a tradeoff is plausible

For orthonormal feature arms, each pair's symmetric radius is a sum of bias,
noise and corruption terms in its two counts. If n is divisible by K and
candidate counts all satisfy \(c_i\ge \max(2\lambda,C)\), balanced MVR minimizes
the worst symmetric radius within this restricted class: take the two least
allocated arms, whose mean count cannot exceed n/K. The ridge component
uses convex decreasing \((\lambda+c)^{-2}\), and the noise component uses
convex decreasing \(c/(\lambda+c)^2\) on \(c\ge2\lambda\). Jensen lower-bounds
both by the balanced value. Since each of these arms is queried at least C
times, the corruption component equals \(2LC/(\lambda+\min(c_i,c_j))\), no
smaller than balanced. The restriction matters; it cannot exclude gains in
correlated candidate geometries or from different witnesses.

Consequently, advantage may be local to a contrast or a kernel geometry.
If the weighted score improves but the planted top pair does not, check the
priority distribution rather than raising the measured confidence threshold.
Many decoy pairs can collectively dominate even with smaller weight per
pair. Only after independent pilot evidence, consider a fixed-mass mixture:
half the probability on a predictable near-incumbent shortlist and half
across all pairs; keep the original hard all-pair guard. This is a later
variant, not a change to this frozen experiment.
