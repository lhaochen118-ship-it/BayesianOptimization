# A — Budget-Free RCGP-BO
## Primary research branch

## A.1 Research question

Can a GP-BO algorithm retain the magnitude-robustness of RCGP-UCB under frequency-constrained corruption while not requiring the corruption count \(T_c\) as an input to its confidence schedule, and while preserving a near-clean regret rate?

This is **not** the claim “unknown corruption budget is new.” Fast-Slow GP-UCB already handles unknown bounded cumulative additive corruption. The research gap to test is the combination:

- frequency-constrained corruption count;
- arbitrary/unbounded corruption magnitudes;
- robust conjugate GP posterior;
- no prior knowledge of the frequency count;
- a nonvacuous high-probability regret guarantee.

## A.2 Prior-art boundary

1. Fast-Slow GP-UCB (AISTATS 2020), Algorithm 3 and Theorem 10: unknown \(C_{\rm add}\) for bounded cumulative additive corruption. This is a mandatory baseline and a design template, not a novelty claim.
2. RCGP-UCB (ICML 2026): FC-RCGP-UCB and A2-RCGP-UCB handle frequency-constrained, possibly infinite-magnitude corruption. Their theory uses \(T_c\) in the robust confidence multiplier.
3. The RCGP paper's experiments estimate \(T_c\) by counting observations outside the P-IMQ plateau. This is a practical heuristic; it does not itself prove a regret guarantee for the estimated count.
4. RGP-PE (NeurIPS 2022) is a mandatory robust-elimination baseline.

The contribution must be a theorem and an algorithmic mechanism, not merely substituting \(\widehat T_c\) for \(T_c\).

## A.3 Proposed method A1: Multi-Scale Frequency-Robust RCGP (MS-FRCGP)

### Core idea

Port the multi-layer unknown-budget structure of Fast-Slow GP-UCB to the frequency-constrained RCGP setting. Each layer \(\ell\) uses a candidate corruption-count budget
\[
m_\ell=2^\ell,\qquad \ell=1,\ldots,\lceil\log_2 T\rceil.
\]
A layer with \(m_\ell\ge T_c\) should have a valid RCGP confidence sequence if the known-\(T_c\) RCGP theorem's assumptions are satisfied.

The layer-selection and nested candidate-set logic must follow the original Fast-Slow unknown-budget construction. Do not replace it with a simple mixture of UCB scores: the nested elimination argument is what prevents invalid low-budget layers from permanently eliminating the optimum.

### Confidence schedule

For a layer whose candidate budget is \(m_\ell\), use the known-count RCGP form:
\[
\sqrt{\beta_{\ell,t}}
=
\sqrt{\beta'_t(\delta_\ell)}
+
C_{w,T}\sqrt{m_\ell},
\]
or the exact equivalent notation in the pinned RCGP paper/code. The Agent must extract and implement the paper's exact definitions of \(L_T\), \(C_{w,T}\), and \(\beta'_t\); do not guess constants or use the Forrester plateau setting as a theorem configuration.

Use \(\alpha>1\), initially \(\alpha=2\), in the layer's acquisition UCB. Use the corresponding \(\alpha=1\) confidence bounds for the potential-maximizer set, as in Fast-Slow GP-UCB.

### Pseudocode contract

```text
INPUT:
    horizon T, domain D, kernel k, noise assumptions, confidence δ
    RCGP theory parameters (including exact P-IMQ constants)
    layers ell = 1,...,ceil(log2(T))
    m[ell] = 2^ell

INITIALIZE each layer ell:
    its own RCGP state H[ell] = empty
    intersected confidence bounds UCBbar[ell], LCBbar[ell]
    potential-maximizer set M[ell] = D

FOR t = 1,...,T:
    sample layer ell using the Fast-Slow unknown-budget schedule
    (the remaining probability is assigned exactly as in Algorithm 3)

    if M[ell] is empty:
        apply the fallback rule from Fast-Slow Algorithm 3
        do not silently reset an eliminated set

    x_t = argmax_{x in M[ell]} UCB_ell(x; alpha > 1)

    observe y_t through the declared FREQ environment
    update only the selected layer's RCGP state with (x_t, y_t)

    update that layer's intersected UCB/LCB using the running min/max
    update potential-maximizer sets using the nested-set equations
    from Fast-Slow Algorithm 3

    log:
        selected layer, m[ell], layer sample count,
        RCGP weights, P-IMQ plateau flags, posterior diagnostics,
        query, observed reward, logger-only corruption metadata
END FOR

RETURN the observed-data-selected recommendation and all logs
```

Implementation requirement: port the original layer-set recursion exactly and write a line-by-line mapping from Fast-Slow Algorithm 3 to MS-FRCGP. If the proof requires a different update rule, revise the pseudocode before running the experiment.

### Theorem A1 target — unknown-frequency regret transfer

Under the assumptions of the known-\(T_c\) FC-RCGP theorem, and the non-anticipating FREQ adversary, prove a high-probability regret bound for MS-FRCGP that:
- does not take \(T_c\) as an algorithm input;
- is sublinear in the same corruption regime in which the known-\(T_c\) FC-RCGP guarantee is sublinear;
- is at most a polylogarithmic factor worse than the known-\(T_c\) FC-RCGP bound, if the layered construction permits this;
- recovers the standard GP-UCB asymptotic rate when \(T_c=0\), up to the explicitly stated layer overhead.

Do not invent a closed-form rate. First transcribe the exact known-\(T_c\) bound from the final ICML 2026 version, then prove the unknown-budget transfer. If the best achievable bound has a polynomial rather than logarithmic adaptation penalty, state it exactly and assess whether it is still useful.

### Required proof lemmas

- A1-L1: For every layer with \(m_\ell\ge T_c\), its RCGP confidence event holds uniformly over its adaptive query subsequence.
- A1-L2: On the event in L1, the optimum is never removed from the robust layer's potential-maximizer set.
- A1-L3: Nested candidate sets ensure that lower-budget layers cannot permanently force queries outside the robust layer's candidate set.
- A1-L4: The sampling schedule supplies enough pulls to the first robust layer, with a high-probability lower bound.
- A1-L5: Bound regret accumulated by all layers, including the fallback case.
- A1-L6: Establish the clean-regime bound when \(T_c=0\).
- A1-L7: Check whether the result holds for both fixed-centre and anchor-adaptive RCGP, or only one. Do not claim both if only one proof closes.

If L1 fails because the RCGP theorem is not valid on an adaptively selected subsequence, stop and repair the proof. Do not assume optional stopping is harmless.

## A.4 Secondary method A2: plateau-count adaptive confidence

Reproduce the RCGP paper's practical heuristic:
\[
\widehat T_c(t)=\#\{i\le t:\text{P-IMQ residual at }i\text{ lies outside its plateau}\}.
\]
Then test an anytime upper-confidence version of the count.

This is a secondary comparator, not the main theorem unless false-positive and false-negative behaviour is bounded mathematically.

Questions:
- How many clean observations fall outside the plateau?
- How many corrupted observations remain inside it?
- Does the count underestimate \(T_c\) under adaptive corruption?
- Can an undetected small corruption be charged by a bounded residual-influence term?
- Can a confidence sequence be built without assuming independent flags?

Do not use an e-process merely because it is fashionable. It must be a valid test supermartingale under the adaptive sampling and robust residual process. If its null conditional expectation cannot be established, it is not a valid e-process.

## A.5 Tests and gates

| ID | Test | Setup | Purpose |
|---|---|---|---|
| A0 | Fast-Slow unknown-\(C_{\rm add}\) reproduction | finite arms; bounded rewards; known published config | Validate layered runner and prior-art baseline |
| A1 | FC-RCGP known-\(T_c\) reproduction | FREQ; exact theory constants | Validate RCGP theorem configuration |
| A2 | A2-RCGP known-\(T_c\) reproduction | FREQ; adaptive centering | Validate second RCGP baseline |
| A3 | P-IMQ count heuristic | clean + FREQ | Quantify false positives/negatives |
| A4 | MS-FRCGP smoke | finite domain; \(T=128\); \(T_c\in\{0,1,2,4\}\) | Test layer invariants |
| A5 | Magnitude stress | \(A/\sigma\in\{1,10,10^2,10^4\}\), plus a separate numerical-limit test | Confirm magnitude robustness |
| A6 | Adversary information sets | oblivious, query-adaptive, value-adaptive | Test assumptions and stronger adversary |
| A7 | Dimension/scaling | \(d\in\{1,2,4\}\), \(T\in\{128,256,512\}\) | Check scaling; d=4 only after lower-dimensional pass |
| A8 | Misspecified kernel | true objective from a different smoothness family | Identify theorem/practice boundary |
| A9 | Runtime and numerical stability | increasing history size | Check feasibility |

Smoke configuration:
- finite grid: 64 and 128 arms;
- continuous low-dimensional check only after finite-domain invariants pass;
- 5 seeds for smoke, 20–30 for screening;
- \(T_c\in\{0,1,2,4\}\);
- no dense parameter sweep.

### A.6 PASS/FAIL rules

**A0 PASS:** published unknown-\(C_{\rm add}\) qualitative and quantitative behaviour is reproduced within a declared tolerance; no hidden \(C_{\rm add}\) is passed to the algorithm.

**A1/A2 PASS:** known-\(T_c\) RCGP baseline matches the official algorithm under a theory-valid configuration; clean performance is consistent with the zero-cost claim.

**A3 PASS:** count estimator diagnostics are complete, including clean false positives and corrupted false negatives. This test alone cannot make A PASS.

**A4 PASS:** nested-set invariants hold at every step; no layer removes the optimum on clean/known robust-layer diagnostic runs; deterministic replay passes.

**A main-branch PASS:** the theorem proof closes, Wave 2 paired regret is competitive with known-\(T_c\) RCGP, and clean performance remains close to GP-UCB. Otherwise mark `FAIL` or `INCONCLUSIVE` and stop expensive runs.

## A.7 Proposed code modules

```text
src/bo_research/budget_free/
    layer_schedule.py       # sampling probabilities and fallback
    rcgp_theory_config.py   # exact L_T, C_w,T, beta constants
    rcgp_layer.py           # one budget-guessed RCGP instance
    confidence_sets.py      # intersected UCB/LCB and nested M_ell
    algorithm.py            # MS-FRCGP ask/tell policy
    diagnostics.py          # layer counts, plateau flags, coverage

experiments/
    a0_fast_slow_unknown_c.py
    a1_rcgp_known_tc.py
    a2_rcgp_adaptive_center.py
    a3_plateau_count_diagnostics.py
    a4_ms_frcgp_smoke.py
    a5_magnitude_stress.py
    a6_adversary_matrix.py
    a7_scaling.py
    a8_kernel_misspecification.py
    a_analyze.py
```

Do not alter upstream RCGP. The existing project adapter's Forrester configuration is a practical baseline, not the theoretical parameterization.
