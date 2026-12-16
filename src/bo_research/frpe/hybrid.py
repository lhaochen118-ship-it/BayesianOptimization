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
                 rho_c=None, rho_c_alarm=None, donate_m=None, cert_full=False, label=None):
        """rho: constant certification share.  rho_c (optional): decaying share rho_t = min(rho, rho_c / sqrt(t)),
        i.e. about 2 rho_c sqrt(T) certification rounds in total."""
        self.rho, self.T = float(rho), int(T)
        self.rho_c = None if rho_c is None else float(rho_c)
        budget = self.rho * T if self.rho_c is None else min(self.rho * T, 2.0 * self.rho_c * T ** 0.5)
        self.cert = FRPEMedian(Kmat, sigma, max(2, int(budget)), rng, delta, Bk=Bk, C_cap=C_cap,
                               gamma_T=gamma_T)
        self._quota = 0.0
        # D15 triggered certification: run at rho_c until the certifier's (valid) intervals contradict FC[0]'s
        # posterior mean on a certified arm, then switch (stickily) to rho_c_alarm.  Only the timing of the
        # certifier's predeclared queries changes, never their order or its data, so its guarantee is unaffected.
        self.rho_c_alarm = None if rho_c_alarm is None else float(rho_c_alarm)
        if self.rho_c_alarm is not None:
            budget = min(self.rho * T, 2.0 * self.rho_c_alarm * T ** 0.5)
            self.cert = FRPEMedian(Kmat, sigma, max(2, int(budget)), rng, delta, Bk=Bk, C_cap=C_cap,
                                   gamma_T=gamma_T)
        # D18 donation: once the certified active set has <= donate_m arms, every round goes to the certifier.
        # The trigger reads certifier state only (its active set), so the certifier's guarantee is unaffected.
        # The certifier is then built with the full horizon T as budget so that it cannot run out of schedule.
        # cert_full (D21, audit finding): same full-horizon budget without donation.  With budget ~2 rc sqrt(T) the
        # certifier finalises (freezes its active set) once its next epoch no longer fits, leaving ~half the
        # budget unused; with budget T it keeps eliminating for the whole run at the same share schedule.
        self.donate_m = None if donate_m is None else int(donate_m)
        if self.donate_m is not None or cert_full:
            self.cert = FRPEMedian(Kmat, sigma, int(T), rng, delta, Bk=Bk, C_cap=C_cap, gamma_T=gamma_T)
        self.donate_t = None
        self.alarm, self.alarm_t, self._n_ep = False, None, 0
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
        rc = self.rho_c_alarm if (self.alarm and self.rho_c_alarm is not None) else self.rho_c
        share = self.rho if rc is None else min(self.rho, rc / self.t ** 0.5)
        if self.donate_m is not None and self.cert.active.size <= self.donate_m:
            share = 1.0
            if self.donate_t is None:
                self.donate_t = self.t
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
        if self.rho_c_alarm is not None and not self.alarm and len(self.cert.epochs) > self._n_ep:
            self._n_ep = len(self.cert.epochs)
            e = self.cert.epochs[-1]
            mu_fc = np.asarray(self.fc.bound(self.t)[0], float)
            a = e["active_prev"]
            lo, hi = e["lcb"][a], e["ucb"][a]
            if np.any((mu_fc[a] < lo) | (mu_fc[a] > hi)):
                self.alarm, self.alarm_t = True, self.t

    tell = observe
