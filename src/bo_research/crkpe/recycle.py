"""Research-only predictable certificate recycling, unchanged public-cap policy scorer."""
import numpy as np
from .prototype import certificate
from .pcce import RobustLeader


def forced_box(F, active, ids, raw, *, lam, B, sigma, q, L, C_cap, prev):
    """Condition the signed support family on all certified prior and current replacements.
    No observations dropped from KRR or ghost coefficients. Return None on account breach.
    """
    forced = np.abs(raw) >= L if sigma > 0 else np.abs(raw) > L
    remaining = C_cap - prev - int(forced.sum())
    if remaining < 0:
        return None
    out = certificate(F, active, ids, raw, lam=lam, B=B, sigma=sigma,
                      q=q, L=L, C_cap=0, mode="signed")
    z = np.clip(raw,-L,L)
    A = F[active]
    support,inv,count = np.unique(ids,return_inverse=True,return_counts=True)
    S = F[support]
    V = lam*np.eye(A.shape[1]) + S.T@(count[:,None]*S)
    chol = np.linalg.cholesky(V)
    G = S@np.linalg.solve(chol.T,np.linalg.solve(chol,A.T))
    lo,hi = np.triu_indices(len(active),1)
    W = (G[:,lo]-G[:,hi]).T
    # Forced directional sums, exactly grouped by support.
    c = np.bincount(inv[forced],minlength=len(support))
    sz = np.bincount(inv[forced],weights=z[forced],minlength=len(support))
    ab = L*np.abs(W)@c
    center = W@sz
    plus,minus = ab-center,ab+center
    # Free coordinates: directional support over at most remaining free replacements.
    k = min(remaining,int((~forced).sum()))
    if k:
        free = ~forced
        for start in range(0,len(lo),64):
            sel = slice(start,start+64)
            weights = W[sel][:,inv[free]]
            right = weights*z[free]
            scale = L*np.abs(weights)
            for increments,arr in [(plus,scale-right),(minus,scale+right)]:
                arr.partition(-k,axis=1)
                increments[sel] += arr[:,-k:].sum(axis=1)
    upper = out["upper"]
    upper[lo,hi] += plus
    upper[hi,lo] += minus
    out["lower"] = -upper.T.copy()
    out["max_width"] = float((upper-out["mu"][:,None]+out["mu"][None,:]).max())
    return out


class RecycledLeader(RobustLeader):
    """Keep original lambda, original public cap and same guard; refine signed intervals only."""
    label = "PCCE-RF"
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.known=0
        self.entry_count=0
        self.width_diag=[]

    def observe(self,arm,y):
        if self._pos==0: self.entry_count=self.known
        prev=self.entry_count
        d=self._design
        raw=self._y
        final=d is not None and self._pos+1==len(d.actions)
        super().observe(arm,y)
        self.known+=int(abs(y)>=self.L if self.sigma>0 else abs(y)>self.L)
        if not final: return
        e=self.epochs[-1]
        active=e["active_prev"]
        if self.known>self.C_cap:
            self.failures+=1
            self.active=active.copy()
            self._best=int(active[0])
            for key in ("upper","lower","mu","max_width"):
                e.pop(key,None)
            e.update(commit_status="budget_breach_no_elimination",active_next=active.copy())
            return
        if e["commit_status"]!="completed": return
        original=e["upper"].copy()
        if self.known:
            fresh=forced_box(self.F,active,d.actions,raw,lam=self._lam,B=self.B,
                             sigma=self.sigma,q=self.q,L=self.L,C_cap=self.C_cap,prev=prev)
            if fresh is None:
                raise RuntimeError("inconsistent entry count")
            upper=fresh["upper"]
            assert np.max(upper-original)<1e-10
            tol=32*np.finfo(float).eps*max(1.,float(np.max(np.abs(upper))))
            keep=np.all(upper>=-tol,axis=1)
            if not keep.any():
                self.failures+=1
                self.active=active.copy()
                self._best=int(active[0])
                e.update(commit_status="invalid_recycled_no_elimination",active_next=active.copy())
                return
            self.active=active[keep]
            self._best=int(self.active[np.argmax(fresh["mu"][keep])])
            e.update(fresh,active_next=self.active.copy())
        tri=np.triu_indices(len(active),1)
        def med(M): return float(np.median((M+M.T)[tri]/2.))
        self.width_diag.append(dict(n=len(raw),known=self.known,previous=prev,full=med(original),forced=med(e["upper"])))
    tell=observe
