"""Exact theory configuration of FC-RCGP-UCB / A2-RCGP-UCB (Ezzerg, Bogunovic, Knoblauch, ICML 2026,
arXiv 2511.15315), finite domain = Assumption 1 Case 1 (f ~ GP(0,k) on finite X, Gaussian noise).

Transcribed definitions (paper section / line in the arXiv text):
* delta' = delta/3 for each of E_noise, E_conf, E_f                                   (App. D.2)
* N_T(delta')   = sigma sqrt(2 log(T/delta'))                                          (App. D.2, Case 1)
* beta'_t(delta') = 2 log(|X| t^2 pi^2 / (6 delta'))                                   (App. D.2, Case 1)
* E_f: sup|f| <= B.  For Case 1 the paper leaves B as an assumption (Assumption 3); we use the explicit
  union bound B = sqrt(2 kappa log(|X|/delta'))  (P(|Z|>u) <= exp(-u^2/2)).
* L_T = B + N_T(delta/3)              (Alg. 1 line 3: "sqrt(B_f kappa)" is the high-probability bound on |f|)
* C_1 = sup_{x,y} |w(x,y)(y - m_w(x,y) - mu_uc(x))|                                    (App. G definition)
  evaluated EXACTLY (1-D supremum) for the P-IMQ with W = sigma/sqrt(2), plateau L, shape c and centre
  deviation sup|g - mu_uc| <= D.  The paper's Lemma 14 upper bound W(sqrt(L^2+c^2) + D + 4 sigma^2/(3 sqrt3 c))
  is also reported for comparison (it is never smaller).
* D for the fixed centre g = 0: |mu_uc| <= sqrt(beta'_T) sigma_uc + |f| <= sqrt(kappa beta'_T) + B  (Lemma 1)
* C_w = sqrt(2) C_1 / sigma^2                                                           (Lemma 3)
* sqrt(beta_t) = sqrt(beta'_t(delta/3)) + C_w sqrt(T_c);  acquisition  mu^R + sqrt(beta_t) Psi(T_c) sigma^R
* A2: L_A = L_T, C_w,A as FC;  beta_A,T = (sqrt(beta'_T) + C_w,A sqrt(T_c))^2;
      L_R = sqrt(beta_A,T kappa) Psi(T_c) + N_T(delta/3)                                   (Alg. 2 line 5)
      centre deviation of M_R: sup|mu_A - mu_uc| <= C_w,A sqrt(T_c) sqrt(kappa)          (Lemma 12, item 2)
      C_w,R from L_R and that deviation; sqrt(beta_R,t) = sqrt(beta'_t) + C_w,R sqrt(T_c)
* The shape parameter c is not fixed by the theory; we choose it deterministically from public constants by
  minimising the exact C_1 over a log grid (documented design choice; no data dependence).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import minimize_scalar

from ..core.finite_gp import gp_sup_bound, psi_factor


def c1_exact(L: float, c: float, sigma2: float, D: float) -> float:
    """sup_y [ w(y) |y - g - m_w(y)| + w(y) D ]  (worst-case sign of the centre deviation), P-IMQ."""
    W = math.sqrt(sigma2 / 2.0)

    def val(e):
        e = np.asarray(e, float)
        return W / np.sqrt(1.0 + (e / c) ** 2) * (L + e + 2.0 * sigma2 * e / (c * c + e * e) + D)

    scale = max(c, L, 1.0)
    grid = np.concatenate([[0.0], np.geomspace(1e-9 * scale, 1e9 * scale, 40001)])
    v = val(grid)
    i = int(np.argmax(v))
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
    best = float(v[i])
    if hi > lo:
        r = minimize_scalar(lambda e: -float(val(e)), bounds=(lo, hi), method="bounded", options={"xatol": 1e-12})
        best = max(best, -float(r.fun))
    return best


def c1_lemma14(L, c, sigma2, D):
    W = math.sqrt(sigma2 / 2.0)
    return W * (math.sqrt(L * L + c * c) + D + 4.0 * sigma2 / (3.0 * math.sqrt(3.0) * c))


def best_c(L, sigma2, D, sigma):
    cs = np.geomspace(1e-2 * sigma, 1e2 * max(sigma, L), 161)
    vals = [c1_exact(L, c, sigma2, D) for c in cs]
    return float(cs[int(np.argmin(vals))])


@dataclass
class RCGPTheory:
    K: int
    kappa: float
    sigma: float
    T: int
    delta: float = 0.1
    c: float | None = None
    _cache: dict = field(default_factory=dict, repr=False)

    def __post_init__(self):
        s2 = self.sigma**2
        self.sigma2 = s2
        d3 = self.delta / 3.0
        self.N = self.sigma * math.sqrt(2.0 * math.log(self.T / d3))
        self.B = gp_sup_bound(self.kappa, self.K, d3)
        self.betaT = self.beta_prime(self.T)
        self.M = math.sqrt(self.kappa * self.betaT) + self.B
        self.L_fc = self.B + self.N
        if self.c is None:
            self.c = best_c(self.L_fc, s2, self.M, self.sigma)
        self.C1_fc = c1_exact(self.L_fc, self.c, s2, self.M)
        self.C1_fc_lemma14 = c1_lemma14(self.L_fc, self.c, s2, self.M)
        self.Cw_fc = math.sqrt(2.0) * self.C1_fc / s2

    # ---- FC ---------------------------------------------------------------------------------------------------
    def beta_prime(self, t):
        return 2.0 * np.log(self.K * np.asarray(t, float) ** 2 * math.pi**2 / (6.0 * self.delta / 3.0))

    def psi(self, Tc):
        return psi_factor(Tc, self.kappa, self.sigma2)

    def fc_sqrt_beta(self, t, Tc):
        return np.sqrt(self.beta_prime(t)) + self.Cw_fc * np.sqrt(Tc)

    def fc_width(self, t, Tc):
        """Half-width multiplier of sigma^R in the FC acquisition: sqrt(beta_t) Psi(T_c)."""
        return self.fc_sqrt_beta(t, Tc) * self.psi(Tc)

    # ---- A2 ---------------------------------------------------------------------------------------------------
    def a2(self, Tc):
        if Tc in self._cache:
            return self._cache[Tc]
        s2 = self.sigma2
        beta_AT = (math.sqrt(self.betaT) + self.Cw_fc * math.sqrt(Tc)) ** 2
        L_R = math.sqrt(beta_AT * self.kappa) * float(self.psi(Tc)) + self.N
        D_R = self.Cw_fc * math.sqrt(Tc) * math.sqrt(self.kappa)
        c_R = best_c(L_R, s2, D_R, self.sigma)
        C1_R = c1_exact(L_R, c_R, s2, D_R)
        out = {"beta_AT": beta_AT, "L_A": self.L_fc, "c_A": self.c, "L_R": L_R, "D_R": D_R, "c_R": c_R,
               "C1_R": C1_R, "Cw_R": math.sqrt(2.0) * C1_R / s2}
        self._cache[Tc] = out
        return out

    def a2_width(self, t, Tc):
        p = self.a2(Tc)
        return (np.sqrt(self.beta_prime(t)) + p["Cw_R"] * math.sqrt(Tc)) * self.psi(Tc)

    def summary(self):
        return {"K": self.K, "kappa": self.kappa, "sigma": self.sigma, "T": self.T, "delta": self.delta,
                "N_T": self.N, "B": self.B, "beta_prime_T": float(self.betaT), "M_bound_mu_uc": self.M,
                "L_T": self.L_fc, "c": self.c, "C1_exact": self.C1_fc, "C1_lemma14": self.C1_fc_lemma14,
                "C_w": self.Cw_fc,
                "fc_width_T_by_Tc": {int(tc): float(self.fc_width(self.T, tc)) for tc in (0, 1, 2, 4, 8, 16)}}
