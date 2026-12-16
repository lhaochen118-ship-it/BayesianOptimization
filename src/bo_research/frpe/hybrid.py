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
                 label=None):
        self.rho, self.T = float(rho), int(T)
        self.cert = FRPEMedian(Kmat, sigma, max(2, int(self.rho * T)), rng, delta, Bk=Bk, C_cap=C_cap,
                               gamma_T=gamma_T)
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
        self._cert_turn = self.cert.queue is not None and self.n_cert < self.rho * self.t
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
