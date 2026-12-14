"""Exact GP / RCGP posteriors on a FINITE arm set (float64, numpy/scipy), shared by branches A, B and C.

Design (all Established linear algebra, no approximation):
* A posterior over K arms is represented by its mean vector mu (K,) and covariance S (K, K).
* Observations enter as Gaussian pseudo-likelihood terms (target ytilde_i, variance v_i).  For a standard GP,
  ytilde_i = y_i and v_i = sigma^2.  For RCGP with P-IMQ weights (Altamirano et al. 2024; Ezzerg et al. 2026),
  the posterior (Eqs. (2)-(3) of RCGP-UCB) equals a heteroscedastic GP posterior with
      v_i      = sigma^4 / (2 w_i^2)           (= sigma^2 J_w,ii)
      ytilde_i = y_i - m_w,i,   m_w = sigma^2 d/dy log w^2(y)   (prior mean 0)
  so the same machinery is exact for RCGP whenever the weights of past points are fixed (fixed centre).
* Repeated pulls of one arm are aggregated exactly: precision a_k = sum_i 1/v_i, b_k = sum_i ytilde_i / v_i;
  the posterior equals the GP posterior with one observation ybar_k = b_k/a_k of variance 1/a_k per visited arm.
* `add` performs the exact rank-1 conditioning update (O(K^2)); `recompute` rebuilds (mu, S) from (a, b) with a
  Cholesky solve on the visited arms (O(|S|^3 + K|S|^2)).  Periodic recompute bounds round-off drift; a unit test
  checks rank-1 == recompute to 1e-9.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.linalg import LinAlgError, cholesky, eigh, solve_triangular

# --------------------------------------------------------------------------------------------------------------
# kernels
# --------------------------------------------------------------------------------------------------------------


def sqdist(X1: np.ndarray, X2: np.ndarray) -> np.ndarray:
    d2 = (X1 * X1).sum(1)[:, None] + (X2 * X2).sum(1)[None, :] - 2.0 * X1 @ X2.T
    return np.maximum(d2, 0.0)


def kernel(X1, X2, kind: str = "rbf", lengthscale: float = 0.2, variance: float = 1.0) -> np.ndarray:
    r2 = sqdist(np.asarray(X1, float) / lengthscale, np.asarray(X2, float) / lengthscale)
    if kind == "rbf":
        return variance * np.exp(-0.5 * r2)
    r = np.sqrt(r2)
    if kind == "matern52":
        s = math.sqrt(5.0) * r
        return variance * (1.0 + s + s * s / 3.0) * np.exp(-s)
    if kind == "matern32":
        s = math.sqrt(3.0) * r
        return variance * (1.0 + s) * np.exp(-s)
    if kind == "matern12":
        return variance * np.exp(-r)
    raise ValueError(kind)


def make_arms(d: int, K: int, rng: np.random.Generator | None = None) -> np.ndarray:
    """d=1: uniform grid on [0,1]; d>=2: square grid if K is a perfect d-th power, else uniform random points."""
    if d == 1:
        return np.linspace(0.0, 1.0, K)[:, None]
    m = round(K ** (1.0 / d))
    if m**d == K:
        g = np.linspace(0.0, 1.0, m)
        return np.stack(np.meshgrid(*([g] * d), indexing="ij"), -1).reshape(-1, d)
    if rng is None:
        raise ValueError("random arm layout needs an rng")
    return rng.random((K, d))


# --------------------------------------------------------------------------------------------------------------
# sampling / factorisation helpers with logged fallbacks
# --------------------------------------------------------------------------------------------------------------

JITTERS = (0.0, 1e-12, 1e-10, 1e-8, 1e-6)


def psd_factor(S: np.ndarray):
    """Return (F, info) with F F^T = S (+ logged jitter).  Cholesky first; eigh (clipped) as logged fallback."""
    S = 0.5 * (S + S.T)
    scale = max(float(np.mean(np.diag(S))), 1e-300)
    n = S.shape[0]
    for j in JITTERS:
        try:
            F = cholesky(S + (j * scale) * np.eye(n), lower=True, check_finite=False)
            return F, {"method": "chol", "jitter_rel": j}
        except LinAlgError:
            continue
    w, V = eigh(S, check_finite=False)
    neg = float(w.min())
    return V * np.sqrt(np.clip(w, 0.0, None)), {"method": "eigh", "min_eig": neg}


def sample_mvn(mu: np.ndarray, S: np.ndarray, rng: np.random.Generator, n: int = 1):
    F, info = psd_factor(S)
    z = rng.standard_normal((F.shape[1], n))
    out = mu[:, None] + F @ z
    return (out[:, 0] if n == 1 else out), info


# --------------------------------------------------------------------------------------------------------------
# exact arm posterior
# --------------------------------------------------------------------------------------------------------------


class ArmPosterior:
    """Exact Gaussian posterior over K arms with per-observation pseudo-likelihood (ytilde, v)."""

    def __init__(self, K: np.ndarray, refresh: int = 64):
        self.K = np.asarray(K, float)
        self.n = self.K.shape[0]
        self.refresh = int(refresh)
        self.reset()

    def reset(self):
        self.mu = np.zeros(self.n)
        self.S = self.K.copy()
        self.a = np.zeros(self.n)
        self.b = np.zeros(self.n)
        self.nobs = 0
        self._since = 0
        self.neg_var_events = 0

    def copy(self) -> "ArmPosterior":
        c = ArmPosterior.__new__(ArmPosterior)
        c.K, c.n, c.refresh = self.K, self.n, self.refresh
        c.mu, c.S, c.a, c.b = self.mu.copy(), self.S.copy(), self.a.copy(), self.b.copy()
        c.nobs, c._since, c.neg_var_events = self.nobs, self._since, self.neg_var_events
        return c

    # -- updates ---------------------------------------------------------------------------------------------
    def add(self, i: int, ytilde: float, v: float):
        """Condition on one pseudo-observation ytilde ~ N(f_i, v) (exact rank-1 update)."""
        self.a[i] += 1.0 / v
        self.b[i] += ytilde / v
        self.nobs += 1
        k = self.S[:, i].copy()
        s = k[i] + v
        self.mu += k * ((ytilde - self.mu[i]) / s)
        self.S -= np.outer(k, k / s)
        self._since += 1
        if self._since >= self.refresh:
            self.recompute()

    def set_stats(self, a: np.ndarray, b: np.ndarray, nobs: int | None = None):
        self.a, self.b = np.asarray(a, float).copy(), np.asarray(b, float).copy()
        if nobs is not None:
            self.nobs = int(nobs)
        self.recompute()

    def recompute(self):
        self._since = 0
        idx = np.flatnonzero(self.a > 0)
        if idx.size == 0:
            self.mu = np.zeros(self.n)
            self.S = self.K.copy()
            return
        D = 1.0 / self.a[idx]
        ybar = self.b[idx] * D
        A = self.K[np.ix_(idx, idx)] + np.diag(D)
        L = cholesky(A, lower=True, check_finite=False)  # A is SPD (D > 0): no jitter needed
        W = solve_triangular(L, self.K[idx, :], lower=True, check_finite=False)  # |S| x K
        z = solve_triangular(L, ybar, lower=True, check_finite=False)
        self.mu = W.T @ z
        self.S = self.K - W.T @ W

    # -- queries ---------------------------------------------------------------------------------------------
    def var(self) -> np.ndarray:
        d = np.diag(self.S).copy()
        if d.min() < 0.0:
            if d.min() < -1e-10:
                self.neg_var_events += 1
            np.clip(d, 0.0, None, out=d)
        return d

    def sd(self) -> np.ndarray:
        return np.sqrt(self.var())

    def sample(self, rng: np.random.Generator):
        return sample_mvn(self.mu, self.S, rng)


# --------------------------------------------------------------------------------------------------------------
# P-IMQ weighting (RCGP-UCB Definition 2) -> pseudo-likelihood terms
# --------------------------------------------------------------------------------------------------------------


def pimq_terms(y, g, L, c, sigma2):
    """Exact RCGP pseudo-likelihood terms for the P-IMQ weight with W = sigma/sqrt(2).

    w(y) = W (1 + e^2/c^2)^{-1/2},  e = max(|y-g| - L, 0)
    v    = sigma^4/(2 w^2) = sigma^2 (1 + e^2/c^2)
    m_w  = sigma^2 d/dy log w^2 = -2 sigma^2 sign(y-g) e / (c^2 + e^2)
    ytilde = y - m_w
    Returns (ytilde, v, inside_plateau, w).
    """
    y = np.asarray(y, float)
    r = y - g
    e = np.maximum(np.abs(r) - L, 0.0)
    v = sigma2 * (1.0 + (e / c) ** 2)
    yt = y + 2.0 * sigma2 * np.sign(r) * e / (c * c + e * e)
    w = math.sqrt(sigma2 / 2.0) / np.sqrt(1.0 + (e / c) ** 2)
    return yt, v, e == 0.0, w


# --------------------------------------------------------------------------------------------------------------
# constants
# --------------------------------------------------------------------------------------------------------------


def beta_srinivas_finite(t, K: int, delta: float):
    """GP-UCB Theorem 1 (Srinivas et al. 2010), finite D: beta_t = 2 log(|D| t^2 pi^2 / (6 delta))."""
    t = np.asarray(t, float)
    return 2.0 * np.log(K * t * t * math.pi**2 / (6.0 * delta))


def psi_factor(Tc, kappa: float, sigma2: float):
    """RCGP-UCB Psi(T_c) = sqrt(1 + (T_c kappa/sigma^2)(1 + T_c kappa/sigma^2))."""
    u = np.asarray(Tc, float) * kappa / sigma2
    return np.sqrt(1.0 + u * (1.0 + u))


def gamma_greedy_upper(K: np.ndarray, T: int, lam: float) -> np.ndarray:
    """Upper bound on the maximum information gain gamma_t = max_{|A|=t} 0.5 log det(I + K_A/lam), t=0..T.

    Information gain of a multiset is monotone submodular (mutual information with independent noise), so the
    greedy value g_t satisfies g_t >= (1-1/e) gamma_t (Nemhauser et al. 1978); returns g_t / (1 - 1/e).
    """
    post = ArmPosterior(K, refresh=10**9)
    g = np.zeros(T + 1)
    for t in range(1, T + 1):
        v = post.var()
        i = int(np.argmax(v))
        g[t] = g[t - 1] + 0.5 * math.log1p(v[i] / lam)
        post.add(i, 0.0, lam)
    return g / (1.0 - math.exp(-1.0))


def gp_sup_bound(kappa: float, K: int, delta: float) -> float:
    """B with P(max_k |f_k| > B) <= delta for f ~ GP(0,k) on K arms, Var f_k <= kappa: union bound and
    P(|Z| > u) <= exp(-u^2/2):  B = sqrt(2 kappa log(K/delta))."""
    return math.sqrt(2.0 * kappa * math.log(K / delta))
