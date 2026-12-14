# Branch B — Wave 0 report: robust prior selection under adversarial feedback

**Verdict: INCONCLUSIVE.** The bounded-score and one-step log-odds lemmas are proved exactly, with constants
sharper than the spec's, and they pass every numerical check. The regret theorem (spec B.6) does **not** close.
There is a concrete reason, set out in §5. Corruption breaks the properness argument that a clean
prior-selection analysis would rely on.

Every Wave-1+ run of B (B0–B9) is therefore labelled
`EXPLORATORY (Wave-0 gate not passed; run at owner's explicit request)`.
No paper claim is supported.

## 1. Question and scope

The question (spec B.1) is whether a finite-bank GP-TS that adapts its prior can keep a regret guarantee under
FREQ corruption, and whether it avoids hyperposterior collapse.

Prior selection itself is not new (HP-GP-TS / PE-GP-TS), and neither is the DPD score. The only possible
contribution is a *sequential, decision-aware, corruption-robust* guarantee.

## 2. Prior-art table (claim by claim)

| Paper | Assumption | Adversary | Known / unknown | Algorithm | Theorem | Not covered | Difference of this project |
|---|---|---|---|---|---|---|---|
| Sandberg & Haghir Chehreghani (NeurIPS 2026), arXiv 2502.01226 | Finite prior bank, true prior in the bank, Gaussian noise of known σ | none (clean) | prior unknown, σ known | PE-GP-TS (Alg. 1: elimination with \|Σ η_i\| > V_t); HP-GP-TS (Alg. 2: w ∝ w·N(y; μ_p, σ²_p + σ²)) | regret guarantees for PE-GP-TS and HP-GP-TS under clean Gaussian feedback (exact rates not restated here; see the paper) | corruption of any kind; the log-score weight is unbounded in y | robust per-prior surrogate + bounded score; corruption-dependent analysis |
| Ghosh & Basu (2016), AISM | i.i.d. data, parametric model | Huber contamination | — | R(α)-posterior with the DPD loss | consistency and robustness (bounded influence) of the R(α)-posterior | sequential / adaptive sampling, decisions, prior *selection* | DPD used as a *predictive score* for exponential weights over priors along an adaptive trajectory |
| Basu, Harris, Hjort, Jones (1998) | i.i.d. | contamination | — | minimum DPD estimation | robustness / efficiency trade-off | Bayesian, sequential | — (score origin) |
| Bissiri, Holmes & Walker (2016); Knoblauch, Jewson & Damoulas (2019/2022) | loss-based / generalised Bayes, i.i.d. or exchangeable | contamination | — | Gibbs posteriors, GVI | coherence (Bissiri); robustness and consistency for i.i.d. data (Knoblauch) | adaptive designs where the data-collection policy depends on the posterior | the update here is over the *prior index*, with data collected by TS |
| Altamirano, Briol & Knoblauch (2024), RCGP | GP regression, fixed design | Huber-type outliers | — | RCGP pseudo-posterior (P-IMQ weights) | closed-form conjugacy, bounded influence | bandit feedback, prior selection | RCGP is the per-prior surrogate |
| Ezzerg, Bogunovic & Knoblauch (ICML 2026) | GP bandit, Case 1 / Case 2, known κ, σ | FREQ (≤ T_c rounds, unbounded magnitude) | T_c known (theory) | FC-/A2-RCGP-UCB | regret with √T_c Ψ(T_c) width factors | prior selection; TS | same corruption model; we use their FC constants per prior |
| Bogunovic, Krause & Scarlett (2020); Bogunovic, Li, Krause & Scarlett (2022) | RKHS ‖f‖ ≤ B | ADD (Σ\|c_t\| ≤ C) | C known (Fast-Slow / RGP-PE) or unknown (FS Alg. 3) | Fast-Slow GP-UCB, RGP-PE | regret O(… + C γ …) | prior selection | — |
| Dawid (2007), Dawid & Musio (2014) | proper scoring rules | — | — | power / DPD scores are (strictly) proper | properness | sequential prior selection under corruption | used in §5 |

Search status: this table rests on the references the spec supplies and on the papers they cite directly. The
full citation search required by the protocol (all papers citing HP-GP-TS / FC-RCGP-UCB through 14 Dec 2026)
was **not** completed in this session. No novelty claim is made.

## 3. Score convention (verified)

For q = N(μ, v):

- s_α(q, y) = q(y)^α/α − (1+α)^{-1}∫q^{1+α}.
- q(y)^α = (2πv)^{-α/2} e^{−α(y−μ)²/(2v)}.
- ∫q^{1+α} = (2πv)^{-α/2}(1+α)^{-1/2}.

As α → 0, s_α = 1/α − 1 + log q(y) + O(α). So, up to y-independent constants, the score agrees with the log score
to first order, and **higher = better fit**.

Code: `src/bo_research/robust_prior/dpd_score.py`, with the docstring proof.

## 4. Lemmas (complete proofs)

**Lemma B-S (bounded score).** Let c(v) = (2πv)^{-α/2}. Then

  −c(v)(1+α)^{-3/2} ≤ s_α(q, y) ≤ c(v)(1/α − (1+α)^{-3/2}),

and both ends are attained: the lower one as |y| → ∞, the upper one at y = μ.

*Proof.* e^{−α(y−μ)²/(2v)} ∈ (0, 1].

c(v) decreases in v, so with v ≥ v_min = σ² (the predictive variance is posterior variance + σ²) every score lies
in [−c_min(1+α)^{-3/2}, c_min(1/α − (1+α)^{-3/2})], where c_min = (2πσ²)^{-α/2}. ∎

**Corollary (difference bound).** For two predictive laws p and q with variances ≥ v_min,

  |s_p(y) − s_q(y)| ≤ D_α := c_min/α ≤ 2S_α.

*Proof.* s_p − s_q ≤ c_p/α − (c_p − c_q)(1+α)^{-3/2}.

- If c_q ≤ c_p, this is ≤ c_p/α ≤ c_min/α.
- If c_q > c_p, use (1+α)^{-3/2} < 1/α for every α > 0, which gives ≤ c_q/α ≤ c_min/α.

The inequality D_α ≤ 2S_α holds because (1+α)^{3/2} ≥ 2α for every α > 0. ∎

**Lemma B-L (one-step log-odds, exact).** Write w_{t+1}(p) = w_t(p)e^{ηs_p}/Z. Then

  log[w_{t+1}(p)/w_{t+1}(q)] − log[w_t(p)/w_t(q)] = η(s_p − s_q),

exactly, since Z cancels. Hence the change is at most ηD_α ≤ 2ηS_α in absolute value, which is the spec B.5
statement with a sharper constant.

*Numerical verification.*

- Every step of every DPD run in B1–B4 is checked (`lemma_ok` column; 0 violations).
- An adversarial grid with y up to ±1e15 and v ∈ [σ², 1e4] also passes. Its bounds are attained to 3 significant
  digits (see `results/B1/test_report.md`).

For contrast, the log-score difference at y = 1e5 is 8e10.

What the lemmas do **not** give: regret bounds, prior identification, or robustness of the within-prior posterior.

## 5. Main theorem B1 (spec B.6): where the proof breaks

**Clean realisable case (positive part).** Suppose the surrogate is the exact GP posterior and f ~ GP(0, k_{p*}).

- Conditionally on F_{t−1} and the TS randomness, y_t ~ q_{p*,t} exactly, because x_t is independent of ε_t.
- The DPD score is strictly proper. Hence E[s(q_{p*,t}, y_t) − s(q_{p,t}, y_t) | F_{t−1}, x_t] ≥ 0 for every p.
- So the log-odds L_t(p*:p) is a submartingale, with increments bounded by ηD_α (Lemma B-L).
- Azuma then gives P(L_T(p*:p) < L_1 − ηD_α√(2T log(1/δ))) ≤ δ.

This is a *non-collapse* statement for the true prior. It handles obstacle 2 (adaptive sampling): x_t is chosen
before ε_t is drawn, so properness applies conditionally on x_t.

**Where corruption breaks it (obstacles 1 and 3).** After a corrupted round s, the predictive q_{p*,t} for t > s
is computed from a history that contains y_s = f(x_s) + ε_s + c_s.

- q_{p*,t} is then no longer the conditional law of y_t. With a GP surrogate the mean moves by k(x_t, x_s)ψ(c_s),
  which is unbounded in c_s. With RCGP it moves by a bounded amount: see the influence bound Λ in branch C, C1/C2.
- Properness compares a forecast with the *true* law. So the submartingale property fails at every later round,
  not only at round s.
- Lemma B-L bounds the *direct* effect of each corrupted round on the log-odds by ηD_α. It does **not** bound the
  indirect effect through the contaminated predictives of later clean rounds.

To close the theorem one needs a bound of the form

  |E[s(q̃_{p,t}, y) − s(q_{p,t}, y)]| ≤ ℓ_t(C),

where q̃ is the contaminated robust predictive. That requires a uniform bound on the RCGP predictive shift and on
the DPD score's Lipschitz constant in (μ, v).

- The DPD score *is* Lipschitz in μ: |∂s/∂μ| ≤ c_min·sup_u |u|e^{−αu²/2}/√v_min = c_min/√(α e v_min).
- The RCGP mean shift is bounded (C1/C2: Λ ≈ 1.2 median, 12.8 max at K = 64).

This would give a corrupted-regime drift of order −η·Lip·Λ per affected later round, i.e. up to O(ηTΛ) in total.
That is linear in T and so **vacuous**, unless the RCGP influence decays in t − s. C2 measured that it does
**not** decay over 40 rounds.

This is the concrete obstruction.

**Obstacle 1 (score vs regret).** Even a non-collapsing hyperposterior gives regret no better than the mixture of
the per-prior TS regrets. The decision-regret theorem would also need the information-ratio argument of Russo &
Van Roy, with a corrupted posterior. That is open.

**Obstacles 4–6.**

- Indistinguishable priors: the B5 design.
- Comparator: the true-prior oracle and the best fixed prior in hindsight are both reported, as ORACLE rows.
- Misspecification: B6, compared with the best fixed prior in hindsight. No recovery claim is made.

## 6. Counterexample search

- **No counterexample to Lemma B-L** exists, because it is an identity.
- **The hyperprior can be steered.** An adversary that knows the weights (B4 "prior attack") moves the log-odds by
  up to ηD_α per corruption. With C = 5, α = 0.1 and η = 1 that is ≤ 52 nats, enough to flip any weight vector.
  So *weight stability is bounded but not small*. α = 0.3 gives D_α = 3.84, i.e. ≤ 19 nats.
- **No uniform clean-regret guarantee for HP-type selection over the true-prior oracle**: with η fixed, a wrong
  prior can be sampled for O(log-odds/η) rounds. This is the standard mixture cost, not specific to corruption.

## 7. Decision

- Wave-0 gate: **INCONCLUSIVE** (lemmas PASS; the theorem does not close).
- Wave-1+ (B0–B9) ran as EXPLORATORY at the owner's request. Results are in `results/B*/` and the summary is in
  `reports/SPEC_V2_FINAL_REPORT.md`.
- **Next step that could change the verdict:** derive a decaying-in-(t − s) bound on the RCGP predictive shift.
  The fixed centre makes this unlikely, so an adaptive-centre RCGP may be needed, or a windowed / discounted
  hyperprior update whose drift loss is O(C·window) instead of O(T).
