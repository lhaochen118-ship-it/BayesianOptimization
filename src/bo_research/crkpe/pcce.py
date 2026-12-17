"""Predicted-cost, contrast-certified exploitation (PCCE): fixed before response.
Exploratory regret branch; CRKPE class unchanged, mode='signed' only.
"""
import math
import numpy as np
from .prototype import CRKPE, Design


def robust_profile(A, counts, lam, B, sigma, q, L, cap, *, direct_v0=False):
    """All unordered pairs only. Counts ordered as the active arms A."""
    V = lam * np.eye(A.shape[1]) + A.T @ (counts[:, None] * A)
    i, j = np.triu_indices(len(A), 1)
    if direct_v0:  # Exact replay of the first PCCE pilot only, not PCCE-R.
        U = np.linalg.solve(V, A.T)
    else:
        chol = np.linalg.cholesky(V)
        U = np.linalg.solve(chol.T, np.linalg.solve(chol, A.T))
    v = (U[:, i] - U[:, j]).T
    w = v @ A.T
    base = B * lam * np.linalg.norm(v, axis=1) + sigma * q * np.sqrt((w*w) @ counts)
    if cap:
        order = np.argsort(-np.abs(w), axis=1, kind="stable")
        c = counts[order]
        taken = np.minimum(c, np.maximum(0, cap - (np.cumsum(c,axis=1)-c)))
        base += 2*L * np.sum(taken * np.take_along_axis(np.abs(w),order,axis=1), axis=1)
    sdmax = np.sqrt(max(0.,float((U.T * A).sum(axis=1).max())))
    return base, float(sdmax), float(np.linalg.slogdet(V/lam)[1])


class PCCE(CRKPE):
    label = "PCCE"
    def __init__(self, *args, shares=(.8,.6,.4,.2), direct_v0=False, **kwargs):
        super().__init__(*args, mode="signed", **kwargs)
        self.shares = tuple(shares)
        self.direct_v0 = direct_v0
        if not all(0 < s <= 1 for s in self.shares) or any(a < b for a,b in zip(self.shares,self.shares[1:])):
            raise ValueError('shares must be decreasing fractions in (0,1]')
        self.guards = []

    def _leader(self):
        return self._best

    def _begin(self):
        super()._begin()
        if self._design is None or not self.epochs or self.epochs[-1]["commit_status"]!="completed":
            return
        ref = self._design
        n = len(ref.actions)
        if n < self.K: # pilot warm-up rule
            return
        A = self.F[self.active]
        def profile(x):
            counts = np.bincount(x,minlength=self.K)[self.active]
            return robust_profile(A,counts,self._lam,self.B,self.sigma,self.q,self.L,min(n,self.C_cap),direct_v0=self.direct_v0)
        r0, qmax, _ = profile(ref.actions)
        qmax = max(ref.qmax,qmax)
        # MVR arm envelope, not the actually attained contrast width.
        bound = 2 * ((self.B*math.sqrt(self._lam)+self.sigma*self.q)*qmax
                     + 2*self.L*min(n,self.C_cap)*qmax*qmax)
        best = self._leader()
        chosen, r, portion = ref, r0, 0.
        # Nested replacements, in descending exploitation fraction. Each replaced action
        # has nonnegative predicted gain because best maximizes the pre-block score on A.
        for share in self.shares:
            k = int(n * share)
            if not k: continue
            act = ref.actions.copy()
            act[-k:] = best
            cand, sd, logdet = profile(act)
            if np.isfinite(cand).all() and cand.max() <= bound * (1 - 1e-12):
                act.flags.writeable = False
                chosen, r, portion = Design(act,sd,logdet), cand, k/n
                break
        self._design = chosen
        self.guards.append(dict(n=n,portion=portion,
            r_max=float(r.max()),r_med=float(np.median(r)),bound=float(bound),
            ref_max=float(r0.max()),ref_med=float(np.median(r0))))

class RobustLeader(PCCE):
    """Discard saturated readings only when proposing the leader; all observations
    are still processed by the original signed certificate. Predictable only.
    Clipped data as hints, not evidence. No UCB-validity claim for leader.
    """
    label = "PCCE-R"
    def __init__(self,*args,bonus=.6,**kwargs):
        super().__init__(*args,**kwargs)
        if not math.isfinite(bonus) or bonus < 0:
            raise ValueError('Require finite, nonnegative bonus')
        self.bonus=bonus
        self.n_hist=np.zeros(self.K)
        self.y_hist=np.zeros(self.K)

    def observe(self,arm,y):
        super().observe(arm,y)
        if abs(y)<self.L:
            self.n_hist[arm]+=1
            self.y_hist[arm]+=y
    tell = observe

    def _leader(self):
        A=self.F[self.active]
        V=max(self.sigma**2,1e-6)*np.eye(self.F.shape[1])+self.F.T @ (self.n_hist[:,None]*self.F)
        chol=np.linalg.cholesky(V)
        U=np.linalg.solve(chol.T,np.linalg.solve(chol,A.T))
        mu=U.T@(self.F.T@self.y_hist)
        sd=self.sigma*np.sqrt(np.maximum(0,(U.T*A).sum(axis=1)))
        return int(self.active[np.argmax(mu+self.bonus*sd)])
