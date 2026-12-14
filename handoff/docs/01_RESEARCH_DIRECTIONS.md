# 01 — Research Directions and Mathematical Scope

# A. JARBO — Influence-Geometry Robust Bayesian Optimization

## A1. Motivation

Corruption-count-based uncertainty inflation can be conservative because it treats every corrupted observation as equally damaging. In a Gaussian conditioning setting, the effect of an additional observation depends on its conditional covariance with the query point and on its residual relative to the clean-data posterior.

Partition observations into clean indices U and corrupted indices C. Condition first on clean observations. Define:

\[
S=K_{CC\mid U}+\sigma^2 I,\quad
g=y_C-\mu_U(X_C),\quad
u(x)=k_{C,x\mid U}.
\]

For a fixed kernel, fixed hyperparameters and Gaussian likelihood:

\[
\mu_{U\cup C}(x)-\mu_U(x)=u(x)^\top S^{-1}g.
\]

By Cauchy–Schwarz in the \(S^{-1}\) geometry:

\[
|\mu_{U\cup C}(x)-\mu_U(x)|
\leq
\sqrt{g^\top S^{-1}g}
\sqrt{u(x)^\top S^{-1}u(x)}.
\]

This is a Gaussian conditioning result. It does not automatically transfer to every robust conjugate GP implementation, nor does it make the hidden clean/corrupt partition observable.

## A2. Proposed influence quantity

\[
\mathcal I=\sqrt{g^\top S^{-1}g}.
\]

Investigate whether an online estimate \(\widehat{\mathcal I}\), built only from observed data, can safely upper-bound or calibrate unknown influence.

Candidate proxies:
- Standardized leave-one-out residuals.
- RCGP reliability/weight diagnostics.
- Robust residual scores with a calibrated threshold.
- A combination of residual and leverage information.

These are hypotheses, not certificates.

## A3. Candidate acquisition heuristic

\[
\alpha_t(x)=\mu_{R,t}(x)+
\left(\sqrt{\beta_t}+\lambda_I\widehat{\mathcal I}_t\right)
\widehat\sigma_t(x).
\]

This is an empirical candidate. It is not a valid UCB guarantee until the confidence argument is proved under stated model and corruption assumptions.

## A4. Falsifiable hypotheses

- H-J1: The exact Gaussian conditioning identity is numerically verified under fixed hyperparameters.
- H-J2: Equal corruption counts can create different posterior distortions because of geometry.
- H-J3: At least one observable proxy tracks oracle influence better than corruption count alone.
- H-J4: An observable certificate can achieve calibrated coverage without unacceptably wide intervals.
- H-J5: A deployable influence-aware BO policy improves regret over strong robust baselines in multiple controlled settings.

## A5. Main failure modes

- Re-fitting kernel hyperparameters separately invalidates the simple fixed-hyperparameter identity comparison.
- LOO residuals can be large for legitimate high-noise or model-misspecified points.
- A proxy can underestimate true influence.
- Coverage can look good only because intervals are too wide.
- An oracle variant can perform well while no deployable estimator works.
- Improvement may come from extra compute rather than the influence mechanism.

---

# B. MABO — Minimax-Adaptive Bayesian Optimization

## B1. Motivation

A BO policy may not know smoothness \(\beta\), smoothness radius \(L\), corruption budget \(C\), noise structure or appropriate kernel family.

The key question is whether optimization-only objectives permit better adaptation than estimating the entire function, and what the unavoidable adaptation cost is.

## B2. Function packing

Construct separated bump functions:

\[
f_j(x)=\Delta\psi((x-z_j)/h),\qquad \Delta\asymp Lh^\beta.
\]

The centers \(z_j\) must have non-overlapping bump supports. A compactly supported smooth bump \(\psi\) is required. Verify actual Hölder/Sobolev smoothness conditions and state them mathematically.

For a fixed design and Gaussian noise, KL calculations are straightforward. For adaptive BO policies, KL must be computed for the complete adaptive observation trajectory, including policy-dependent query distributions.

## B3. Corruption construction

An adaptive adversary can attempt to hide a bump by replacing observations queried in its support with reference-function values, subject to a budget \(C\). This is a lower-bound construction candidate, not a theorem.

Verify that the adversary conforms to the exact corruption model being claimed. Distinguish:
- Oblivious corruption.
- Adaptive corruption based on the query.
- Adaptive corruption based on the clean function value.
- Replacement corruption versus additive corruption.

## B4. Adaptive expert candidate

Use a sparse expert family:

\[
\beta\in\{1,2\},\quad
C\in\{0,\lfloor T^{1/7}\rfloor,\lfloor T^{1/4}\rfloor\}.
\]

This creates six experts. Each expert uses its own model/acquisition assumptions. Aggregate using a clipped predictive score as a heuristic.

If \(\ell_{m,t}\) is a reward score where larger is better:

\[
w_{m,t+1}\propto w_{m,t}\exp(\eta\,\operatorname{clip}(\ell_{m,t},-B,B)).
\]

If using a loss such as negative log predictive density, reverse the sign. The code and report must make the convention explicit.

This aggregation rule is not automatically a BO regret theorem. A valid analysis must account for adaptive data, corrupted scores and the effect of expert selection on query locations.

## B5. Central hypotheses

- H-M1: A separated bump family satisfies the stated smoothness and packing conditions.
- H-M2: Limited adaptive corruption reduces the information available to identify the maximizer.
- H-M3: There is a measurable oracle-adaptation gap when \(\beta\) and/or \(C\) are unknown.
- H-M4: Empirical scaling is consistent with a separately derived upper/lower bound.

## B6. Main failure modes

- Incorrect bump smoothness.
- Overlapping supports.
- Incorrect adaptive KL calculation.
- An adversary stronger than the declared corruption model.
- Confusing empirical log-log slopes with minimax exponents.
- Comparing adaptive and oracle methods on different random environments.

---

# C. FRG-BO — Fisher–RKHS Geometry Bayesian Optimization

## C1. Motivation

For a Gaussian predictive distribution parameterized by \((\mu,\log\sigma)\), the Fisher information is:

\[
\mathcal I(\mu,\log\sigma)=
\begin{bmatrix}1/\sigma^2&0\\0&2\end{bmatrix}.
\]

The pullback metric on input space is:

\[
G(x)=
\frac{\nabla\mu(x)\nabla\mu(x)^\top}{\sigma^2(x)}
+2\nabla\log\sigma(x)\nabla\log\sigma(x)^\top.
\]

This measures local changes in the predictive distribution.

## C2. Novelty boundary

Fisher-information geometry and Fisher trust-region BO already exist in prior work. FITR is a required comparator. Merely reproducing its metric or applying it to a different benchmark is not sufficient novelty.

The proposed research question is narrower:

Does robust posterior modeling preserve or improve the stability of predictive Fisher geometry under adversarial corruption, and does that yield a distinct theoretical or empirical benefit?

## C3. Candidate robust metric

\[
G_t^{rob}(x)=
\frac{\nabla\mu_{R,t}(x)\nabla\mu_{R,t}(x)^\top}
{\sigma_{R,t}^2(x)}
+2\nabla\log\sigma_{R,t}(x)
\nabla\log\sigma_{R,t}(x)^\top.
\]

Use damping:

\[
\widetilde G_t(x)=G_t^{rob}(x)+\lambda I.
\]

A local quadratic trust region is:

\[
\mathcal T_t(r)=
\{x:(x-x_t)^\top\widetilde G_t(x_t)(x-x_t)\leq r^2\}.
\]

This is a local approximation; do not call it an exact geodesic ball unless geodesic distance is actually computed.

## C4. Central hypotheses

- H-F1: The metric is symmetric PSD within numerical tolerance.
- H-F2: FITR can be reproduced sufficiently to form a fair baseline.
- H-F3: Corruption changes standard GP Fisher geometry more than robust GP Fisher geometry in controlled settings.
- H-F4: A robust Fisher trust-region policy adds value beyond RCGP and FITR separately.

## C5. Main failure modes

- Metric is rank deficient or poorly conditioned.
- Automatic differentiation is inconsistent.
- Apparent stability is caused by damping dominating the metric.
- Improvement is explained by a different trust-region radius or acquisition budget.
- The method is only a combination of existing robust GP and FITR without a new result.
