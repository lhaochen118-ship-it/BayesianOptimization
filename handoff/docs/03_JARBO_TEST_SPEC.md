# 03 — JARBO Test Specification (J0–J6)

# J0 — Official RCGP Reproduction

**Purpose:** Establish a trustworthy baseline.

### Steps
1. Clone the official RCGP repository.
2. Checkout the pinned commit.
3. Install the original environment.
4. Run original tests.
5. Run the original Forrester adversarial experiment.
6. Preserve configs and outputs.
7. Re-run with the same seed to check reproducibility.
8. Record deviations from published results.

### Commands

```bash
git clone https://github.com/EZZERG/RCGP.git
cd RCGP
git checkout 68bd978dfe4de28aed02184efc64ea343cfa9afc
uv sync
uv run pytest tests -q
uv run python experiments/synthetic/forrester_adversarial.py
```

### Pseudocode

```python
def test_j0_reproduce_rcgp():
    repo = checkout_pinned_rcgp()
    install_original_environment(repo)
    assert run_unit_tests(repo).passed
    config = load_original_forrester_config(repo)
    results = run_original_experiment(
        config=config,
        methods=["GP", "RCGP", "A2RCGP"],
        seeds=config.original_seeds,
    )
    save_raw_results(results)
    return compare_with_published_results(results)
```

### PASS
Original tests pass, original script runs, repeated runs are reproducible within documented tolerance, and no upstream source modification is required.

If exact paper numbers differ, report environment, version, seed and hardware differences. Do not tune to force a match.

### Outputs
`results/raw/J0/{individual_runs.csv,original_config.yaml,summary.json,cumulative_regret.png,environment.txt}` and `reports/experiment_reports/J0.md`.

---

# J1 — Exact Influence Decomposition Verification

**Purpose:** Numerically verify Gaussian conditioning identity and Cauchy–Schwarz bound.

### Critical assumptions
- Same kernel and hyperparameters in both posterior calculations.
- Same mean function and likelihood noise.
- Gaussian conditioning.
- The clean/corrupt partition is known to the test harness only.
- Do not independently refit hyperparameters on clean and full datasets for this identity check.

Partition data into clean \(U\) and corrupted \(C\):

\[
S=K_{CC\mid U}+\sigma^2I,\quad
g=y_C-\mu_U(X_C),\quad
u(x)=k_{C,x\mid U}.
\]

Then:
\[
\Delta\mu(x)=u(x)^\top S^{-1}g,\quad
\mathcal I=\sqrt{g^\top S^{-1}g}.
\]

And:
\[
|\Delta\mu(x)|\leq
\mathcal I\sqrt{u(x)^\top S^{-1}u(x)}.
\]

### Steps
1. Generate synthetic GP dataset.
2. Sample 20–50 points.
3. Designate a subset as corrupted.
4. Fit full-data and clean-only GPs with identical fixed hyperparameters.
5. Calculate posterior mean difference.
6. Independently calculate conditional Gaussian decomposition.
7. Compare both values on a dense query grid.
8. Verify Cauchy–Schwarz inequality.
9. Repeat across dimensions and corruption sets.

### Pseudocode

```python
def test_j1_influence_identity(kernel, X, y, corruption_mask, noise_var):
    X_u, y_u = X[~corruption_mask], y[~corruption_mask]
    X_c, y_c = X[corruption_mask], y[corruption_mask]

    gp_u = fit_exact_gp_fixed_hyperparams(X_u, y_u, kernel, noise_var)
    gp_full = fit_exact_gp_fixed_hyperparams(X, y, kernel, noise_var)

    Xq = make_dense_query_grid()
    delta_actual = gp_full.mean(Xq) - gp_u.mean(Xq)

    S = gp_u.conditional_observation_covariance(X_c)
    S = S + noise_var * identity(len(X_c))
    g = y_c - gp_u.mean(X_c)
    u = gp_u.conditional_cross_covariance(X_c, Xq)

    v = solve_spd(S, g)
    delta_predicted = transpose(u) @ v

    influence = sqrt(dot(g, solve_spd(S, g)))
    geometric_factor = sqrt_columnwise(
        transpose(u) @ solve_spd(S, u)
    )
    bound = influence * geometric_factor

    return {
        "identity_error": max_abs(delta_actual - delta_predicted),
        "bound_violation": max(max(abs(delta_actual) - bound, 0)),
        "influence": influence,
    }
```

Use float64. Test dimensions 1, 2, 6 and 10, with 1, 2, 3 and 4 corrupted observations respectively. Use 20 seeds.

### PASS
Identity error below \(10^{-7}\) in well-conditioned float64 cases. Bound violations below \(10^{-8}\), subject to logged tolerance. Ill-conditioned cases are reported, not silently removed.

---

# J2 — Influence Geometry Versus Corruption Count

**Hypothesis:** Equal corruption counts can produce substantially different posterior distortions.

Configurations:
- High leverage: corrupt locations with largest posterior leverage.
- Low leverage: corrupt locations with smallest posterior leverage.
- Correlated cluster: corrupt a group of mutually correlated locations.

Keep corruption count and magnitude identical.

### Steps
1. Generate fixed design and clean GP.
2. Calculate posterior leverage.
3. Construct three corruption sets.
4. Inject equal-magnitude corruption.
5. Fit corrupted models.
6. Measure posterior mean/variance distortion on a common query grid.
7. Calculate oracle influence for analysis only.
8. Compare distortion, influence and corruption count.

### Pseudocode

```python
def test_j2_geometry_vs_count():
    for seed in SEEDS:
        X, y_clean = generate_gp_dataset(seed)
        clean_gp = fit_gp(X, y_clean)
        leverage = compute_posterior_leverage(clean_gp, X)

        sets = {
            "high": select_top_k(leverage),
            "low": select_bottom_k(leverage),
            "cluster": select_correlated_cluster(X, clean_gp.kernel),
        }

        for label, C in sets.items():
            y_bad = inject_equal_corruption(y_clean, C, magnitude=100)
            gp_bad = fit_gp(X, y_bad)
            distortion = posterior_distortion(clean_gp, gp_bad, query_grid())
            influence = calculate_oracle_influence(X, y_bad, C, clean_gp)
            save(seed, label, len(C), distortion, influence)
```

Metrics: posterior mean distortion, posterior variance distortion, influence, corruption count, correlation between influence and distortion.

### PASS
Influence explains meaningful differences between same-count corruption sets. Otherwise reassess whether the proposed quantity is useful or sufficient.

---

# J3 — Candidate Observable Influence Estimation

**Purpose:** Estimate influence without revealing corruption mask.

Candidate estimators:
1. Standardized LOO residual:
\[
z_i=\frac{|y_i-\mu_{-i}(x_i)|}
{\sqrt{\sigma^2_{-i}(x_i)+\sigma^2}}.
\]
2. RCGP reliability/weight diagnostics.
3. Adaptive threshold starting point:
\[
\tau_n=\sqrt{2\log(2n/\delta)}.
\]

The threshold is a heuristic until calibrated under residual dependence and hyperparameter estimation.

### Steps
1. Generate clean and corrupted datasets.
2. Hide labels from estimator.
3. Calculate LOO residuals and robust weights.
4. Construct suspected support.
5. Fit estimated-clean GP.
6. Estimate \(S\), \(g\), and influence.
7. Compare to oracle influence.
8. Measure detection and underestimation.

### Pseudocode

```python
def estimate_influence_proxy(X, y, method):
    if method in {"loo", "threshold"}:
        scores = compute_loo_standardized_residuals(X, y)
    elif method == "robust_weights":
        model = fit_rcgp(X, y)
        scores = inverse_reliability_scores(model)
    else:
        raise ValueError(method)

    if method == "threshold":
        suspected = scores > calibrated_threshold(len(y))
    else:
        suspected = select_candidate_outliers(scores)

    X_u_hat, y_u_hat = X[~suspected], y[~suspected]
    X_c_hat, y_c_hat = X[suspected], y[suspected]

    if len(X_c_hat) == 0:
        return {"estimated_influence": 0.0, "suspected_support": suspected}

    gp_u_hat = fit_gp(X_u_hat, y_u_hat)
    g_hat = y_c_hat - gp_u_hat.mean(X_c_hat)
    S_hat = gp_u_hat.conditional_observation_covariance(X_c_hat)
    S_hat += gp_u_hat.noise_var * identity(len(X_c_hat))
    influence_hat = sqrt(dot(g_hat, solve_spd(S_hat, g_hat)))

    return {
        "estimated_influence": influence_hat,
        "suspected_support": suspected,
    }
```

### Critical restriction
\(\widehat{\mathcal I}\) is a proxy, not an upper certificate. Do not call it a valid bound unless a proof establishes the required one-sided relation under explicit assumptions.

Metrics: precision, recall, F1, AUPRC, relative influence error, underestimation frequency, false-positive rate on clean data.

### PASS
At least one proxy tracks oracle influence consistently better than a corruption-count-only proxy across multiple regimes.

---

# J4 — Influence Certificate Coverage and Sharpness

Candidate:
\[
B_t(x)=(\sqrt{\beta_t}+\widehat{\mathcal I}_t)\widehat\sigma_t(x).
\]

Compare oracle influence bound, LOO proxy, robust-weight proxy, published RCGP confidence bound and standard GP-UCB bound.

### Pseudocode

```python
def test_j4_certificate():
    for seed in SEEDS:
        D, hidden_mask = generate_dataset(seed)
        oracle_I = compute_oracle_influence(D, hidden_mask)
        estimates = [
            estimate_influence_proxy(*D, "loo"),
            estimate_influence_proxy(*D, "robust_weights"),
            estimate_influence_proxy(*D, "threshold"),
        ]

        X_eval = evaluation_grid()
        for estimate in estimates:
            bound = build_candidate_bound(D, estimate, X_eval)
            true_error = true_prediction_error(D, X_eval)
            coverage = mean(true_error <= bound)
            sharpness = mean(bound)
            save(seed, estimate, coverage, sharpness)
```

Report coverage versus nominal confidence, mean interval width, undercoverage probability, coverage by corruption magnitude/budget, and confidence intervals around empirical coverage.

### Gate
Target 95% nominal coverage as the primary calibration point, but also report sharpness. Wide intervals that trivially cover are not success. Empirical coverage is not a theorem.

---

# J5 — Sequential JARBO Performance

Candidate variants:

| Variant | Influence | Variance |
|---|---|---|
| J5-0 | None | Standard GP |
| J5-1 | Oracle | Oracle clean variance |
| J5-2 | Oracle | RCGP variance |
| J5-3 | LOO proxy | Estimated clean variance |
| J5-4 | Robust-weight proxy | Estimated clean variance |
| J5-5 | Corruption count | RCGP variance |

J5-1 is oracle diagnostic only.

Candidate acquisition:
\[
\alpha_t(x)=\mu_{R,t}(x)+
(\sqrt{\beta_t}+\lambda_I\widehat{\mathcal I}_t)\widehat\sigma_t(x).
\]

### Pseudocode

```python
def run_jarbo(config):
    D = initialize_sobol_design(config)
    logger_history = []

    for t in range(config.total_budget):
        if t < config.n_initial:
            x_next = next_initial_point(D)
        else:
            model = fit_robust_surrogate(D)
            mu = model.posterior_mean
            influence = estimate_influence(
                D,
                method=config.influence_type,
                oracle_data=logger_history if config.is_oracle else None,
            )
            sigma = estimate_variance(D, config.variance_type)
            acq = mu + (
                sqrt(beta(t)) + config.lambda_I * influence
            ) * sigma
            x_next = optimize_acquisition(
                acq, bounds=[0, 1], restarts=10, raw_samples=512
            )

        clean_y = objective(x_next)
        observed_y, metadata = corruption_process.corrupt(
            t, x_next, clean_y, logger_history
        )

        # Policy sees only x_next and observed_y.
        D.append(x_next, observed_y)

        # Metadata is evaluator/logger-only.
        logger_history.append(
            logger_record(x_next, clean_y, observed_y, metadata)
        )

    return calculate_metrics(logger_history)
```

Benchmarks:
- J5-A Forrester, clean.
- J5-B Forrester, random corruption.
- J5-C Branin, random corruption.
- J5-D Branin, adaptive corruption.
- J5-E Hartmann6, adaptive corruption.
- J5-F Ackley10, random corruption.

Use 20 seeds for screening. Compare GP-UCB, stable/adaptive RCGP-UCB, A2RCGP and JARBO variants.

### PASS
Screening target: at least 10% improvement in median cumulative regret on two or more independent settings, with paired statistical evidence, reasonable clean performance and acceptable overhead. This is a screening rule, not a theorem or publication guarantee.

---

# J6 — JARBO Ablation and Complexity

Ablations:
- J6-A remove influence term.
- J6-B replace influence with corruption count.
- J6-C replace Mahalanobis norm with Euclidean norm.
- J6-D replace estimated clean variance with RCGP variance.
- J6-E remove adaptive weighting.
- J6-F oracle influence.
- J6-G LOO influence.

### Pseudocode

```python
def test_j6_ablation():
    variants = build_predeclared_ablation_variants()
    for variant in variants:
        for seed in CONFIRMATION_SEEDS:
            result = run_jarbo(config=variant, seed=seed)
            save_result(result)
    return paired_statistical_comparison(variants)
```

Measure model fit time, influence estimation time, acquisition time, Cholesky count, memory and numerical failures.

If naive LOO requires \(n\) separate GP fits, investigate an exact or approximate efficient LOO implementation and prove/validate equivalence.

### Gate
Continue only if influence adds measurable value beyond extra compute and baseline tuning.
