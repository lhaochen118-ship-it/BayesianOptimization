"""FRPE-RCGP (spec handoff_v3/03_FRPE_RCGP_ALGORITHM.md), finite domain, ask/tell interface.

Epoch h:  design (input-only, rare switching on the active set, length l_h = 2^(h+1))  ->  repeat each distinct design
point n_h(x) = ceil(l_h max(xi_h(x), psi)) times in a fixed predeclared order  ->  epoch-local fixed-centre RCGP
posterior from precision-aggregated pseudo-observations  ->  eliminate with width beta_h + Delta_h at the epoch end.
If the next epoch does not fit the remaining budget, the predeclared final rule plays the active arm with the largest
LCB of the last completed epoch (no partial-epoch elimination).

Variants (ablations, F5; all except "frpe" are NOT covered by the theorem):
  estimator = "rcgp"      precision-aggregated P-IMQ pseudo-observations (theorem)
            = "gp"        no P-IMQ (plain Gaussian likelihood on raw y)
            = "equal_avg" unweighted per-arm average of raw y with nominal variance sigma^2/n (RGP-PE estimator)
  psi = 0                 no minimum repeat (n = design counts)
  eta -> 1 (e.g. 1.0)     switch at every step (no rare switching)
  width = "theory"        beta_h + Delta_h (theorem);   "practical": beta_p + b * Z_rep * C_cap / sqrt(n_min)
"""
from __future__ import annotations

import math

import numpy as np

from ..core.finite_gp import ArmPosterior, gamma_greedy_upper
from .confidence import beta_h, delta_h, epoch_logdet
from .design_schedule import rare_switching_design
from .elimination import eliminate
from .epoch_posterior import EpochPosterior
from .p_imq_constants import best_shape, compute_pimq_constants


def plateau(B, sigma, T, delta):
    """L = B + N with N = sigma sqrt(2 log(4T/delta)):  P(max_t |eps_t| > N) <= 2T exp(-N^2/(2 sigma^2)) = delta/2."""
    return B + sigma * math.sqrt(2.0 * math.log(4.0 * T / delta))


class FRPERCGP:
    oracle_budget = False

    def __init__(self, Kmat, sigma, T, rng=None, delta=0.1, Bk=1.0, C_cap=0, eta=2.0, psi=None, gamma_T=None,
                 estimator="rcgp", width="theory", beta_p=2.0, b=0.1, label=None):
        self.K = np.asarray(Kmat, float)
        self.nK = self.K.shape[0]
        self.sigma, self.s2, self.T, self.delta = float(sigma), float(sigma) ** 2, int(T), float(delta)
        self.kappa = float(np.max(np.diag(self.K)))
        self.Bk, self.C_cap, self.eta = float(Bk), float(C_cap), float(eta)
        self.B = self.Bk * math.sqrt(self.kappa)
        self.L = plateau(self.B, self.sigma, self.T, self.delta)
        self.c = best_shape(self.L, self.B, self.sigma)
        self.consts = compute_pimq_constants(self.L, self.B, self.c, self.sigma)
        self.gamma_T = float(gamma_greedy_upper(self.K, self.T, self.s2)[-1]) if gamma_T is None else float(gamma_T)
        self.psi = math.log(self.eta) / (2.0 * self.gamma_T) if psi is None else float(psi)
        self.H_max = max(1, math.ceil(math.log2(self.T)))
        self.estimator, self.width_mode, self.beta_p, self.b = estimator, width, float(beta_p), float(b)
        self.name = label or f"FRPE-RCGP[C_cap={C_cap:g}]"
        self.active = np.arange(self.nK)
        self.h, self.t_used = 0, 0
        self.epochs, self.final_arm, self.failures = [], None, 0
        self._start_epoch()

    # ------------------------------------------------------------------------------------------------------------
    def _start_epoch(self):
        l = 2 ** (self.h + 1)
        d = rare_switching_design(self.K, self.active, l, self.s2, max(self.eta, 1.0 + 1e-12), self.psi)
        if d["epoch_len"] > self.T - self.t_used:
            self._finalise()
            return
        self.design = d
        self.queue = [x for x in d["S"] for _ in range(d["n"][x])]     # fixed predeclared order
        self.pos = 0
        self.ep = EpochPosterior(self.K, self.s2, self.L, self.c)
        self.raw = {x: [] for x in d["S"]}

    def _finalise(self):
        self.queue = None
        if self.epochs:
            last = self.epochs[-1]
            self.final_arm = int(last["final_candidate"])
        else:
            self.final_arm = int(self.active[0])

    # ------------------------------------------------------------------------------------------------------------
    def select(self, t=None):
        if self.queue is None:
            return self.final_arm
        return int(self.queue[self.pos])

    ask = select

    def observe(self, arm, y):
        self.t_used += 1
        if self.queue is None:
            return
        assert arm == self.queue[self.pos], "arm differs from the predeclared schedule"
        if self.estimator == "rcgp":
            self.ep.add(arm, y)
        else:
            self.raw[arm].append(float(y))
        self.pos += 1
        if self.pos == len(self.queue):
            self._end_epoch()

    tell = observe

    def _posterior(self):
        if self.estimator == "rcgp":
            return self.ep.posterior(), self.ep.cnt
        cnt = np.zeros(self.nK, int)
        a, b = np.zeros(self.nK), np.zeros(self.nK)
        for x, ys in self.raw.items():
            n = len(ys)
            cnt[x] = n
            a[x] = n / self.s2                      # nominal precision of the average (gp and equal_avg coincide
            b[x] = float(np.sum(ys)) / self.s2      # for raw y: precision-weighted == unweighted when all v = s2)
        p = ArmPosterior(self.K, refresh=10**9)
        p.set_stats(a, b, int(cnt.sum()))
        return p, cnt

    def _end_epoch(self):
        p, cnt = self._posterior()
        mu, sd = p.mu, p.sd()
        if not (np.all(np.isfinite(mu)) and np.all(np.isfinite(sd))):
            self.failures += 1
        d = self.design
        ld = epoch_logdet(self.K, cnt, self.s2)
        bh = beta_h(self.Bk, ld, self.H_max, self.delta)
        Dh = delta_h(self.consts.Z_rep, self.C_cap, d["n_min"])
        w = bh + Dh if self.width_mode == "theory" else self.beta_p + self.b * Dh
        prev = self.active.copy()
        new, ucb, lcb = eliminate(self.active, mu, sd, w)
        assert new.size > 0 and set(new.tolist()) <= set(prev.tolist()), "active-set invariant violated"
        lcb_full = mu - w * sd
        cand = int(new[int(np.argmax(lcb_full[new]))])
        self.epochs.append({"h": self.h, "l": 2 ** (self.h + 1), "n_distinct": len(d["S"]), "n_min": d["n_min"],
                            "epoch_len": d["epoch_len"], "switches": d["switches"], "beta": bh, "Delta": Dh,
                            "width": w, "active_before": int(prev.size), "active_after": int(new.size),
                            "flags": int(sum(self.ep.flags)) if self.estimator == "rcgp" else 0,
                            "max_sd_active": float(sd[new].max()), "final_candidate": cand,
                            "mu": mu, "sd": sd, "active_prev": prev})
        self.active = new
        self.h += 1
        self._start_epoch()

    def diagnostics(self):
        e = self.epochs[-1] if self.epochs else {}
        return {"epoch": self.h, "active": int(self.active.size), "n_min": e.get("n_min"),
                "final_mode": self.queue is None}
