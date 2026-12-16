"""FRPE-Med: FRPE skeleton (rare-switching design, repeats, fixed predeclared order, epoch-local data, elimination)
with the P-IMQ weighted mean replaced by the per-arm SAMPLE MEDIAN and an exact order-statistics confidence bound.

Rationale (see reports/FRPE_ROOT_CAUSE_AND_FIX.md).  The P-IMQ influence of an in-plateau corruption is measured in
units of the plateau L ~ B + sigma sqrt(2 log(4T/delta)), giving Z_rep ~ sqrt(2)(L+B)/sigma ~ 25.  Replacing c of n
values moves the median by at most c ranks, i.e. by ~ sigma sqrt(2 pi) c / n, whose normalised size is ~ 2 c/sqrt(n):
the corruption constant drops from ~25 to ~2, for ANY corruption values (also value-adaptive adversaries).

Confidence statement (all on one event of probability >= 1 - delta; SELF_AUDITED_ONLY):
  per arm a in the epoch design S_h with n_a (made odd by dropping the last pull) and m = (n_a+1)/2,
  original (uncorrupted) noise order statistics eps_(k) = sigma Phi^-1(U_(k)), U_(k) ~ Beta(k, n-k+1);
  (i)  noise:  xi_a = eps_(m) is, on |U_(m) - 1/2| <= tau_a, equal to an odd, symmetric, clipped variable
       sub-Gaussian with proxy s_a^2 = l_a^2 / (4 (n_a + 2)), l_a = sigma Phi^-1(1/2+tau_a)/tau_a
       (Beta(m,m) is 1/(4(2m+1))-sub-Gaussian [Marchal & Arbel 2017]; cosh comparison for |g(v)| <= l|v|).
       Fixed design within the epoch => for every x, |sum_a w_a(x) xi_a| <= sd_h(x) sqrt(2 log(2 K H / d1)).
  (ii) corruption: if c_a of the n_a values are replaced, median_c in [eps_(m-c_a), eps_(m+c_a)] (rank argument);
       uniform spacings U_(m+c) - U_(m) ~ Beta(c, n-c+1) and the monotone-derivative argument give
       |median_c - eps_(m)| <= b_a(c_a) := sigma (Phi^-1(1/2 + tau_a + sp_c) - Phi^-1(1/2 + tau_a)) on the event,
       sp_c the Beta(c, n-c+1) quantile at level d3 / (4 K H C_cap).  b_a(0) = 0;  b_a(c) = inf if c >= m.
  (iii) GP layer with Lambda = diag(s_a^2):  |mu(x) - f(x)| <= sd(x) (B + sqrt(2 log(2KH/d1)) + D_h),
        D_h = max_{sum c_a <= C_cap} sqrt(sum_a b_a(c_a)^2 / s_a^2)   (exact knapsack DP over the design arms);
        per-arm interval |median_a - f(a)| <= sigma Phi^-1(1/2+tau_a) + b_a(C_cap); the two are intersected.
  Arms whose worst-case b is infinite can be excluded from the GP data; the inclusion threshold is chosen from
  (n, sd) only (reward-independent), so no extra union bound is needed.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.stats import beta as beta_dist
from scipy.stats import norm

from ..core.finite_gp import ArmPosterior
from .algorithm import FRPERCGP
from .design_schedule import rare_switching_design


def _bias_table(n, C_cap, sigma, tau, dq):
    """b(c), c = 0..C_cap, for one arm with n (odd) samples, on the event |U_(m) - 1/2| <= tau.
    Replacing c values moves the median to eps_(m+j), |j| <= c.  Uniform spacings: U_(m+c) - U_(m) ~ Beta(c, n-c+1)
    (and symmetrically below).  Phi^-1 has derivative increasing in |u - 1/2|, so on the event
    |eps_(m+-c) - eps_(m)| <= sigma (Phi^-1(1/2 + tau + sp_c) - Phi^-1(1/2 + tau)), sp_c = Beta(c, n-c+1) upper
    quantile at level dq.  b(0) = 0; b(c) = inf if c >= m (the median can be fully hijacked)."""
    m = (n + 1) // 2
    out = np.full(C_cap + 1, np.inf)
    out[0] = 0.0
    base = norm.ppf(0.5 + tau)
    for c in range(1, C_cap + 1):
        if c >= m:
            break
        sp = float(beta_dist.ppf(1.0 - dq, c, n - c + 1))
        u = 0.5 + tau + sp
        out[c] = sigma * (norm.ppf(u) - base) if u < 1.0 else np.inf
    return out


def _knapsack_max(gtab, C_cap):
    """max sum_a g_a(c_a) s.t. sum c_a <= C_cap, c_a >= 0 (g_a(0) = 0, nondecreasing; inf allowed)."""
    best = np.zeros(C_cap + 1)
    for g in gtab:
        new = best.copy()
        for c in range(1, C_cap + 1):
            v = best[: c + 1][::-1] + g[: c + 1]   # spend j on this arm, c-j before
            new[c] = max(new[c], float(np.max(v)))
        best = new
    return float(best[C_cap])


class FRPEMedian(FRPERCGP):
    """FRPE with per-arm median aggregation and the order-statistics width.  psi_mult scales the theory repeat
    floor psi = ln(eta) / (2 gamma) (psi_mult = 1 is the theory value)."""

    def __init__(self, Kmat, sigma, T, rng=None, delta=0.1, Bk=1.0, C_cap=0, eta=2.0, psi=None, gamma_T=None,
                 psi_mult=1.0, per_arm=True, exclude=True, floor_rho=4.0, label=None):
        self._psi_mult, self.per_arm, self.exclude = float(psi_mult), bool(per_arm), bool(exclude)
        # repeat floor n >= rho * C_cap + 1: below 2 C_cap + 1 samples an arm can be fully hijacked (no estimator
        # can certify it), so epochs with fewer repeats are pure loss.  Costs <= |S_h| (rho C_cap + 1) pulls per
        # epoch, i.e. O(C gamma log T) overall -- the same order as the corruption term of T1.
        self.floor_rho = float(floor_rho)
        self.u_max = 0.9
        super().__init__(Kmat, sigma, T, rng, delta, Bk, C_cap, eta, psi, gamma_T, estimator="median",
                         width="theory", label=label or f"FRPE-Med[C_cap={C_cap:g},psi x{psi_mult:g}]")

    def _floor(self):
        """Smallest odd n with 1/2 + tau_n + sp_{C_cap,n} <= u_max (finite, moderate worst-case median bias);
        floor_rho * C_cap + 1 is a lower limit.  Depends on public constants only."""
        if getattr(self, "_floor_cache", None) is not None:
            return self._floor_cache
        K, H, Cc, d = self.nK, self.H_max, int(round(self.C_cap)), self.delta / 3.0
        n = int(math.ceil(self.floor_rho * Cc)) + 1
        n += (n % 2 == 0)
        while True:
            m = (n + 1) // 2
            tau = float(beta_dist.ppf(1.0 - d / (2.0 * K * H), m, m)) - 0.5
            sp = float(beta_dist.ppf(1.0 - d / (4.0 * K * H * Cc), Cc, n - Cc + 1))
            if 0.5 + tau + sp <= self.u_max:
                break
            n = int(n * 1.1) + 2
            n += (n % 2 == 0)
        self._floor_cache = n
        return n

    def _start_epoch(self):
        if self.h == 0 and not getattr(self, "_psi_scaled", False):
            self.psi = min(1.0, self.psi * self._psi_mult)
            self._psi_scaled = True
        l = 2 ** (self.h + 1)
        d = rare_switching_design(self.K, self.active, l, self.s2, max(self.eta, 1.0 + 1e-12), self.psi)
        floor = self._floor() if self.C_cap > 0 else 1
        if floor > 1:
            d = dict(d)
            d["n"] = {x: max(int(v), floor) for x, v in d["n"].items()}
            d["n_min"] = min(d["n"].values())
            d["epoch_len"] = int(sum(d["n"].values()))
        if d["epoch_len"] > self.T - self.t_used:
            self._finalise()
            return
        self.design = d
        self.queue = [x for x in d["S"] for _ in range(d["n"][x])]     # fixed predeclared order
        self.pos = 0
        self.raw = {x: [] for x in d["S"]}

    def _end_epoch(self):
        d, s, Cc = self.design, self.sigma, int(round(self.C_cap))
        K, H = self.nK, self.H_max
        d1 = d2 = d3 = self.delta / 3.0
        S = [x for x in d["S"] if len(self.raw[x]) > 0]
        med, sa2, tau_q, btab = {}, {}, {}, {}
        for x in S:
            ys = np.asarray(self.raw[x], float)
            if ys.size % 2 == 0:
                ys = ys[:-1]                          # odd count: symmetric Beta(m, m) for the median rank
            n = ys.size
            if n == 0:
                continue
            m = (n + 1) // 2
            med[x] = float(np.median(ys))
            tau = float(beta_dist.ppf(1.0 - d2 / (2.0 * K * H), m, m)) - 0.5
            tau = min(max(tau, 1e-12), 0.5 - 1e-15)
            q = float(norm.ppf(0.5 + tau))
            ell = s * q / tau
            sa2[x] = ell ** 2 / (4.0 * (n + 2))
            tau_q[x] = s * q
            btab[x] = _bias_table(n, Cc, s, tau, d3 / (4.0 * K * H * max(Cc, 1))) if Cc > 0 else np.zeros(1)
        noise = math.sqrt(2.0 * math.log(2.0 * K * H / d1))
        arms = sorted(med)
        # candidate inclusion sets: arms with n >= threshold (reward-independent choice)
        ns = sorted({len(self.raw[x]) for x in arms})
        best = None
        for thr in ns:
            inc = [x for x in arms if len(self.raw[x]) >= thr]
            g = [np.minimum((btab[x] / math.sqrt(sa2[x])) ** 2, 1e300) for x in inc]
            Dh2 = _knapsack_max(g, Cc) if Cc > 0 else 0.0
            if not math.isfinite(Dh2) or Dh2 >= 1e299:
                continue
            a, b = np.zeros(K), np.zeros(K)
            for x in inc:
                a[x] = 1.0 / sa2[x]
                b[x] = med[x] / sa2[x]
            p = ArmPosterior(self.K, refresh=10**9)
            p.set_stats(a, b, len(inc))
            mu, sd = p.mu, p.sd()
            W = self.B + noise + math.sqrt(Dh2)
            score = float(np.max(sd[self.active] * W))
            if best is None or score < best[0]:
                best = (score, mu, sd, W, thr, math.sqrt(Dh2))
            if not self.exclude:
                break
        if best is None:                                # nothing trustworthy: prior only
            mu, sd, W, thr, Dh = np.zeros(K), np.sqrt(np.diag(self.K)), self.B + noise, None, float("inf")
        else:
            _, mu, sd, W, thr, Dh = best
        ucb, lcb = mu + W * sd, mu - W * sd
        if self.per_arm:
            for x in arms:
                r = tau_q[x] + btab[x][min(Cc, btab[x].size - 1)] if Cc > 0 else tau_q[x]
                if math.isfinite(r):
                    ucb[x] = min(ucb[x], med[x] + r)
                    lcb[x] = max(lcb[x], med[x] - r)
        prev = self.active.copy()
        lmax = float(np.max(lcb[prev]))
        new = prev[ucb[prev] >= lmax]
        if new.size == 0:
            self.failures += 1
            new = prev
        cand = int(new[int(np.argmax(lcb[new]))])
        self.epochs.append({"h": self.h, "l": 2 ** (self.h + 1), "n_distinct": len(d["S"]), "n_min": d["n_min"],
                            "epoch_len": d["epoch_len"], "switches": d["switches"], "beta": self.B + noise,
                            "Delta": Dh, "width": W, "threshold": thr, "active_before": int(prev.size),
                            "active_after": int(new.size), "flags": 0, "max_sd_active": float(sd[new].max()),
                            "final_candidate": cand, "mu": mu, "sd": sd, "active_prev": prev,
                            "ucb": ucb, "lcb": lcb})
        self.active = new
        self.h += 1
        self._start_epoch()
