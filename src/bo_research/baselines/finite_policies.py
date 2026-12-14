"""Finite-arm baseline policies (ask/tell).  Public configuration only; no access to the environment.

* GPUCB  : GP-UCB (Srinivas et al. 2010), finite-D beta_t = 2 log(K t^2 pi^2/(6 delta)), noise variance known.
* GPTS   : GP Thompson sampling on the arm set (exact joint posterior sample).
* RGPPE  : Robust GP Phased Elimination (Bogunovic, Li, Krause, Scarlett 2022), ported from the pinned upstream
           implementation EZZERG/RCGP@68bd978 rcgp/algorithms/rgp_pe.py (practical form: constant width
           multiplier `beta`, corruption term b*C/sqrt(u_h), fixed `steps_per_epoch`, rare switching with
           log-det threshold log(eta), truncation psi, per-action averaging (Eq. 7)).  Deviation (documented):
           the kernel and noise are the known true ones instead of being re-fitted by marginal likelihood, so that
           every method in a comparison uses identical surrogate hyperparameters.  ORACLE-BUDGET: receives C.
"""
from __future__ import annotations

import math

import numpy as np

from ..core.finite_gp import ArmPosterior, beta_srinivas_finite


class FinitePolicy:
    name = "base"
    oracle_budget = False

    def __init__(self, K: np.ndarray, sigma: float, T: int, rng: np.random.Generator, delta: float = 0.1):
        self.Kmat, self.sigma, self.sigma2, self.T, self.rng, self.delta = K, float(sigma), float(sigma) ** 2, T, rng, delta
        self.nK = K.shape[0]
        self.failures = 0

    def action_distribution(self, t: int) -> np.ndarray:
        """Distribution of x_t given the history (no side effects).  Deterministic policies: point mass."""
        p = np.zeros(self.nK)
        p[self._argmax_acq(t)] = 1.0
        return p

    def diagnostics(self) -> dict:
        return {}


class GPUCB(FinitePolicy):
    """schedule="srinivas" (default) or "upstream" (official RCGP experiments: max(1.7 sqrt(2 log(t+1)), 1))."""
    name = "GP-UCB"

    def __init__(self, *a, schedule="srinivas", **k):
        super().__init__(*a, **k)
        self.post = ArmPosterior(self.Kmat)
        self.schedule = schedule
        if schedule == "upstream":
            self.name = "GP-UCB{upstream-sched}"

    def width(self, t):
        if self.schedule == "upstream":
            return max(1.7 * math.sqrt(2.0 * math.log(t + 1)), 1.0)
        return math.sqrt(beta_srinivas_finite(t, self.nK, self.delta))

    def acquisition(self, t):
        return self.post.mu + self.width(t) * self.post.sd()

    def _argmax_acq(self, t):
        return int(np.argmax(self.acquisition(t)))

    def bound(self, t):
        """(mean, half-width) of the confidence band this policy uses at round t (experimenter diagnostics)."""
        return self.post.mu, self.width(t) * self.post.sd()

    def select(self, t):
        return self._argmax_acq(t)

    def observe(self, i, y):
        self.post.add(i, y, self.sigma2)


class GPTS(FinitePolicy):
    name = "GP-TS"

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.post = ArmPosterior(self.Kmat)
        self.factor_events = []

    def action_distribution(self, t):
        return None  # not available in closed form (only used by the ADD adversary, which is not run vs TS)

    def select(self, t):
        s, info = self.post.sample(self.rng)
        if info["method"] != "chol" or info.get("jitter_rel", 0) > 0:
            self.factor_events.append((t, info))
        return int(np.argmax(s))

    def observe(self, i, y):
        self.post.add(i, y, self.sigma2)


class RGPPE(FinitePolicy):
    """Port of upstream RobustGPPhasedElimination.run() to the ask/tell interface (finite arms, known kernel)."""
    name = "RGP-PE"
    oracle_budget = True

    def __init__(self, K, sigma, T, rng, delta=0.1, C=0.0, eta=2.0, psi=0.5, beta=4.0, b=0.1, steps_per_epoch=10,
                 lambda_reg=1.0):
        super().__init__(K, sigma, T, rng, delta)
        self.C, self.eta, self.psi, self.beta, self.b, self.lh = float(C), eta, psi, beta, b, int(steps_per_epoch)
        self.lam = float(lambda_reg)  # upstream default 1.0: used in the switching log-det and epoch variance
        self.active = np.arange(self.nK)
        self.all_arms, self.all_y = [], []
        self._queue = []          # planned resampling pulls
        self._phase = "explore"
        self._start_epoch()

    # -- helpers on the known kernel ---------------------------------------------------------------------------
    def _post_from(self, arms, ys):
        p = ArmPosterior(self.Kmat, refresh=10**9)
        for i, y in zip(arms, ys):
            p.add(i, y, self.sigma2)
        return p

    def _logdet(self, arms):
        Kx = self.Kmat[np.ix_(arms, arms)] / self.lam
        return float(np.linalg.slogdet(np.eye(len(arms)) + Kx)[1])

    def _start_epoch(self):
        self._phase = "explore"
        self.S_h = {}
        self.ep_explore = []
        self.ld_switch = None
        self.explore_post = self._post_from(self.all_arms, self.all_y) if len(self.all_arms) >= 2 else None
        self.sigma_cache = None
        self.ep_resample_arms, self.ep_resample_y = [], []
        self.ep_explore_count = 0

    def _argmax_acq(self, t):
        return self._next_arm(peek=True)

    def _next_arm(self, peek=False):
        if len(self.active) == 1:
            return int(self.active[0])
        if self._phase == "explore":
            if self.sigma_cache is None:
                self.sigma_cache = (self.explore_post.sd()[self.active] if self.explore_post is not None
                                    else np.ones(len(self.active)))
            return int(self.active[int(np.argmax(self.sigma_cache))])
        if self._phase == "resample":
            return int(self._queue[0])
        return int(self._best_arm)

    def select(self, t):
        return self._next_arm()

    def observe(self, i, y):
        self.all_arms.append(i)
        self.all_y.append(y)
        if len(self.active) == 1 or self._phase == "exploit":
            return
        if self._phase == "explore":
            self.S_h[i] = self.S_h.get(i, 0) + 1
            self.ep_explore.append(i)
            self.ep_explore_count += 1
            if self.explore_post is not None and len(self.ep_explore) >= 2:
                ld = self._logdet(self.ep_explore)
                if self.ld_switch is None or ld > math.log(self.eta) + self.ld_switch:
                    self.ld_switch = ld
                    p = ArmPosterior(self.Kmat, refresh=10**9)
                    for a in self.ep_explore:
                        p.add(a, 0.0, self.lam)
                    self.sigma_cache = p.sd()[self.active]
            if self.ep_explore_count >= self.lh:
                self._queue = []
                for a, cnt in self.S_h.items():
                    u = math.ceil(self.lh * max(cnt / self.lh, self.psi))
                    self._queue += [a] * u
                self._phase = "resample"
            return
        # resample phase
        self._queue.pop(0)
        self.ep_resample_arms.append(i)
        self.ep_resample_y.append(y)
        if not self._queue:
            self._eliminate()
            self._start_epoch()

    def _eliminate(self):
        arms = np.array(self.ep_resample_arms)
        ys = np.array(self.ep_resample_y)
        uh = len(ys)
        w = self.beta + self.b * self.C / math.sqrt(max(uh, 1))
        uniq = np.unique(arms)
        avg = np.array([ys[arms == a].mean() for a in uniq])
        if len(arms) >= 2:
            pm = ArmPosterior(self.Kmat, refresh=10**9)
            for a, m in zip(uniq, avg):
                pm.add(int(a), float(m), self.sigma2)
            mu = pm.mu[self.active]
            sd = self._post_from(arms.tolist(), ys.tolist()).sd()[self.active]
            ucb, lcb = mu + w * sd, mu - w * sd
            keep = ucb >= lcb.max()
            if keep.any():
                self.active = self.active[keep]
        self.last_width = w

    def diagnostics(self):
        return {"n_active": int(len(self.active)), "phase": self._phase}
