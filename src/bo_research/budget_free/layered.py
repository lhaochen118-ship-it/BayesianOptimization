"""Multi-layer unknown-budget elimination: exact port of Fast-Slow GP-UCB Algorithm 3 (Bogunovic, Krause,
Scarlett, AISTATS 2020), parameterised by the per-layer surrogate and confidence width so that the SAME code runs
(i) Fast-Slow with standard GP layers (A0) and (ii) MS-FRCGP with FC-RCGP layers (A4-A8).

Line-by-line mapping to Algorithm 3 (FS) -- see reports/A_wave0/A_WAVE0_REPORT.md §5 for the full table:
  Init M_1^(l) = D                          -> self.M[l] = all True
  sample l w.p. 2^-l, rest to l=1           -> _sample_layer (one uniform draw from the policy stream per round)
  if M_t^(l) != empty:
     x_t = argmax_{x in M^(l)} ucbbar^(l)_{t_l-1}(x; alpha)   -> ucb_a_bar (running min, alpha = 2)
     update mu^(l), sigma^(l) with (x_t, y_t); t_l += 1       -> layer model observe
     M^(l)_{t+1} = {x : ucbbar(x;1) >= max_x' lcbbar(x';1)}    -> see `set_update`
     M^(i)_{t+1} = M^(l)_{t+1} ∩ M^(i)_t  for i < l          -> lower layers intersected
     M^(i)_{t+1} = M^(i)_t for i > l                          -> untouched
  else:
     l' = min{i > l : M^(i) != empty}; x_t = argmax_{x in M^(l')} ucbbar^(l')(x; alpha); NO update of any layer
ucb^(l)_{t_l}(x; alpha) = mu_{t_l}(x) + alpha * width_l(t_l) * sigma_{t_l}(x);  ucbbar = min over t'_l <= t_l
(including the prior, t'_l = 0); lcbbar = max over t'_l <= t_l.

`set_update`:
  "intersect" (default): M^(l)_{t+1} = M^(l)_t ∩ {x : ucbbar(x;1) >= max lcbbar(.;1)}.  This is what the
     paper's stated invariant ("once a point is eliminated at some layer l, it is also eliminated from all lower
     layers, ... it remains eliminated for all subsequent time steps") requires; it also implies the nesting
     M^(1) ⊆ M^(2) ⊆ ... ⊆ M^(L) at every round (proof in the A Wave-0 report).
  "literal": the pseudo-code read literally (x ranges over D).  Kept as an ablation: an inherited elimination can
     be undone by the layer's own next update, so nesting may fail.
If every layer at or above l is empty (impossible in exact arithmetic for the top layer only if its own bounds
cross), the policy records a FAILURE and plays argmax of the top layer's ucbbar over D (never silently).
"""
from __future__ import annotations

import math

import numpy as np

from ..baselines.finite_policies import FinitePolicy


class LayeredElimination(FinitePolicy):
    name = "layered"

    def __init__(self, K, sigma, T, rng, delta, models, width_fn, alpha=2.0, set_update="intersect",
                 keep_masks=False):
        super().__init__(K, sigma, T, rng, delta)
        self.models = models                     # list indexed 0..L-1 (layer l = index+1)
        self.nL = len(models)
        self.width_fn = width_fn                 # width_fn(layer_index, n_obs_in_layer) -> half-width multiplier
        self.alpha = float(alpha)
        self.set_update = set_update
        self.keep_masks = keep_masks
        kdiag = np.sqrt(np.diag(K))
        self.n = np.zeros(self.nL, int)
        self.M = np.ones((self.nL, self.nK), bool)
        self.ucb_a = np.empty((self.nL, self.nK))
        self.ucb_1 = np.empty((self.nL, self.nK))
        self.lcb_1 = np.empty((self.nL, self.nK))
        for l in range(self.nL):
            w = self.width_fn(l, 0)
            self.ucb_a[l] = self.alpha * w * kdiag
            self.ucb_1[l] = w * kdiag
            self.lcb_1[l] = -w * kdiag
        p = np.array([2.0 ** -(l + 1) for l in range(self.nL)])
        p[0] += 1.0 - p.sum()
        self.p = p
        self.cum = np.cumsum(p)
        self._cur = None
        self.fallbacks = 0
        self.events = []

    def _sample_layer(self):
        u = self.rng.random()
        return int(min(np.searchsorted(self.cum, u, side="right"), self.nL - 1))

    def _choose(self, l):
        """Return (arm, layer_used, update_flag, failure_flag) for sampled layer l (no side effects)."""
        if self.M[l].any():
            sc = np.where(self.M[l], self.ucb_a[l], -np.inf)
            return int(np.argmax(sc)), l, True, False
        for i in range(l + 1, self.nL):
            if self.M[i].any():
                sc = np.where(self.M[i], self.ucb_a[i], -np.inf)
                return int(np.argmax(sc)), i, False, False
        return int(np.argmax(self.ucb_a[-1])), self.nL - 1, False, True

    def action_distribution(self, t):
        pi = np.zeros(self.nK)
        for l in range(self.nL):
            pi[self._choose(l)[0]] += self.p[l]
        return pi

    def select(self, t):
        l = self._sample_layer()
        arm, used, upd, fail = self._choose(l)
        self._cur = (l, used, upd, fail)
        if not upd:
            self.fallbacks += 1
        if fail:
            self.failures += 1
        return arm

    def observe(self, i, y):
        l, used, upd, fail = self._cur
        if not upd:
            return
        m = self.models[l]
        m.observe(i, y)
        self.n[l] += 1
        mu, sd = m.post.mu, m.post.sd()
        w = self.width_fn(l, self.n[l])
        np.minimum(self.ucb_a[l], mu + self.alpha * w * sd, out=self.ucb_a[l])
        np.minimum(self.ucb_1[l], mu + w * sd, out=self.ucb_1[l])
        np.maximum(self.lcb_1[l], mu - w * sd, out=self.lcb_1[l])
        new = self.ucb_1[l] >= self.lcb_1[l].max()
        if self.set_update == "intersect":
            self.M[l] &= new
        else:
            self.M[l] = new
        if l > 0:
            self.M[:l] &= self.M[l]

    def diagnostics(self):
        l, used, upd, fail = self._cur
        d = {"layer": l + 1, "layer_used": used + 1, "updated": upd, "failure": fail,
             "M_sizes": self.M.sum(1).tolist()}
        if self.keep_masks:
            d["M"] = self.M.copy()
            d["ucb1"] = self.ucb_1.copy()
            d["lcb1"] = self.lcb_1.copy()
        return d
