# Optimal fixed-design contrast certificates under counted Gaussian replacements
Internal proof candidate, 2026-12-17. This is a fixed-design result, not a priority claim or an adaptive global lower bound.

## Model and candidate result
A deterministic schedule of n observations has feature rows Φ_i, parameter θ in the radius-B Euclidean ball representing the finite RKHS span, and target Δ=hᵀθ. A *value-aware* adversary sees the present latent Gaussian observation, then replaces at most C of the n observations, each by an unbounded real number. Clean noises are iid N(0,σ²), σ>0. The learner need not observe the set of edits. For fixed known schedule and target set, define

    W_0(Φ,h) = inf_w { B||h−Φᵀw||₂ + σ||w||₂ + σ S_C(w) }
    S_C(w) = sum of the largest min(C,n) entries of |w|.

The optimum robust contrast error at constant confidence (for this fixed experiment) is at least a universal constant times W_0. A clipped linear estimate attains at most max(1,q,2L/σ) times W_0 with T1's high-probability event and the appropriate simultaneous q. For fixed B/σ at constant confidence, the trade-off is matched up to log factors from clipping/union bounds. This does not give an asymptotic regret upper for a *new adaptive* design unless separate clean epoch and leverage arguments are supplied.

## Upper bound
Fix w before the current observations. The estimator is wᵀclip(y,−L,L). The true values satisfy |f_i|≤B if diagonal kernel ≤1. On the clean tape event the unclipped latent value lies in [−L,L] in every round. Bias, Gaussian term and replacement term then sum to

    B||h−Φᵀw||₂ + σ q ||w||₂ + 2L S_C(w).

Apply the scalar Gaussian tail and union over the predeclared family of contrasts and blocks, not over a current-response chosen w. Lower/upper signed penalties may use the realized clipped z without changing the noise weights: penalty for upper is top-C of L|w_i|−w_i z_i and lower uses plus. A numerical solver returns a **candidate w**, not an accepted duality gap. Recompute the exact certificate; minimize against KRR and zero witnesses if necessary. This preserves validity even when the optimum is not located.

## Lower bound (candidate proof)
Let A={a:||a||₂≤σ}, D={d:||d||₁≤σC, ||d||∞≤σ}. The support function of D is σ S_C. Fenchel polarity (or convex separation and support functions) gives

    W_0 = sup {hᵀv : ||v||₂≤B, Φv=a+d, a∈A, d∈D}.

To see the upper direction directly, pair v with h−Φᵀw then a+d with w, and apply the three support-function inequalities. The reverse direction follows from Fenchel duality for continuous finite norms with the Gaussian norm coercive; compact primal balls or an arbitrary ε-maximizer handle equality cases. In particular C=0 means D={0} and has no attack parameter.

Choose v maximizing (or ε-maximizing), and θ_±=±c v for c=1/16. In the plus world, form an **ideal** replacement process that maps the current clean Gaussian mean c(Φv)_i to c(Φv)_i−2c d_i, using the maximal Gaussian coupling realized by a reflection on rejection. Under this coupling a replacement is needed with probability at most 2c|d_i|/(σ√(2π)); this adversary law uses the clean value, not the learner RNG. The expected total attempts are at most 2c C/√(2π). The actual plus process stops attempting replacements after using C, so it satisfies the pathwise budget. Couple actual to ideal until the first excess attempt; the probability of a difference is at most 2c C/[√(2π)(C+1)] by Markov. For C=0 it is zero.

Ideal plus observations have the mean vector of the clean minus world shifted by 2c a, and iid noise covariance σ²I. Their total variation distance is at most c by Gaussian KL and Pinsker. Triangle inequality gives TV<1/4 between actual plus and clean minus. Their target gaps differ by 2c hᵀv. By converting an estimator that errs by less than half the gap to a binary test (or using Le Cam directly), some admissible world has error at least c hᵀv with probability at least 3/8. Let the dual optimizer's approximation error vanish. No lower-bound step requires θ to depend on a randomized learner schedule, because Φ is fixed.

## Consequences and limits
- Uniform all-pair gap recovery at fixed confidence takes the max of this modulus over the target contrasts up to confidence factors. A recommendation can minimize the maximum estimated gap against any arm, even if separate witness centers are not coherent; using a simultaneously valid gap radius R yields simple regret ≤2R. The lower must be interpreted for this deterministic schedule; no global adaptivity/minimax policy claim.
- Repeated identical rows can be averaged at no worse norm/sparse-support cost: permutation symmetrization within a group preserves the bias term and does not increase convex Euclidean and top-C costs. An epigraph for group coefficient total u_j with n_j repeats is t≥0, s_j≥0 and |u_j|≤n_j t+s_j; top-C term C t+Σ_j s_j; the other terms are two second-order norm cones. Treat the checked SLSQP implementation as a heuristic candidate, not a certified optimum.
- With σ=0 and n>2C identical reads, a median recovers an exact scalar while a linear witness still bears a corruption penalty. Do not claim a noiseless matched lower. The coupling specified here is not pre-noise additive QA. If C is wrong, report an out-of-contract stress case, not a coverage failure under the theorem.
- [RAGE](https://arxiv.org/pdf/1906.08399) already targets pairwise experimental design; [kernel experimental design](https://proceedings.mlr.press/v139/camilleri21a/camilleri21a.pdf) already kernelizes this idea with robust estimators under misspecification. [Donoho's modulus formulation](https://web.stanford.edu/dept/statistics/cgi-bin/donoho/wp-content/uploads/2018/08/SEOR.pdf) and [Huber decision theory](https://arxiv.org/abs/1511.04144) provide precedents. Potential novelty is a matched Gaussian deterministic-design modulus with a *pathwise count-capped, value-aware* replacement adversary, composed with GP design; not 'first robust gap design'. Need another formal proof and prior-art review before submission.
