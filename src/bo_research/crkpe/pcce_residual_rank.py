"""Proof-linked disjoint-group residual rank, fixed before block outcomes."""
from dataclasses import dataclass
from functools import lru_cache
from math import comb, sqrt, log
import numpy as np
from scipy.special import ndtri

@dataclass(frozen=True)
class PairPlan:
    i:int
    j:int
    rows_i:np.ndarray
    rows_j:np.ndarray
    low:np.ndarray
    high:np.ndarray
    radius:float

def plan(F,actions,i,j,pri_lo,pri_up,B,*,pool,max_shift=.35,history=True):
    """Common predictable groups for residual and centering ablations."""
    a=np.asarray(actions,dtype=int)
    geom=B*np.linalg.norm(F[:,None,:]-F[None,:,:],axis=-1)
    lo=np.maximum(-geom,pri_lo) if history else -geom
    hi=np.minimum( geom,pri_up) if history else geom
    if np.any(lo>hi) or not np.all(np.isfinite(lo)) or not np.all(np.isfinite(hi)):
        return plan(F,a,i,j,pri_lo,pri_up,B,pool=pool,max_shift=max_shift,history=False)
    ri=np.flatnonzero(a==i);rj=np.flatnonzero(a==j)
    if pool:
        other=(a!=i)&(a!=j)
        di,dj=geom[a,i],geom[a,j]  # same groups independent of history in both ablations
        ri=np.flatnonzero((a==i)|(other&(di<=max_shift)&(di<=dj)))
        rj=np.flatnonzero((a==j)|(other&(dj<=max_shift)&(dj<di)))
    assert not np.intersect1d(ri,rj).size
    target=np.full(len(a),i,dtype=int); target[rj]=j
    rows_lo=lo[a,target].copy(); rows_hi=hi[a,target].copy()
    for x in (ri,rj,rows_lo,rows_hi):x.flags.writeable=False
    return PairPlan(i,j,ri,rj,rows_lo,rows_hi,float(geom[i,j]))

@lru_cache(maxsize=512)
def central_rank(n,mis):
    """Largest 1-indexed rank with one Binomial lower tail ≤ mis/2."""
    if n==0:return 0
    s,r=0,0
    for j in range(n//2+1):
        s+=comb(n,j)
        if s/(2**n)>mis/2:break
        r=j+1
    return r

def row_intervals(xlo,xhi,C,mis,mode,sigma):
    if len(xlo)!=len(xhi):raise ValueError("mismatched pseudo tapes")
    lo,hi=np.sort(xlo),np.sort(xhi)
    n=len(lo)
    lower=np.full(C+1,-np.inf);upper=np.full(C+1,np.inf)
    if mode=="rank":
        r=central_rank(n,mis)
        for e in range(min(r,C+1)):
            lower[e]=lo[r-1-e]
            upper[e]=hi[n-r+e]
    elif mode=="ks":
        if sigma<=0:raise ValueError("KS mode needs positive sigma")
        if n>0:
            dkw=sqrt(log(2./mis)/(2*n))
            at=np.arange(n)
            for e in range(C+1):
                eta=dkw+e/n
                px=at/n+eta
                ii=px<1
                if ii.any(): lower[e]=np.max(lo[ii]-sigma*ndtri(px[ii]))
                px=(at+1)/n-eta
                ii=px>0
                if ii.any(): upper[e]=np.min(hi[ii]-sigma*ndtri(px[ii]))
    else:raise ValueError("bad mode")
    return lower,upper

def certify(plan,y,C,mis,*,mode="rank",sigma=.25):
    """Each of two groups spends a separately allocated error probability mis."""
    if np.isnan(y).any(): return -plan.radius,plan.radius
    yi,yj=np.asarray(y),np.asarray(y)
    # Ties and infinities allowed as observed replacements, never used for grouping.
    a,b=plan.rows_i,plan.rows_j
    i,j=row_intervals(yi[a]-plan.high[a],yi[a]-plan.low[a],C,mis,mode,sigma),row_intervals(yj[b]-plan.high[b],yj[b]-plan.low[b],C,mis,mode,sigma)
    # Undefined extended-real subtraction occurs under some infeasible
    # edit partitions with infinite replacements. Round strictly outward.
    with np.errstate(invalid="ignore"):
        dl,du=i[0]-j[1][::-1],i[1]-j[0][::-1]
    low=max(-plan.radius,float(np.min(np.where(np.isnan(dl),-np.inf,dl))))
    upper=min(plan.radius,float(np.max(np.where(np.isnan(du),np.inf,du))))
    return low,upper
