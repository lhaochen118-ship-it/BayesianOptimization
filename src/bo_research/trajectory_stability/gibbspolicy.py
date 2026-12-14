"""Gibbsized robust UCB (branch C, §C.4) on finite arms.

pi_t(x | H) = (1 - eps) softmax(eta a_t(x)) + eps / |X|,  a_t = mu^R_{t-1} + sqrt(beta_t) sigma^R_{t-1}
Surrogate: FC-RCGP (fixed centre 0, theory plateau L_T and c of RCGPTheory) or vanilla GP ("robust=False").
sqrt(beta_t) = sqrt(beta'_t(delta/3)) (T_c := 0; budget-free).  Sampling by inverse CDF of ONE policy-stream
uniform per round, so paired (clean vs corrupted) runs share policy randomness exactly (common random numbers).
"""
from __future__ import annotations

import numpy as np

from ..baselines.finite_policies import FinitePolicy
from ..budget_free.rcgp_layer import FCModel, GPModel
from ..budget_free.rcgp_theory_config import RCGPTheory
from .softmax_sensitivity import gibbs


class GibbsUCB(FinitePolicy):
    def __init__(self, K, sigma, T, rng, delta=0.1, eta=1.0, eps=0.0, robust=True, theory: RCGPTheory | None = None,
                 sqrt_beta_fn=None):
        super().__init__(K, sigma, T, rng, delta)
        self.th = theory or RCGPTheory(K.shape[0], float(np.max(np.diag(K))), sigma, T, delta)
        self.model = FCModel(K, self.sigma2, self.th.L_fc, self.th.c) if robust else GPModel(K, self.sigma2)
        self.eta, self.eps, self.robust = float(eta), float(eps), robust
        self.sqrt_beta_fn = sqrt_beta_fn or (lambda t: float(np.sqrt(self.th.beta_prime(t))))
        self.name = f"Gibbs-{'RCGP' if robust else 'GP'}(eta={eta:g},eps={eps:g})"

    def acquisition(self, t):
        p = self.model.post
        return p.mu + self.sqrt_beta_fn(t) * p.sd()

    def action_distribution(self, t):
        return gibbs(self.acquisition(t), self.eta, self.eps)

    def select(self, t):
        pi = self.action_distribution(t)
        u = self.rng.random()
        return int(min(np.searchsorted(np.cumsum(pi), u * pi.sum(), side="right"), self.nK - 1))

    def observe(self, i, y):
        self.model.observe(i, y)


class RobustUCB(FinitePolicy):
    """Deterministic argmax version (eta -> inf) with the same surrogate and beta: RCGP-UCB[T_c=0] or GP-UCB."""

    def __init__(self, K, sigma, T, rng, delta=0.1, robust=True, theory: RCGPTheory | None = None):
        super().__init__(K, sigma, T, rng, delta)
        self.th = theory or RCGPTheory(K.shape[0], float(np.max(np.diag(K))), sigma, T, delta)
        self.model = FCModel(K, self.sigma2, self.th.L_fc, self.th.c) if robust else GPModel(K, self.sigma2)
        self.robust = robust
        self.name = "RCGP-UCB[Tc=0]" if robust else "GP-UCB[beta'(d/3)]"

    def acquisition(self, t):
        p = self.model.post
        return p.mu + float(np.sqrt(self.th.beta_prime(t))) * p.sd()

    def _argmax_acq(self, t):
        return int(np.argmax(self.acquisition(t)))

    def select(self, t):
        return self._argmax_acq(t)

    def observe(self, i, y):
        self.model.observe(i, y)
