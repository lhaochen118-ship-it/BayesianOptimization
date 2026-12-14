"""Fast-Slow GP-UCB family (Bogunovic, Krause, Scarlett, AISTATS 2020) on finite arms, published configuration
alpha = 2, lambda = 1 (Theorems 9-10).  Frequentist RKHS setting: ||f||_k <= B, |f| <= B0, |c_t(x)| <= B0.

Posterior (FS Eqs. (4)-(5), (9)): mu~_t(x) = k_t(x)^T (K_t + lambda I)^{-1} y~_t,
                                   sigma_t^2(x) = k(x,x) - k_t(x)^T (K_t + lambda I)^{-1} k_t(x)
gamma_t (FS Eq. (6)) = max 0.5 ln det(I + lambda^{-1} K_t); we use the greedy upper bound (core.finite_gp).
* FSAlg1     : GP-UCB with beta^(A1)_t = B + sigma lambda^{-1/2} sqrt(2(gamma_{t-1} + ln(1/delta))) + lambda^{-1/2} C
               (Lemma 1 + Lemma 3).  Needs C -> ORACLE-BUDGET.
* fs_alg3    : unknown-C Algorithm 3 with Theorem 10 (Eq. 35):
               beta^(l)_{t_l} = B + sigma lambda^{-1/2} sqrt(2(gamma_{t_l-1} + ln(4(1+log2 T)/delta)))
                                + lambda^{-1/2} (3 + B0 ln(4(1+log2 T)/delta)).
               (Eq. (35) in the PMLR text prints without the lambda factors; with the published lambda = 1 they are 1.)
"""
from __future__ import annotations

import math

import numpy as np

from ..baselines.finite_policies import FinitePolicy
from ..core.finite_gp import ArmPosterior, gamma_greedy_upper
from .layered import LayeredElimination
from .rcgp_layer import GPModel


class FSAlg1(FinitePolicy):
    def __init__(self, K, sigma, T, rng, delta=0.1, B=1.0, C=0.0, lam=1.0, gamma=None):
        super().__init__(K, sigma, T, rng, delta)
        self.B, self.C, self.lam = float(B), float(C), float(lam)
        self.gamma = gamma if gamma is not None else gamma_greedy_upper(K, T, lam)
        self.post = ArmPosterior(K)
        self.oracle_budget = C > 0
        self.name = f"FS-Alg1[C={C:g},ORACLE]" if C > 0 else "GP-UCB[FS-beta,C=0]"

    def beta(self, t):
        g = self.gamma[min(t - 1, len(self.gamma) - 1)]
        return (self.B + self.sigma / math.sqrt(self.lam) * math.sqrt(2.0 * (g + math.log(1.0 / self.delta)))
                + self.C / math.sqrt(self.lam))

    def bound(self, t):
        return self.post.mu, self.beta(t) * self.post.sd()

    def _argmax_acq(self, t):
        mu, hw = self.bound(t)
        return int(np.argmax(mu + hw))

    def select(self, t):
        return self._argmax_acq(t)

    def observe(self, i, y):
        self.post.add(i, y, self.lam)


def fs_alg3(K, sigma, T, rng, delta=0.1, B=1.0, B0=1.0, lam=1.0, alpha=2.0, gamma=None, set_update="intersect",
            keep_masks=False):
    nL = int(math.ceil(math.log2(T)))
    gamma = gamma if gamma is not None else gamma_greedy_upper(K, T, lam)
    lg = math.log(4.0 * (1.0 + math.log2(T)) / delta)

    def width_fn(l, n):
        g = gamma[min(n, len(gamma) - 1)]        # beta_{t_l + 1} uses gamma_{t_l}
        return B + sigma / math.sqrt(lam) * math.sqrt(2.0 * (g + lg)) + (3.0 + B0 * lg) / math.sqrt(lam)

    models = [GPModel(K, lam) for _ in range(nL)]
    pol = LayeredElimination(K, sigma, T, rng, delta, models, width_fn, alpha, set_update, keep_masks)
    pol.name = "FS-Alg3" + ("" if set_update == "intersect" else "[literal-sets]")
    return pol
