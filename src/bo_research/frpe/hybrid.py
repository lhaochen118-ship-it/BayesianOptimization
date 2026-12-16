"""D11 hybrid: FC-RCGP-UCB[T_c = 0] restricted to an FRPE-Med certified active set (EXPLORATORY, no theorem yet).

A fraction rho of the rounds runs an FRPE-Med certifier on its own predeclared fixed-design schedule (its data are
used only by the certifier, so its confidence statement is unaffected).  All other rounds play the FC[0]
acquisition maximiser over the certifier's current active set; FC[0] is fed every observation.
Worst case (on the certifier's event): exploitation only plays certified-active arms, so regret <= about
(1/rho) x the certifier's regret -> escapes the lock-out.  Average case: about FC[0] on the active set plus the
certification price (which D5 shows is unavoidable in the worst case).
"""
from __future__ import annotations

import numpy as np

from .median_variant import FRPEMedian


class HybridFCCert:
    oracle_budget = False

    def __init__(self, Kmat, sigma, T, rng, fc_policy, delta=0.1, Bk=1.0, C_cap=0, gamma_T=None, rho=0.25,
                 rho_c=None, label=None):
        """rho: constant certification share.  rho_c (optional): decaying share rho_t = min(rho, rho_c / sqrt(t)),
        i.e. about 2 rho_c sqrt(T) certification rounds in total."""
        self.rho, self.T = float(rho), int(T)
        self.rho_c = None if rho_c is None else float(rho_c)
        budget = self.rho * T if self.rho_c is None else min(self.rho * T, 2.0 * self.rho_c * T ** 0.5)
        self.cert = FRPEMedian(Kmat, sigma, max(2, int(budget)), rng, delta, Bk=Bk, C_cap=C_cap,
                               gamma_T=gamma_T)
        self._quota = 0.0
        self.fc = fc_policy
        self.t, self.n_cert = 0, 0
        self._cert_turn = False
        self.failures = 0
        self.name = label or f"HYB[FC0+Med,rho={rho:g}]"

    @property
    def active(self):
        return self.cert.active

    def select(self, t=None):
        self.t += 1
        share = self.rho if self.rho_c is None else min(self.rho, self.rho_c / self.t ** 0.5)
        self._quota += share
        self._cert_turn = self.cert.queue is not None and self.n_cert < self._quota
        if self._cert_turn:
            return int(self.cert.select())
        acq = np.asarray(self.fc.acquisition(self.t), float)
        act = self.cert.active
        return int(act[int(np.argmax(acq[act]))])

    ask = select

    def observe(self, arm, y):
        if self._cert_turn:
            self.cert.observe(arm, y)
            self.n_cert += 1
        self.fc.observe(arm, y)

    tell = observe
