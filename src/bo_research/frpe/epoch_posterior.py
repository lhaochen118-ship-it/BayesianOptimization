"""Epoch-local fixed-centre RCGP posterior from precision-aggregated pseudo-observations (exact)."""
from __future__ import annotations

import math

import numpy as np

from ..core.finite_gp import ArmPosterior, pimq_terms


class EpochPosterior:
    def __init__(self, Kmat, sigma2, L, c, center=None):
        self.K, self.s2, self.L, self.c = Kmat, sigma2, float(L), float(c)
        n = Kmat.shape[0]
        self.g = np.zeros(n) if center is None else np.asarray(center, float)
        self.a, self.b, self.cnt = np.zeros(n), np.zeros(n), np.zeros(n, int)
        self.flags, self.v_log = [], []

    def add(self, arm, y):
        yt, v, inside, _ = pimq_terms(y, self.g[arm], self.L, self.c, self.s2)
        v = float(v)
        assert v >= self.s2 * (1 - 1e-15) and math.isfinite(v) and math.isfinite(float(yt)), "invalid pseudo-obs"
        self.a[arm] += 1.0 / v
        self.b[arm] += float(yt) / v
        self.cnt[arm] += 1
        self.flags.append(not bool(inside))
        self.v_log.append(v)

    def posterior(self):
        p = ArmPosterior(self.K, refresh=10**9)
        p.set_stats(self.a, self.b, int(self.cnt.sum()))
        return p
