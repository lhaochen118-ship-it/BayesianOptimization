# Branch C — Wave 0 report: trajectory-stable BO

**Verdict: INCONCLUSIVE.**

- The TV lemma (spec C.5) is proved, with a sharper constant.
- The spec's Theorem C1 inequality (C.6) is **false as stated**: there is an explicit counterexample.
- A corrected cumulative (coupling) form holds, but it is loose: the bound grows with T after the first
  corruption.
- An exact, magnitude-free single-observation sensitivity bound L_{t,s}ρ is derived for FC-RCGP, but **not** for
  A2-RCGP.
- No regret trade-off theorem for the Gibbsized policy is available.

Every C1–C7 run is labelled EXPLORATORY.

## 1. Prior-art table

| Paper / area | Assumption | Adversary | Algorithm | Result | Not covered | Difference |
|---|---|---|---|---|---|---|
| Bogunovic, Krause & Scarlett (2020); Bogunovic, Li, Krause & Scarlett (2022) | RKHS, ADD budget C | adaptive | Fast-Slow, RGP-PE (randomised layer sampling) | regret with additive C·(…) | trajectory-level sensitivity of a given policy | C measures how a fixed policy's *trajectory* reacts |
| Lykouris, Mirrokni & Paes Leme (2018); Gupta, Koren & Talwar (2019) | MAB with corruption | adaptive | multi-layer active arm elimination; BARBAR | O(C·K·…) additive | GP structure; trajectory decomposition | same layered idea (cf. branch A); C studies per-policy sensitivity |
| Ezzerg, Bogunovic & Knoblauch (ICML 2026) | FREQ, Case 1/2 | adaptive | FC/A2-RCGP-UCB (deterministic argmax) | regret with √T_c Ψ(T_c) | randomised / Gibbs acquisition | Gibbs version; influence through the RCGP update |
| Exponential-weights / Gibbs-policy stability (Hedge; Dwork & Roth 2014 exponential mechanism) | bounded score sensitivity | — | softmax(η·score) | TV / max-divergence ≤ η·sensitivity | GP bandit trajectories, RCGP | used as Lemma C0 |
| Algorithmic stability of adaptive data analysis (e.g. Bassily et al. 2016) | stable mechanisms | — | — | generalisation from stability | BO regret under corruption | analogy only |
| Repository M2 (this project, phase 1) | REP on the M1 bump family | query / value adaptive | GP-UCB | "≈ 3.3 informative observations lost per corruption" | pairing (seeds from Python's salted `hash`) | revalidated by C3 with explicit CRN |

As with branch B, the full citation search required by the protocol was not completed in this session. No
novelty claim is made.

## 2. Lemma C0 (spec C.5) — complete proof, sharp constant

TV(softmax(z), softmax(z')) ≤ min(1, osc(z' − z)/4) ≤ min(1, ‖z' − z‖_∞/2).

*Proof.*

1. Interpolate: z(s) = z + su, with u = z' − z.
2. Then dp_i/ds = p_i(u_i − E_p u), so ‖dp/ds‖₁ = E_p|U − EU| with U = u_I and I ~ p.
3. The mean absolute deviation of a variable supported on an interval of length r is at most r/2, attained by
   the two-point law.
4. Integrating over s ∈ [0, 1]: ‖p(1) − p(0)‖₁ ≤ osc(u)/2, i.e. TV ≤ osc(u)/4. ∎

- The spec's form min(1, η‖Δa‖_∞) therefore holds with a factor-2 margin.
- The osc/4 constant is attained to first order: n = 2, z = 0, z' = (0, d) gives TV = tanh(d/4)/2.
- A common uniform mixture multiplies TV by exactly (1 − ε).

C0 checks 1000 cases (random, adversarial, edge): both bounds hold, and the mixture identity has error 2.2e-16.

**Disclosed harness change.** After a first run FAILED in one edge case, the floating-point tolerance was changed
from 1e-12 to 1e-12 + η·4·eps_mach·max|logit|. In that case (a ±1e6 same-sign shift) rounding made the computed
oscillation 0 while TV = 5.8e-12. This is a numerical-tolerance change, not a change of the claim.

## 3. Theorem C1 (spec C.6) — counterexample to the per-step form

The spec bounds |Σ_t E_clean g(x_t) − Σ_t E_corr,cf g(x_t)| by G Σ_t min(1, Σ_{s<t, s∈C} η L_{t,s} ρ(c_s)). Here
L_{t,s} is the sensitivity of a_t to observation s **with the other observations held fixed**.

**Counterexample** (`experiments/c0_softmax_tv.py::markov_counterexample`):

- Two arms, x_1 = 1, and the acquisition a_t(x) = y_{t−1}·1{x = x_{t−1}}, so it depends only on the last
  observation.
- f(1) = M, f(0) = M/2, σ = 0; one corruption c_1 = −2M; g = 1{x = 1}, so G = 1.

Then L_{2,1}ρ = 2M and L_{t,1} = 0 for t ≥ 3. With M = 1, η = 20 and T = 10, the exact forward recursion gives:

- LHS = 8.998;
- spec RHS = 1;
- corrected RHS = 9.

The corruption at round 1 changes x_2, and every later query inherits that change through the *trajectory*, not
through y_1 directly. The per-step L_{t,s} misses this propagation.

**Corrected (coupling) form, which holds.** Let τ be the first round at which the coupled clean and corrupted
trajectories pick different actions, under a maximal coupling of π_t given the common history. Then

  |Σ_t E_clean g − Σ_t E_corr,cf g| ≤ G Σ_t P(τ ≤ t) ≤ G Σ_t min(1, Σ_{u≤t} q_u),

where q_u = sup TV(π_u(·|H), π_u(·|H')) over pairs of histories with the same queries that differ only in the
corrupted observations before u. Lemma C0 gives q_u ≤ min(1, η‖a_u(H) − a_u(H')‖_∞/2).

The bound is cumulative: once Σq ≥ 1 it charges G for **every** remaining round. So for any C ≥ 1 and constant
η it is O(G·T), i.e. vacuous unless η‖Δa‖ = o(1/T).

C4 measures the path-wise proxy B̂ = G Σ_t min(1, Σ_{u≤t} q_u) and finds it close to G·T in every cell.

## 4. Sensitivity L_{t,s}ρ for FC-RCGP (derived from the actual update; spec requirement)

With a fixed centre g, the P-IMQ terms of the *other* observations do not depend on y_s. Let (μ_−, S_−) be the
leave-s-out posterior, k(x) = S_−(x, a_s), m = μ_−(a_s) and s² = S_−(a_s, a_s). Then, by exact rank-1 algebra:

- μ(x; y_s) = μ_−(x) + k(x)ψ(y_s), with ψ(y) = (ỹ(y) − m)/(s² + v(y));
- σ²(x; y_s) = S_−(x, x) − k(x)²φ(y_s), with φ(y) = 1/(s² + v(y)) ∈ (0, 1/(s² + σ²)].

Hence

  |a(x; y) − a(x; y')| ≤ |k(x)|ρ_ψ + √β(√S_−(x,x) − √(S_−(x,x) − k(x)²/(s² + σ²))),

with ρ_ψ = sup ψ − inf ψ < ∞ for the P-IMQ, because |ỹ − m| grows like e while s² + v grows like e². This is a
**magnitude-free** bound Λ.

For a standard GP, ψ is linear in y, so the influence grows linearly in |c_s|.

Verification (C1/C2):

- Every case satisfies |Δa| ≤ Λ.
- Λ has median 1.21 and maximum 12.8 at K = 64.
- Mean ‖Δa‖_∞:

  | A/σ | GP | RCGP |
  |---|---|---|
  | 1e2 | 7.99 | 0.73 |
  | 1e4 | 798.9 | 0.75 |

- Mean TV at η = 1 and A/σ = 1e4: GP 0.97, RCGP 0.093.
- **The influence does not decay** over 40 later rounds. That decay is exactly what the coupling bound would need
  to become non-vacuous.

**Not derived:** A2-RCGP. With an adaptive centre, the other observations' weights depend on y_s through the
anchor mean, so the formula above does not apply.

## 5. M2 re-analysis (existing raw data; pairing check)

M2 seeds came from Python's salted `hash` and so are not reproducible across interpreter sessions. Within one
session the clean and corrupted runs did share streams; the random policy's shift term is exactly 0, which
confirms the pairing.

Decomposition per corruption, d = 2:

| Policy | Adversary | Total | Shift | Direct |
|---|---|---|---|---|
| GP-UCB | query-adaptive | 2.62 | 1.62 | 1.0 |
| GP-UCB | value-adaptive | 4.54 | 3.54 | 1.0 |
| random | all | 1.0 | 0 | 1.0 |

Pooled over d = 2 this is ≈ 3.4, matching the reported "≈ 3.3". C3 re-runs the experiment with explicit,
reproducible CRN seeds.

## 6. Decision

- Wave-0: **INCONCLUSIVE**.
  - The TV lemma and the magnitude-free FC-RCGP sensitivity are proved.
  - The spec's Theorem C1 is false.
  - The corrected form is vacuous for constant η.
- C main-branch PASS would need a decaying (in t − s) sensitivity, or η_t = o(1/t). The latter makes the policy
  close to uniform, which conflicts with sublinear regret.
- The empirical part (C3–C7) tests whether Gibbs randomisation still reduces the realised trajectory shift. See
  `reports/SPEC_V2_FINAL_REPORT.md`.
