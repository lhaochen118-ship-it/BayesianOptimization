# B — Robust Prior Selection under Adversarial Feedback
## Independent research branch

## B.1 Research question

Can a GP-bandit algorithm jointly select among candidate priors/kernels and optimize the objective when the observations are adversarially corrupted, while preserving a finite-horizon regret guarantee and avoiding catastrophic hyperposterior collapse?

This is not “new prior selection.” PE-GP-TS and HP-GP-TS (NeurIPS 2026) already study adaptive prior selection under clean Gaussian feedback. The DPD score and robust Bayesian pseudo-posteriors also have prior art. The target contribution is a sequential, decision-aware, corruption-robust prior-selection guarantee.

## B.2 Formal setup

Let \(\mathcal P=\{p_1,\ldots,p_M\}\) be a finite candidate prior bank. Each prior specifies a mean and kernel. The true objective is generated under one candidate \(p^\star\in\mathcal P\) in the realizable setting. A separate misspecified setting has no true prior in the bank.

Observations:
\[
y_t=f(x_t)+\epsilon_t+c_t.
\]
Use FREQ as the primary adversary. Keep CLEAN and ADD as separate controls.

Maintain:
- one robust surrogate per candidate prior;
- a hyperprior/weight vector \(w_t(p)\);
- a query policy that samples a candidate prior and then selects an action from that prior's robust posterior.

## B.3 Proposed robust predictive score

For a predictive density \(q(y)\), use the density-power score for \(\alpha>0\):
\[
s_\alpha(q,y)=\frac{1}{\alpha}q(y)^\alpha
-\frac{1}{1+\alpha}\int q(z)^{1+\alpha}\,dz.
\]

For a Gaussian predictive distribution \(q=N(\mu,v)\):
\[
q(y)^\alpha=(2\pi v)^{-\alpha/2}
\exp\!\left[-\frac{\alpha(y-\mu)^2}{2v}\right],
\]
\[
\int q(z)^{1+\alpha}dz
=\frac{(2\pi v)^{-\alpha/2}}{\sqrt{1+\alpha}}.
\]

Require a numerical variance floor \(v\ge v_{\min}>0\). Under this condition, the score is bounded in \(y\). The Agent must verify the exact score convention and sign: higher score must mean better predictive fit. Do not call the score a new invention.

Use \(\alpha=0\) Gaussian log score as the non-robust control and only a sparse positive grid such as \(\alpha\in\{0.1,0.3\}\) for screening.

## B.4 Proposed algorithm B1: DPD-HP-RCGP-TS

```text
INPUT:
    finite prior bank P, initial hyperprior w_1(p)
    robust GP/RCGP implementation for each p
    DPD parameter alpha > 0, learning-rate eta
    horizon T

FOR t = 1,...,T:
    sample prior p_t ~ w_t
    sample objective draw f_t from the robust posterior under p_t
    choose x_t = argmax_x f_t(x)       # posterior Thompson action

    BEFORE updating any model:
        for every p in P, compute its predictive density
        q_{p,t}(y | x_t, history_{t-1})

    observe y_t

    for every p in P:
        compute s_{p,t} = s_alpha(q_{p,t}, y_t)
        update the robust surrogate under p with (x_t, y_t)

    update hyperprior weights:
        w_{t+1}(p) proportional to
        w_t(p) * exp(eta * s_{p,t})

    log all prior weights, scores, predictive variances,
    robust weights, selected prior and query
END FOR
```

Critical: all prior scores are evaluated at the **same selected query** \(x_t\), before the current observation updates any model. Do not score each prior at its own hypothetical query. Prove that the adaptive action-selection mechanism does not invalidate the intended hyperprior update.

The per-prior surrogate must itself be robust. Robust weights on the hyperprior alone do not protect a vanilla GP posterior from a corrupted observation.

## B.5 Established lemma target: bounded one-step log-odds influence

If \(|s_\alpha(q_{p,t},y)|\le S_\alpha\) for every candidate prior and every observation, then:
\[
\left|
\log\frac{w_{t+1}(p)/w_{t+1}(q)}
{w_t(p)/w_t(q)}
\right|
\le 2\eta S_\alpha.
\]

This is a one-step stability statement. It does **not** imply a regret guarantee, correct prior identification, or robustness of the within-prior posterior. Prove it, unit-test it, and do not oversell it.

## B.6 Main theorem B1 target — robust prior-selection regret

Finite candidate bank, finite action set first, true prior \(p^\star\in\mathcal P\), known observation-noise scale, and at most \(C\) adversarially corrupted rounds.

Target: establish a Bayesian or frequentist cumulative-regret guarantee for DPD-HP-RCGP-TS that:
- remains sublinear in the clean regime;
- has a corruption penalty depending on \(C\), not on corruption magnitude;
- depends transparently on \(M\), the hyperprior, and candidate information gains;
- is compared against the best valid prior-specific oracle under the same objective.

Do not write down a speculative bound and label it a theorem. Derive it from a valid robust posterior concentration result plus a valid Thompson-sampling/information-ratio argument.

### Proof obstacles that must be resolved

1. **Predictive-score versus decision-regret gap.** Better predictive scores at queried points do not automatically imply smaller optimization regret.
2. **Adaptive sampling.** The queried \(x_t\) depends on the sampled prior. Show that the prior-weight update remains valid under this endogenous query sequence.
3. **Within-prior contamination.** Robust score aggregation does not repair a contaminated posterior unless each model update is also robust.
4. **Observational equivalence.** Two priors may agree on all queried points but disagree near the maximizer. Do not require exact prior identification when it is statistically impossible.
5. **Comparator.** Report both the true-prior oracle and best fixed prior in hindsight. The true prior need not be the finite-horizon regret-best prior.
6. **Misspecification.** If \(p^\star\notin\mathcal P\), change the comparator to a justified best-in-class objective or RKHS approximation. Do not claim recovery of a nonexistent true prior.

If the full regret theorem cannot be established, restrict the claim to a robust hyperprior-stability result and decide whether that is sufficient for a paper. It is not sufficient merely because the experiments look good.

## B.7 Tests and gates

| ID | Test | Setup | Purpose |
|---|---|---|---|
| B0 | Reproduce HP-GP-TS and PE-GP-TS | clean finite-arm tasks | Validate prior-selection baselines |
| B1 | Two priors, clean | 2 kernels, shared objective seeds | Zero-corruption control |
| B2 | Four/eight priors, clean | RBF/Matérn and sparse lengthscale bank | Scaling in bank size |
| B3 | Corruption magnitude | \(A/\sigma\in\{1,10,10^2,10^4\}\) | Test score boundedness and posterior stability |
| B4 | Adaptive corruption | query-aware and value-aware adversaries | Test adversarial model-selection attacks |
| B5 | Prior indistinguishability | priors agree on queried subset, diverge elsewhere | Detect impossible identification claims |
| B6 | Misspecified bank | true kernel omitted | Best-in-class performance |
| B7 | Score ablation | log score, DPD score, clipped log score | Isolate the contribution |
| B8 | Posterior ablation | vanilla GP vs RCGP per prior | Separate robust weighting from robust inference |
| B9 | Runtime | \(M\in\{2,4,8\}\), increasing \(T\) | Assess \(O(MT^3)\)-type cost |

Smoke:
- finite arms \(K\in\{32,64\}\);
- \(T\in\{128,256\}\);
- \(C\in\{0,1,3,5\}\);
- 5 smoke seeds, then 20–30 screening seeds.

Baselines:
- GP-TS with a fixed prior;
- HP-GP-TS;
- PE-GP-TS;
- RCGP-TS with a fixed prior;
- HP-GP-TS with ordinary Gaussian likelihood under corruption;
- DPD hyperprior update with vanilla GP posterior (ablation only);
- DPD hyperprior update with robust per-prior posterior (full method).

## B.8 PASS/FAIL

**B0 PASS:** clean prior-selection baselines reproduce their qualitative behaviour and no implementation leaks the true prior.

**B1–B4 PASS:** bounded score and log-odds lemma pass exact numerical checks; clean regret is not materially degraded; corruption magnitude does not cause unbounded one-step hyperprior collapse.

**B main-branch PASS:** a regret theorem closes and paired screening results show a repeatable advantage over both robust fixed-prior and clean prior-selection baselines in the intended corrupted setting.

**FAIL:** only hyperposterior stability is shown, while decision regret is unchanged or worse; or the theorem relies on an unavailable true-prior label.

## B.9 Proposed code modules

```text
src/bo_research/robust_prior/
    prior_bank.py
    dpd_score.py
    robust_surrogates.py
    hyperprior.py
    robust_hpts.py
    diagnostics.py

experiments/
    b0_reproduce_prior_ts.py
    b1_clean_prior_selection.py
    b2_prior_bank_scaling.py
    b3_corruption_magnitude.py
    b4_adaptive_attack.py
    b5_identifiability.py
    b6_misspecified_bank.py
    b7_score_ablation.py
    b8_posterior_ablation.py
    b9_runtime.py
    b_analyze.py
```
