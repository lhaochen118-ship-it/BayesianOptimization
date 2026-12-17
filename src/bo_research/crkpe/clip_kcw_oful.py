"""Clipped kernelization of CW-OFUL (known public count cap), fixed horizon.
Reference: He et al., Nearly Optimal Algorithms for Linear Contextual Bandits
with Adversarial Corruptions, NeurIPS 2022, Algorithm 1.
"""
from math import isfinite, log, sqrt
import numpy as np
from .prototype import factor_kernel


class ClipKCWOFUL:
    label = "Clip-K-CW-OFUL"

    def __init__(self, Kmat, sigma, T, *, B=1.5, C_cap=0, delta=.1):
        F = factor_kernel(Kmat)
        if int(T) != T or T < 1 or int(C_cap) != C_cap or C_cap < 0:
            raise ValueError("horizon and public corruption cap must be integers")
        if not all(isfinite(float(x)) for x in (B, sigma, delta)):
            raise ValueError("non-finite public parameter")
        if B < 0 or sigma < 0 or not 0 < delta < 1:
            raise ValueError("invalid public parameter")
        self.F = F
        self.B, self.delta, self.sigma = float(B), float(delta), float(sigma)
        self.T, self.C_cap = int(T), int(C_cap)
        self.K = F.shape[0]
        r = F.shape[1]
        ev = np.linalg.eigvalsh(F.T @ F)
        g1 = float(np.log1p(self.T * np.maximum(0.,ev)).sum())
        g2 = r * np.log1p(self.T / r) if r else 0.
        self.Gamma = min(g1, g2, self.T * np.log(2.)) / 2.
        self.L = B + sigma * sqrt(2. * log(4. * T / delta))
        self.b = B + sigma * sqrt(2. * (log(2. / delta) + self.Gamma))
        self.alpha = min(1., self.b / (2. * self.L * self.C_cap)) if self.C_cap and self.L else 1.
        self.beta = self.b + 2. * self.L * self.alpha * self.C_cap
        self.cov = F @ F.T
        self.mu = np.zeros(self.K)
        self.n_weight = np.zeros(self.K)
        self.y_weight = np.zeros(self.K)
        self._pending = None
        self._t = 0
        self.failures = 0

    def select(self, t=None):
        if self._pending is not None or self._t >= self.T or (t is not None and t != self._t + 1):
            raise ValueError("round index or pending action invalid")
        sd = np.sqrt(np.maximum(0., np.diag(self.cov)))
        arm = int(np.argmax(self.mu + self.beta * sd))
        w = min(1., self.alpha / sd[arm]) if sd[arm] > 0. else 1.
        self._pending = arm, w
        return arm

    ask = select

    def observe(self, arm, y):
        if self._pending is None or int(arm) != self._pending[0]:
            raise ValueError("arm does not match pending select")
        arm, w = self._pending
        self._pending = None
        self._t += 1
        if np.isnan(y):
            self.failures += 1
            return
        z = np.clip(float(y), -self.L, self.L)
        self.n_weight[arm] += w
        self.y_weight[arm] += w * z
        col = self.cov[:,arm].copy()
        rate = w / (1. + w * max(0., float(col[arm])))
        self.mu += (rate * (z - self.mu[arm])) * col
        self.cov -= rate * np.outer(col, col)
        if self._t % 2048 == 0:
            V = np.eye(self.F.shape[1]) + self.F.T @ (self.n_weight[:, None] * self.F)
            inv_F = np.linalg.solve(V,self.F.T)
            self.cov = self.F @ inv_F
            self.cov = (self.cov + self.cov.T) / 2.
            self.mu = inv_F.T @ (self.F.T @ self.y_weight)

    tell = observe

    def recommend(self):
        return int(np.argmax(self.mu))

