# 05 — FRG-BO Test Specification (F1–F4)

# F1 — Fisher Metric Mathematical Verification

For Gaussian predictive distribution:
\[
p(y|x)=\mathcal N(\mu(x),\sigma^2(x)),
\]
parameterized by \((\mu,\log\sigma)\), the Fisher matrix is:
\[
\mathcal I=
\begin{bmatrix}1/\sigma^2&0\\0&2\end{bmatrix}.
\]

Pullback metric:
\[
G(x)=\frac{\nabla\mu(x)\nabla\mu(x)^\top}{\sigma^2(x)}
+2\nabla\log\sigma(x)\nabla\log\sigma(x)^\top.
\]

### Steps
1. Construct GP posterior.
2. Calculate posterior mean and standard deviation.
3. Calculate gradients using autodiff.
4. Construct \(G(x)\).
5. Check symmetry and PSD.
6. Record eigenvalues and condition number.
7. Compare autodiff against finite differences on selected points.

### Pseudocode

```python
def test_f1_fisher_metric(model, query_points):
    for x in query_points:
        x = x.detach().requires_grad_(True)
        mu = model.posterior_mean(x)
        sigma = model.posterior_std(x)

        grad_mu = autograd_gradient(mu, x)
        grad_log_sigma = autograd_gradient(log(sigma), x)

        G = (
            outer(grad_mu, grad_mu) / sigma**2
            + 2 * outer(grad_log_sigma, grad_log_sigma)
        )

        assert approximately_symmetric(G)
        eigvals = eigvalsh(G)
        assert min(eigvals) >= -1e-8

        save_metric(x, G, eigvals, condition_number(G))
```

PASS: correct derivatives, symmetry, PSD within tolerance, stable behavior under small observation noise.

---

# F2 — FITR Reproduction and Prior-Art Audit

This is reproduction, not a novelty claim.

### Steps
1. Obtain and read full primary FITR paper and supplementary material.
2. Record exact metric definition.
3. Reproduce acquisition optimization.
4. Reproduce trust-region update logic.
5. Match benchmarks, budgets and seeds where possible.
6. Compare with Euclidean trust-region BO and lengthscale-scaled trust regions.
7. Record deviations and unresolved details.

### Pseudocode

```python
def test_f2_fitr_reproduction():
    methods = [
        "euclidean_trust_region",
        "lengthscale_scaled_tr",
        "fitr",
    ]
    for benchmark in GEOMETRIC_BENCHMARKS:
        for method in methods:
            results = run_bo(
                benchmark=benchmark,
                method=method,
                seeds=SEEDS,
                matched_budget=True,
            )
            save_results(results)
    compare_with_published_fitr_results()
```

Gate: if FITR cannot be reproduced adequately, or the proposed method has no distinguishable theoretical contribution, do not proceed to novelty claims.

---

# F3 — Fisher Geometry Under Corruption

Hypothesis: robust posterior modeling may preserve local predictive Fisher geometry better than standard GP regression under corruption.

Metric distortion:
\[
D_G=\frac{\|G_{corrupt}-G_{clean}\|_F}
{\|G_{clean}\|_F+\epsilon}.
\]

Eigenvalue distortion:
\[
D_\lambda=\frac{\|\lambda_{corrupt}-\lambda_{clean}\|_2}
{\|\lambda_{clean}\|_2+\epsilon}.
\]

Also calculate largest principal angle between leading eigenspaces.

### Steps
1. Generate clean synthetic objective.
2. Fit clean GP.
3. Fit corrupted GP.
4. Fit RCGP on corrupted observations.
5. Calculate metrics at identical query points.
6. Compare spectra, eigenspaces and condition numbers.
7. Repeat over corruption budgets and magnitudes.

### Pseudocode

```python
def test_f3_geometry_distortion():
    for seed in SEEDS:
        X, y_clean = generate_dataset(seed)
        y_corrupt = inject_corruption(X, y_clean)

        gp_clean = fit_gp(X, y_clean)
        gp_corrupt = fit_gp(X, y_corrupt)
        rcgp = fit_rcgp(X, y_corrupt)

        for x in evaluation_grid():
            G0 = fisher_metric(gp_clean, x)
            G1 = fisher_metric(gp_corrupt, x)
            G2 = fisher_metric(rcgp, x)

            save_metric_comparison(
                clean=G0,
                corrupted=G1,
                robust=G2,
            )
```

PASS: robust posterior geometry is measurably more stable in at least some controlled corruption regimes. Otherwise reject or redesign the hypothesis.

---

# F4 — Robust Fisher Trust-Region Candidate

Candidate robust metric:
\[
G_t^{rob}(x)=
\frac{\nabla\mu_{R,t}(x)\nabla\mu_{R,t}(x)^\top}
{\sigma_{R,t}^2(x)}
+2\nabla\log\sigma_{R,t}(x)\nabla\log\sigma_{R,t}(x)^\top.
\]

Damped metric:
\[
\widetilde G_t(x)=G_t^{rob}(x)+\lambda I.
\]

Local trust region:
\[
(x-x_t)^\top\widetilde G_t(x_t)(x-x_t)\leq r^2.
\]

This is a local quadratic approximation, not necessarily an exact geodesic ball.

### Steps
1. Fit RCGP.
2. Calculate robust posterior Fisher metric at current center.
3. Apply documented damping.
4. Construct local ellipsoid.
5. Optimize acquisition within ellipsoid.
6. Query objective.
7. Update center/radius using predeclared rule.
8. Compare against FITR, RCGP and RCGP with Euclidean trust region.

### Pseudocode

```python
def test_f4_robust_fisher_bo(config):
    D = initialize_sobol_design(config)
    center = initial_best_point(D)
    radius = config.initial_radius

    for t in range(config.total_budget):
        robust_gp = fit_rcgp(D)
        G = fisher_metric(robust_gp, center)
        G_damped = G + config.damping * identity(config.dimension)

        region = local_ellipsoid(center, G_damped, radius)
        x_next = optimize_acquisition(
            robust_gp,
            region,
            matched_optimizer_budget=config.optimizer_budget,
        )

        y_observed = evaluate_corrupted_objective(x_next)
        D.append(x_next, y_observed)

        if clean_objective_improves(x_next):
            radius = min(config.max_radius, radius * 1.5)
            center = x_next
        else:
            radius = max(config.min_radius, radius * 0.5)

    return evaluate_metrics(D)
```

Gate: proceed only if F3 shows metric stability and F4 improves beyond both RCGP and FITR under matched budgets. If result is only “RCGP + FITR works better”, that alone is insufficient novelty.
