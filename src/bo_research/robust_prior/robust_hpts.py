"""Prior-selection GP-TS policies on finite arms (branch B).

HPTS (generic hyperprior TS; one class covers HP-GP-TS, DPD/log/clipped weighting, GP or RCGP surrogates):
  p_t ~ w_t;  f_t ~ posterior of surrogate p_t;  x_t = argmax f_t
  BEFORE updating: q_{p,t} = N(mu_p(x_t), var_p(x_t) + sigma^2) for EVERY p (same x_t)
  observe y_t;  s_p = score(q_p, y_t);  update every surrogate with (x_t, y_t);  w <- w exp(eta s) / Z
  * HP-GP-TS (Sandberg & Haghir Chehreghani 2026, Alg. 2) = HPTS(score="log", eta=1, surrogate="gp"):
    w_{t+1}(p) ∝ N(y_t; mu_{t,p}(x_t), sigma^2_{t,p}(x_t) + sigma^2) w_t(p).
  * DPD-HP-RCGP-TS (spec B1) = HPTS(score="dpd", surrogate="rcgp").  Ablations: surrogate="gp" (B8), score in
    {log, clipped_log, dpd} (B7).
  RCGP surrogate per prior: FC-RCGP (fixed centre 0), plateau L_p = B_p + N_T with B_p = sqrt(2 kappa_p log(3K/delta))
  (prior-specific high-probability bound on |f| + noise; Case-1 constants of RCGP-UCB), c chosen as in RCGPTheory.
PEGPTS (Alg. 1): sample f_{t,p} for all active priors; (x_t, p_t) = joint argmax; eta_t = y_t - mu_{t,p_t}(x_t);
  eliminate p_t if |sum_{i in S_t,p_t} eta_i| > V_t = sqrt(xi_t |S|) + sum_{i in S} sqrt(beta_i) sigma_{i,p_t}(x_i)
  and |P_t| > 1;  beta_t = 2 log(2|X||P| pi^2 t^2 / (3 delta)),  xi_t = 2 sigma^2 log(|P| pi^2 t^2 / (3 delta)).
FixedTS: GP-TS or RCGP-TS with one fixed prior (comparators: true-prior oracle [ORACLE-PRIOR] and best fixed in
  hindsight, both computed by running every fixed prior on the same seed).
"""
from __future__ import annotations

import math

import numpy as np

from ..baselines.finite_policies import FinitePolicy
from ..budget_free.rcgp_layer import FCModel, GPModel
from ..budget_free.rcgp_theory_config import RCGPTheory
from .dpd_score import score


def make_surrogate(Kp, sigma, T, delta, kind):
    if kind == "gp":
        return GPModel(Kp, sigma**2)
    th = RCGPTheory(Kp.shape[0], float(np.max(np.diag(Kp))), sigma, T, delta)
    return FCModel(Kp, sigma**2, th.L_fc, th.c)


class HPTS(FinitePolicy):
    def __init__(self, Ks, sigma, T, rng, delta=0.1, score_kind="log", alpha=0.1, eta=1.0, surrogate="gp",
                 prior_w=None, greedy=False):
        super().__init__(Ks[0], sigma, T, rng, delta)
        self.greedy = greedy   # greedy=True: argmax-weight prior (ML-II / MAP-prior GP-TS baseline)
        self.Ks = Ks
        self.M = len(Ks)
        self.models = [make_surrogate(K, sigma, T, delta, surrogate) for K in Ks]
        self.logw = np.log(np.full(self.M, 1.0 / self.M) if prior_w is None else np.asarray(prior_w, float))
        self.score_kind, self.alpha, self.eta, self.surrogate = score_kind, alpha, float(eta), surrogate
        tag = {"log": "log", "clipped_log": "cliplog", "dpd": f"DPD(a={alpha:g})"}[score_kind]
        self.name = f"HP-{'RCGP' if surrogate == 'rcgp' else 'GP'}-TS[{tag},eta={eta:g}]"
        if greedy:
            self.name = f"MAP-prior-{'RCGP' if surrogate == 'rcgp' else 'GP'}-TS[{tag}]"
        self.hist = []

    def weights(self):
        w = np.exp(self.logw - self.logw.max())
        return w / w.sum()

    def action_distribution(self, t):
        return None

    def select(self, t):
        w = self.weights()
        u = self.rng.random()
        p = int(np.argmax(w)) if self.greedy else int(min(np.searchsorted(np.cumsum(w), u, side="right"), self.M - 1))
        s, info = self.models[p].post.sample(self.rng)
        self._p = p
        return int(np.argmax(s))

    def observe(self, i, y):
        mus = np.array([m.post.mu[i] for m in self.models])
        vs = np.array([m.post.S[i, i] for m in self.models]) + self.sigma2
        vs = np.maximum(vs, self.sigma2)                       # v_min = sigma^2 (exact: posterior var >= 0)
        s = score(self.score_kind, y, mus, vs, self.alpha)
        before = self.logw.copy()
        self.logw = self.logw + self.eta * s
        self.logw -= self.logw.max()
        for m in self.models:
            m.observe(i, y)
        self.hist.append({"p": self._p, "scores": s, "dlogodds_max": float(np.ptp(self.eta * s))})

    def diagnostics(self):
        return {"w": self.weights().tolist(), "p": self._p}


class PEGPTS(FinitePolicy):
    name = "PE-GP-TS"

    def __init__(self, Ks, sigma, T, rng, delta=0.1):
        super().__init__(Ks[0], sigma, T, rng, delta)
        self.Ks, self.M = Ks, len(Ks)
        self.models = [GPModel(K, sigma**2) for K in Ks]
        self.active = list(range(self.M))
        self.S = {p: [] for p in range(self.M)}       # list of (eta_i, sqrt(beta_i) sigma_{i,p}(x_i))
        self.eliminated = []

    def action_distribution(self, t):
        return None

    def beta(self, t):
        return 2.0 * math.log(2.0 * self.nK * self.M * math.pi**2 * t * t / (3.0 * self.delta))

    def xi(self, t):
        return 2.0 * self.sigma2 * math.log(self.M * math.pi**2 * t * t / (3.0 * self.delta))

    def select(self, t):
        best, arg = -np.inf, None
        for p in self.active:                          # sample every active prior (fixed order: CRN-friendly)
            s, _ = self.models[p].post.sample(self.rng)
            i = int(np.argmax(s))
            if s[i] > best:
                best, arg = s[i], (i, p)
        self._t = t
        self._p = arg[1]
        return arg[0]

    def observe(self, i, y):
        t, p = self._t, self._p
        m = self.models[p].post
        self.S[p].append((y - m.mu[i], math.sqrt(self.beta(t)) * math.sqrt(max(m.S[i, i], 0.0))))
        for mm in self.models:
            mm.observe(i, y)
        etas = np.array([e for e, _ in self.S[p]])
        V = math.sqrt(self.xi(t) * len(etas)) + sum(b for _, b in self.S[p])
        if abs(etas.sum()) > V and len(self.active) > 1:
            self.active.remove(p)
            self.eliminated.append((t, p))

    def diagnostics(self):
        return {"active": list(self.active), "p": self._p}


class FixedTS(FinitePolicy):
    def __init__(self, K, sigma, T, rng, delta=0.1, surrogate="gp", label=""):
        super().__init__(K, sigma, T, rng, delta)
        self.model = make_surrogate(K, sigma, T, delta, surrogate)
        self.name = f"{'RCGP' if surrogate == 'rcgp' else 'GP'}-TS[fixed {label}]"

    def action_distribution(self, t):
        return None

    def select(self, t):
        s, _ = self.model.post.sample(self.rng)
        return int(np.argmax(s))

    def observe(self, i, y):
        self.model.observe(i, y)
