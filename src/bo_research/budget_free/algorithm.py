"""Branch-A policies (finite arms).

FCRCGPUCB  : FC-RCGP-UCB (RCGP-UCB Alg. 1).  Tc_mode:
               "oracle" -> T_c given (ORACLE-BUDGET; theory configuration),
               "zero"   -> T_c = 0 in the multiplier (budget-free; zero-cost configuration, App. I remark),
               "plateau_count" -> plug-in T_c_hat(t-1) = #{i < t : obs i outside the P-IMQ plateau} (A.4 heuristic).
A2RCGPUCB  : A2-RCGP-UCB (RCGP-UCB Alg. 2), Tc_mode "oracle" or "zero".
ms_frcgp   : MS-FRCGP exactly as in A_BUDGET_FREE_RCGP.md §A.3 (layer budgets m_l = 2^l,
             sqrt(beta_{l,t}) = sqrt(beta'_t(delta_l)) + C_w,T sqrt(m_l), width multiplied by Psi(m_l) so that each
             layer's bound is the known-count RCGP bound with T_c := m_l), on the Fast-Slow Alg. 3 skeleton.
schedule="upstream": the multiplier used in the official experiments of the pinned implementation
(EZZERG/RCGP@68bd978, bo_framework/base/schedulers.py + experiments/synthetic/forrester_adversarial.py):
  TheoryGuidedScheduler  beta_t = max(1.7 sqrt(2 log(iteration + 2)), 1)   (iteration 0-indexed => log(t+1))
  RCGPScheduler          beta_t + 1.0 * sqrt(T_c_hat)  ("rcgp-theory"; upstream comment: sqrt(T_c) "too pessimistic")
  used as  mu + beta_t * sigma  (no Psi factor).  This is a PRACTICAL configuration without guarantees.
Recommendation (observed-data-selected): argmax of the posterior mean of the policy's surrogate.
"""
from __future__ import annotations

import math

import numpy as np

from ..baselines.finite_policies import FinitePolicy
from .layered import LayeredElimination
from .rcgp_layer import A2Model, FCModel
from .rcgp_theory_config import RCGPTheory


def upstream_beta(t, tc=0, scale=1.0):
    b = max(1.7 * math.sqrt(2.0 * math.log(t + 1)), 1.0)
    return b + (scale * math.sqrt(tc) if tc > 0 else 0.0)


class FCRCGPUCB(FinitePolicy):
    def __init__(self, K, sigma, T, rng, delta=0.1, theory: RCGPTheory | None = None, Tc=0, Tc_mode="oracle",
                 schedule="theory"):
        super().__init__(K, sigma, T, rng, delta)
        self.schedule = schedule
        self.th = theory or RCGPTheory(K.shape[0], float(np.max(np.diag(K))), sigma, T, delta)
        self.model = FCModel(K, self.sigma2, self.th.L_fc, self.th.c)
        self.Tc_mode, self.Tc = Tc_mode, int(Tc)
        self.oracle_budget = Tc_mode == "oracle" and Tc > 0
        self.name = {"oracle": f"FC-RCGP-UCB[Tc={Tc},ORACLE]", "zero": "FC-RCGP-UCB[Tc=0]",
                     "plateau_count": "FC-RCGP-UCB[plateau-count]"}[Tc_mode]
        if schedule == "upstream":
            self.name += "{upstream-sched}"

    def tc_now(self):
        if self.Tc_mode == "oracle":
            return self.Tc
        if self.Tc_mode == "zero":
            return 0
        return int(sum(self.model.flags))

    def acquisition(self, t):
        mu, hw = self.bound(t)
        return mu + hw

    def bound(self, t):
        p = self.model.post
        w = upstream_beta(t, self.tc_now()) if self.schedule == "upstream" else float(self.th.fc_width(t, self.tc_now()))
        return p.mu, w * p.sd()

    def _argmax_acq(self, t):
        return int(np.argmax(self.acquisition(t)))

    def select(self, t):
        self._t = t
        return self._argmax_acq(t)

    def observe(self, i, y):
        self.model.observe(i, y)

    def diagnostics(self):
        return {"Tc_used": self.tc_now(), "flag": self.model.flags[-1] if self.model.flags else None}


class A2RCGPUCB(FinitePolicy):
    def __init__(self, K, sigma, T, rng, delta=0.1, theory: RCGPTheory | None = None, Tc=0, Tc_mode="oracle"):
        super().__init__(K, sigma, T, rng, delta)
        self.th = theory or RCGPTheory(K.shape[0], float(np.max(np.diag(K))), sigma, T, delta)
        self.Tc = int(Tc) if Tc_mode == "oracle" else 0
        p = self.th.a2(self.Tc)
        self.model = A2Model(K, self.sigma2, p["L_A"], p["c_A"], p["L_R"], p["c_R"])
        self.oracle_budget = Tc_mode == "oracle" and Tc > 0
        self.name = f"A2-RCGP-UCB[Tc={Tc},ORACLE]" if self.oracle_budget else "A2-RCGP-UCB[Tc=0]"

    def acquisition(self, t):
        mu, hw = self.bound(t)
        return mu + hw

    def bound(self, t):
        p = self.model.post
        return p.mu, float(self.th.a2_width(t, self.Tc)) * p.sd()

    def _argmax_acq(self, t):
        return int(np.argmax(self.acquisition(t)))

    def select(self, t):
        return self._argmax_acq(t)

    def observe(self, i, y):
        self.model.observe(i, y)

    def diagnostics(self):
        return {"flag": self.model.flags[-1] if self.model.flags else None}


def n_layers(T):
    return int(math.ceil(math.log2(T)))


def ms_frcgp(K, sigma, T, rng, delta=0.1, alpha=2.0, set_update="intersect", keep_masks=False, schedule="theory"):
    """MS-FRCGP (spec §A.3).  delta_l = delta / L (union over layers); layer l uses T_c := m_l = 2^l.
    schedule="upstream" (EXPLORATORY, no guarantee): width_l(n) = upstream_beta(n+1, m_l)."""
    nL = n_layers(T)
    kappa = float(np.max(np.diag(K)))
    th = RCGPTheory(K.shape[0], kappa, sigma, T, delta / nL)
    models = [FCModel(K, sigma**2, th.L_fc, th.c) for _ in range(nL)]
    m = [2 ** (l + 1) for l in range(nL)]

    def width_fn(l, n):
        if schedule == "upstream":
            return upstream_beta(n + 1, m[l])
        return float(th.fc_width(n + 1, m[l]))

    pol = LayeredElimination(K, sigma, T, rng, delta, models, width_fn, alpha, set_update, keep_masks)
    pol.name = "MS-FRCGP" + ("" if set_update == "intersect" else "[literal-sets]") + (
        "{upstream-sched}" if schedule == "upstream" else "")
    pol.theory, pol.m = th, m
    return pol
