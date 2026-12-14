"""RCGP surrogate models on a finite arm set (exact, see core/finite_gp.py).

FCModel : fixed centre g (default 0), fixed plateau L  -> weights of past points never change -> exact rank-1.
A2Model : anchor FCModel (g=0, L_A) + adaptive model M_R whose centre for EVERY training point is the lagged
          anchor mean mu_A,t-1 (as upstream A2RCGP: inner model on D_{t-1}, outer on D_t); M_R is rebuilt
          exactly at each step from per-observation pseudo-likelihood terms aggregated per arm.
Both expose .post (ArmPosterior), .flags (outside-plateau flag of each observation, in arrival order).
"""
from __future__ import annotations

import numpy as np

from ..core.finite_gp import ArmPosterior, pimq_terms


class FCModel:
    def __init__(self, K, sigma2, L, c, center=None):
        self.post = ArmPosterior(K)
        self.sigma2, self.L, self.c = sigma2, float(L), float(c)
        self.center = np.zeros(K.shape[0]) if center is None else np.asarray(center, float)
        self.flags, self.weights = [], []

    def observe(self, i, y):
        yt, v, inside, w = pimq_terms(y, self.center[i], self.L, self.c, self.sigma2)
        self.post.add(i, float(yt), float(v))
        self.flags.append(not bool(inside))
        self.weights.append(float(w))


class GPModel:
    """Standard GP with known noise variance `noise` (FS uses lambda=1)."""

    def __init__(self, K, noise):
        self.post = ArmPosterior(K)
        self.noise = float(noise)
        self.flags = []

    def observe(self, i, y):
        self.post.add(i, float(y), self.noise)


class A2Model:
    def __init__(self, K, sigma2, L_A, c_A, L_R, c_R):
        self.nK = K.shape[0]
        self.anchor = FCModel(K, sigma2, L_A, c_A)
        self.post = ArmPosterior(K)          # adaptive model M_R
        self.sigma2, self.L_R, self.c_R = sigma2, float(L_R), float(c_R)
        self.arms, self.ys = [], []
        self.flags = []                      # M_R flags of each point at the time it arrived
        self.last_center = np.zeros(self.nK)

    def observe(self, i, y):
        center = self.anchor.post.mu.copy()  # mu_A,t-1 (anchor before including obs t)
        self.anchor.observe(i, y)
        self.arms.append(i)
        self.ys.append(y)
        arms = np.asarray(self.arms)
        yt, v, inside, _ = pimq_terms(np.asarray(self.ys), center[arms], self.L_R, self.c_R, self.sigma2)
        a = np.bincount(arms, weights=1.0 / v, minlength=self.nK)
        b = np.bincount(arms, weights=yt / v, minlength=self.nK)
        self.post.set_stats(a, b, nobs=len(self.arms))
        self.flags.append(not bool(inside[-1]))
        self.current_flags = ~inside
        self.last_center = center
