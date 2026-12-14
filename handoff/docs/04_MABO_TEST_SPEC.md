# 04 — MABO Test Specification (M1–M4)

# M1 — Smoothness Packing and Fano Diagnostic

Construct separated bump functions:

\[
f_j(x)=\Delta\psi((x-z_j)/h),\qquad \Delta\asymp Lh^\beta.
\]

Use compactly supported smooth bump \(\psi\), separated centers \(z_j\), and non-overlapping supports.

### Steps
1. Generate candidate bump centers.
2. Construct bump family.
3. Verify smoothness and support separation.
4. Calculate pairwise function differences.
5. Run adaptive BO policies.
6. Calculate trajectory-dependent KL divergence.
7. Evaluate Fano information condition.
8. Compare predicted difficulty with observed simple regret.

### Pseudocode

```python
def test_m1_fano_packing():
    for d in [1, 2, 4]:
        for beta in [1.0, 2.0]:
            for T in [64, 128, 256]:
                h = choose_bump_width(T, d, beta)
                centers = create_disjoint_centers(h, d)
                functions = [
                    make_bump_function(center, h, beta)
                    for center in centers
                ]
                verify_smoothness_and_support(functions)

                for policy in BASELINE_POLICIES:
                    for seed in SEEDS:
                        for j, f_j in enumerate(functions):
                            trajectory = run_policy(policy, f_j, seed, T)
                            kl = calculate_adaptive_trajectory_kl(
                                trajectory, f_j, reference_function
                            )
                            save(j, kl, trajectory.simple_regret)
                evaluate_fano_condition()
```

For adaptive policies, calculate KL for the full sequential observation process, accounting for policy-dependent queries. A fixed-design KL expression is not automatically valid for arbitrary adaptive BO.

Outputs: bump plots, smoothness checks, pairwise KL matrices, average KL versus \(\log M\), simple regret distributions.

---

# M2 — Adversarial Corruption Lower-Bound Construction

Candidate adversary: when the algorithm queries inside the true bump support, replace the observation with the reference-function value, subject to budget \(C\).

### Steps
1. Reuse M1 bump family.
2. Run adaptive policy.
3. Detect whether query falls inside hidden bump support.
4. Spend corruption only when permitted and budget remains.
5. Replace value with reference value.
6. Update policy with corrupted observation.
7. Calculate regret and information.
8. Repeat over budgets.

### Pseudocode

```python
def test_m2_corruption_lower_bound():
    for T in [64, 128, 256]:
        budgets = [
            0,
            floor(T ** (1/7)),
            floor(T ** (1/4)),
            floor(T ** (1/3)),
        ]
        for C in budgets:
            for f in BUMP_FAMILY:
                for policy in BASELINE_POLICIES:
                    history = []
                    used = 0
                    for t in range(T):
                        x = policy.propose(history)
                        clean_y = f(x)

                        if inside_bump_support(x, f) and used < C:
                            observed_y = reference_function(x)
                            used += 1
                        else:
                            observed_y = clean_y + gaussian_noise()

                        policy.update(x, observed_y)
                        history.append((x, observed_y))

                    save(
                        T, C, f, policy,
                        simple_regret(history),
                        used_corruptions=used,
                    )
```

State whether the adversary is adaptive to query location only or also to clean function value. This construction is not a theorem until the adversary and observation model are precisely defined and the information argument is proved.

Metrics: informative observations, corruptions used, simple regret, cumulative regret, adaptive KL and Fano-condition frequency.

---

# M3 — Oracle Adaptation Gap

Use six experts:
\[
\beta\in\{1,2\},\quad
C\in\{0,\lfloor T^{1/7}\rfloor,\lfloor T^{1/4}\rfloor\}.
\]

Candidate aggregation:
\[
w_{m,t+1}\propto w_{m,t}
\exp\{\eta\,\operatorname{clip}(\ell_{m,t},-B,B)\}.
\]

Here \(\ell\) must be a reward score (larger is better). If using a loss, negate it before update.

### Pseudocode

```python
def test_m3_adaptive_experts(T):
    experts = create_six_experts(
        smoothness=[1, 2],
        corruption_budgets=[
            0, floor(T ** (1/7)), floor(T ** (1/4))
        ],
    )
    weights = uniform_weights(experts)
    history = []

    for t in range(T):
        proposals = [expert.propose(history) for expert in experts]
        x_next = weighted_acquisition_selection(proposals, weights)
        observed_y = evaluate_with_corruption(x_next)

        for expert in experts:
            reward_score = expert.predictive_log_score(x_next, observed_y)
            score = clip(reward_score, -B, B)
            weights[expert] *= exp(eta * score)

        weights = normalize(weights)
        history.append((x_next, observed_y))

    return evaluate_regret(history)
```

Comparisons:
1. Oracle smoothness and oracle corruption budget.
2. Unknown smoothness, known corruption budget.
3. Known smoothness, unknown corruption budget.
4. Both unknown.
5. Single fixed GP baseline.

Metrics:
\[
G_T=R_T^{adaptive}/R_T^{oracle}
\]
and absolute regret gap. Oracle is diagnostic only.

PASS: adaptive performance should approach oracle performance without knowing true parameters. If it fails, diagnose expert coverage, score corruption, aggregation or a possible fundamental adaptation cost.

---

# M4 — Minimax Scaling and Phase Transition

### Steps
1. Fix function class and smoothness.
2. Run \(T\in\{64,128,256\}\).
3. Use selected corruption regimes.
4. Run paired seeds.
5. Fit log-log slopes with uncertainty intervals.
6. Compare empirical behavior with independently derived upper/lower bounds.
7. Identify regime changes.

### Pseudocode

```python
def test_m4_scaling():
    for d in [1, 2, 4]:
        for beta in [1, 2]:
            for T in [64, 128, 256]:
                budgets = [
                    0,
                    floor(T ** (1/7)),
                    floor(T ** (1/4)),
                    floor(T ** (1/3)),
                ]
                for C in budgets:
                    result = run_multiseed_experiment(
                        dimension=d,
                        smoothness=beta,
                        total_budget=T,
                        corruption_budget=C,
                    )
                    save_scaling_result(result)

    fit_log_log_slopes_with_intervals()
    compare_with_proven_theoretical_rates()
```

Outputs: regret versus \(T\), regret versus \(C\), scaling exponent estimates, oracle/adaptive ratios, phase-transition plots.

A favorable empirical slope is not a minimax theorem. Continue only when theoretical proof explains the observed rate and assumptions.
