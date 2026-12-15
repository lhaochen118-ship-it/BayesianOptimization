# 02 — Formal Model and Replication-Dilution Lemma

## 1. Domain, kernel and objective

Start with finite domain \(\mathcal X=\{x_1,\ldots,x_K\}\). Let k be PSD with \(k(x,x)\le\kappa\). Assume \(f\in\mathcal H_k\), \(\|f\|_k\le B_k\), hence \(|f(x)|\le B_k\sqrt\kappa\). First theorem uses a known RKHS norm bound. If implementation instead uses a GP-prior assumption, state a separate theorem; do not mix assumptions.

Clean observation:
\[
y_t=f(x_t)+\epsilon_t,
\]
where \(\epsilon_t\) is conditionally \(\sigma\)-sub-Gaussian.

## 2. Primary adversary: FREQ, non-anticipating to fresh noise

\[
y_t=f(x_t)+\epsilon_t+c_t,\qquad
|\{t:c_t\ne0\}|\le C.
\]
At round t the adversary may know f, kernel/domain, past queries/rewards, current query x_t and its own random state. It must choose c_t before seeing fresh \(\epsilon_t\). Magnitude is arbitrary.

A stronger value-adaptive adversary that sees \(\epsilon_t\) is a separate stress test. Do not include it in the primary theorem unless separately proved.

## 3. Fixed-centre P-IMQ pseudo-likelihood

Use public centre g(x), initially g(x)=0, with known \(|f(x)-g(x)|\le B\). Choose plateau L so clean observations lie inside it on a high-probability event. For a finite-horizon sub-Gaussian union bound one possible choice is:
\[
L=B+\sigma\sqrt{2\log(T/\delta_0)}.
\]
The exact factor and probability split must be checked against the chosen noise-tail convention.

For \(r_i=y_i-g(x_i)\), define:
\[
e_i=(|r_i|-L)_+,\quad
v_i=\sigma^2(1+e_i^2/c^2),
\]
\[
\widetilde y_i=y_i+
\frac{2\sigma^2\operatorname{sign}(r_i)e_i}{c^2+e_i^2}.
\]
Then \(v_i\ge\sigma^2\). On the clean event, \(e_i=0\), so \(v_i=\sigma^2\) and \(\widetilde y_i=y_i\).

This is the convention used by `pimq_terms()` in `src/bo_research/core/finite_gp.py`. Cross-check signs/factors against pinned upstream RCGP before theorem code.

## 4. Deterministic P-IMQ influence constants

For a corrupted observation write \(\xi_i=\widetilde y_i-f(x_i)\). From \(|f-g|\le B\) and the P-IMQ correction:
\[
|\xi_i|\le L+B+e_i+\frac{\sigma^2}{c}.
\]

Define:
\[
A_1=\sup_{e\ge0}
\frac{L+B+e+\sigma^2/c}
{\sigma\sqrt{1+e^2/c^2}},
\quad
A_2=\sup_{e\ge0}
\frac{L+B+e+\sigma^2/c}
{\sigma^2(1+e^2/c^2)}.
\]
Both are finite for c,σ>0. Compute by deterministic one-dimensional maximization and independently verify with a dense log-grid. Do not tune c using observed corruption data.

Set:
\[
Z_{\rm rep}=\sqrt2\max\{A_1,\sigma A_2\}.
\]
This is a proposed sufficient envelope. Verify algebraically from exact P-IMQ and check units. If a different constant is needed, update the theorem statement before confirmation.

## 5. Precision aggregation

For one action x with n_x repetitions:
\[
S_x=\sum_{i:x_i=x}1/v_i,\quad
\bar v_x=S_x^{-1},\quad
\bar y_x=\bar v_x\sum_{i:x_i=x}\widetilde y_i/v_i.
\]
This is exact Gaussian pseudo-likelihood aggregation, not approximation. It is already implemented by per-arm precision statistics `a` and `b` in `ArmPosterior`.

Let \(\mathcal C_x\) be corrupted observations at x, \(C_x=|\mathcal C_x|\), and define:
\[
\bar c_x=\bar v_x\sum_{i\in\mathcal C_x}\xi_i/v_i.
\]

## 6. Replication-Dilution Lemma — new proof obligation

**Claim to prove.** For every x with n_x≥1 and every corruption pattern \(0\le C_x\le n_x\):
\[
\boxed{
\frac{|\bar c_x|}{\sqrt{\bar v_x}}
\le Z_{\rm rep}\frac{C_x}{\sqrt{n_x}}.
}
\]

### Proof skeleton

Write \(S_x=\sum_i v_i^{-1}\).

**Case I: \(C_x\le n_x/2\).** There are at least \(n_x/2\) clean observations. On the clean event each has \(v_i=\sigma^2\), hence:
\[
S_x\ge(n_x-C_x)/\sigma^2\ge n_x/(2\sigma^2).
\]
Using \(|\xi_i|/v_i\le A_2\):
\[
\frac{|\bar c_x|}{\sqrt{\bar v_x}}
=\frac{|\sum_{i\in\mathcal C_x}\xi_i/v_i|}{\sqrt{S_x}}
\le\sqrt2\sigma A_2\,\frac{C_x}{\sqrt{n_x}}.
\]

**Case II: \(C_x>n_x/2\).** Using \(|\xi_i|/\sqrt{v_i}\le A_1\):
\[
\sum_{i\in\mathcal C_x}\frac{|\xi_i|}{v_i}
\le A_1\sum_{i\in\mathcal C_x}\frac1{\sqrt{v_i}}
\le A_1\sqrt{C_x}
\sqrt{\sum_{i\in\mathcal C_x}\frac1{v_i}}
\le A_1\sqrt{C_xS_x}.
\]
Therefore:
\[
\frac{|\bar c_x|}{\sqrt{\bar v_x}}
\le A_1\sqrt{C_x}
\le\sqrt2 A_1\frac{C_x}{\sqrt{n_x}}.
\]
Combining gives the claimed \(Z_{\rm rep}\).

### Required checks
1. Clean event implies v_i=σ² for every uncorrupted observation.
2. Adversary cannot choose corruption indicator after seeing fresh noise in primary theorem.
3. Check C_x=0, C_x=n_x, n_x=1.
4. \(\bar c_x\) matches actual precision aggregation.
5. Hidden corruption labels appear only in proof/logger, never algorithm.

## 7. Epoch-level robust confidence target

For epoch h, let S_h be unique actions, n_{h,x} repeat count, C_{h,x} hidden corruption count. Define:
\[
d_{h,x}=\bar c_{h,x}/\sqrt{\bar v_{h,x}}.
\]
Then:
\[
\|d_h\|_2
\le Z_{\rm rep}\sqrt{\sum_{x\in S_h}C_{h,x}^2/n_{h,x}}
\le Z_{\rm rep}C_h/\sqrt{n_{\min,h}}.
\]

Target heteroscedastic kernel confidence:
\[
|\mu_h^R(x)-f(x)|
\le
\left[\beta_h+
Z_{\rm rep}\sqrt{\sum_{a\in S_h}C_{h,a}^2/n_{h,a}}
\right]\sigma_h^R(x)
\]
simultaneously over x,h with probability at least 1−δ.

\(\beta_h\) includes RKHS bias and valid time-uniform clean-noise term. Because robust variances v_i depend on observations on corrupted rounds, handle random corrupted weights explicitly. A valid proof route may form the martingale only from clean rounds (where v_i=σ²) and use PSD monotonicity for additional corrupted precision terms. This needs a complete filtration proof.

## 8. Information gain

Since v_i≥σ², each pseudo-observation contributes no more precision than a clean observation with variance σ². The effective aggregate variance satisfies:
\[
\bar v_x\ge\sigma^2/n_x.
\]
Use this to upper-bound the log determinant by standard information gain. Prove the exact inequality under repeated points and epoch design.

## 9. Scope restrictions

First theorem covers fixed-centre FC-RCGP only; finite domain first; non-anticipating FREQ adversary; known kernel/noise scale; known RKHS norm or separately declared finite-domain prior. Do not claim A2, value-adaptive adversary, unknown smoothness or arbitrary continuous domains without separate proofs.
