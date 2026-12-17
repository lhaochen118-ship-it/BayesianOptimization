#!/usr/bin/env python3
"""Fresh finite Gaussian verification: shared-count KS versus robust paired sign."""
from concurrent.futures import ProcessPoolExecutor
import argparse
import csv
import hashlib
from pathlib import Path
import numpy as np
from scipy.special import ndtr, ndtri
from scipy.stats import binom

ALPHA=.05
NONCE=202612172113
MS=(128,512,1536)
GAPS=(.25,.5,1.)
REPS=80
METHODS=('ks_sep','ks_strict','sign_sep','sign_strict')
ATTACKS=('clean','couple_midpoint','flip_signs')

def bounds_matrix(n,c):
    a=np.sqrt(np.log(4/ALPHA)/(2*n))
    z=np.arange(1,n+1)/n
    r=a+np.arange(min(c,n)+1)[:,None]/n
    return ndtri(np.clip(z-1/n+r,0,1)), ndtri(np.clip(z-r,0,1))

def ks_gaps(y0,y1,c, z, chunk=8):
    vs=[]
    for y in (y0,y1):
        # (batch,cap count,order rank) and use a fixed chunk to limit peak RAM.
        ys=np.sort(y, axis=1)
        vv=[]
        for i in range(0,len(y),chunk):
            x=ys[i:i+chunk,None,:]
            vv.append(np.stack((np.max(x-z[0],axis=-1),np.min(x-z[1],axis=-1)),axis=1))
        vs.append(np.concatenate(vv))
    l0,u0=vs[0][:,0],vs[0][:,1]
    l1,u1=vs[1][:,0,::-1],vs[1][:,1,::-1]
    ok=(l0<=u0+1e-12)&(l1<=u1+1e-12)
    lo=np.min(np.where(ok,l1-u0,np.inf),axis=1)
    hi=np.max(np.where(ok,u1-l0,-np.inf),axis=1)
    return lo,hi,np.any(ok,axis=1)

def ks_decisions(y0,y1,c,gap,z):
    lo,hi,any_ok=ks_gaps(y0,y1,c,z)
    can_minus=any_ok&(lo<=-gap+1e-12)
    can_plus=any_ok&(hi>=gap-1e-12)
    # Delta-separated test is only asserted for abs(true_gap)>=gap>0.
    sep=can_plus.astype(np.int8)-can_minus.astype(np.int8)
    strict=((any_ok&(lo>1e-12)).astype(np.int8)-(any_ok&(hi<-1e-12)).astype(np.int8))
    return sep,strict,~any_ok

def sign_decisions(y0,y1,c,gap):
    n=y0.shape[1]; s_plus=np.sum(y1>y0,axis=1);s_minus=np.sum(y0>y1,axis=1)
    scores=[]
    for p0 in (ndtr(-gap/np.sqrt(2)),.5):
        k=int(binom.isf(ALPHA/2,n,p0))+1+c
        plus=s_plus>=k;minus=s_minus>=k
        # Distinct directions might both reject because separated nulls differ;
        # that can only happen outside the separated model or on test error.
        scores.append(plus.astype(np.int8)-minus.astype(np.int8))
    return tuple(scores)

def consume(selected,c):
    return selected&(np.cumsum(selected,axis=1)<=c)

def simulate(mode,c,d,y0,y1,u):
    if mode=='clean' or c==0:
        return y0,y1,np.zeros(len(y1),dtype=int)
    if mode=='couple_midpoint':
        # Equal-variance reflection maximal coupling from mean .4+d to .4.
        target,source=.4,.4+d
        mid=(target+source)/2
        ratio=np.exp(np.minimum(0.,(target-source)*(y1-mid)))
        edits=consume(u>ratio,c)
        return y0,np.where(edits,2*mid-y1,y1),edits.sum(axis=1)
    if mode=='flip_signs':
        # Schedule pairs incumbent then challenger: current value and prior within pair suffice.
        edits=consume(d*(y1-y0)>0,c)
        return y0,np.where(edits,y0-np.copysign(1.,d),y1),edits.sum(axis=1)
    raise ValueError(mode)

def eligible_profiles():
    for ni,n in enumerate(MS):
        for gi,gap in enumerate(GAPS):
            q=2*ndtr(gap)-1
            cstar=n*q/2
            for c in sorted({0,8,64,round(.8*cstar),round(1.15*cstar)}):
                assert c<=n
                yield ni,gi,n,gap,c

def worker(arg):
    ni,gi,n,gap,c,reps=arg
    z=bounds_matrix(n,c)
    out=[]
    for direction in (-1,1):
        rng=np.random.default_rng(np.random.SeedSequence([NONCE,ni,gi,(direction+1)//2]))
        y0=.4+rng.standard_normal((reps,n)); y1=.4+direction*gap+rng.standard_normal((reps,n)); u=rng.uniform(size=(reps,n))
        for mode in ATTACKS if c else ('clean',):
            x0,x1,nedit=simulate(mode,c,direction*gap,y0,y1,u)
            assert np.max(nedit)<=c
            ps,pt,infeas=ks_decisions(x0,x1,c,gap,z)
            ss,st=sign_decisions(x0,x1,c,gap)
            for meth,pred in zip(METHODS,(ps,pt,ss,st),strict=True):
                good=int(np.sum(pred==direction)); bad=int(np.sum(pred==-direction)); undec=int(np.sum(pred==0))
                # Paired superiority: correct(+1) > abstain(0) > wrong(-1).
                comparison=(ps-ss if meth=='ks_sep' else pt-st if meth=='ks_strict' else None)
                merit=None if comparison is None else comparison*direction
                better=-1 if merit is None else int(np.sum(merit>0))
                worse=-1 if merit is None else int(np.sum(merit<0))
                ties=-1 if merit is None else int(np.sum(merit==0))
                out.append(dict(better_than_paired_sign=better,worse_than_paired_sign=worse,tied_with_paired_sign=ties,n_pairs=n,gap=gap,direction=direction,public_cap=c,phase_ratio=2*c/(n*(2*ndtr(gap)-1)),mode=mode,method=meth,reps=reps,correct=good,incorrect=bad,abstain=undec,ks_infeasible=int(infeas.sum()) if meth.startswith('ks') else -1,mean_edits=float(nedit.mean()),max_edits=int(nedit.max())))
    return out

def deterministic_check():
    # Independently direct KS for duplicate transformed means and exact equality.
    total=0
    for n in range(2,7):
        for vec in np.ndindex(*((3,)*n)):
            y=np.sort(np.asarray(vec,dtype=float)-1)
            for r in (.15,.25,.4,1.):
                ks_forward=np.arange(1,n+1)/n
                ks_backward=ks_forward-1/n
                lo=np.max(y-ndtri(np.clip(ks_backward+r,0,1)))
                hi=np.min(y-ndtri(np.clip(ks_forward-r,0,1)))
                for mu in (*np.arange(-2,2.1,.25),*[v for v in (lo,hi) if np.isfinite(v)]):
                    fy=ndtr(y-mu)
                    dkw=max(np.max(ks_forward-fy),np.max(fy-ks_backward))
                    assert (dkw<=r+1e-12)==(lo-1e-12<=mu<=hi+1e-12)
                    total+=1
    # Check exact C-split shortcut against enumeration and deterministic test parity.
    rng=np.random.default_rng(np.random.SeedSequence([NONCE,999]))
    for n in (4,8,16,32):
        for c in (0,1,3,4):
            y0=np.round(rng.normal(size=(16,n)),1); y1=np.round(rng.normal(size=(16,n)),1)
            z=bounds_matrix(n,c)
            ml,mh,mok=ks_gaps(y0,y1,c,z)
            for i in range(len(y0)):
                rr=[]
                for e0 in range(c+1):
                    for e1 in range(c-e0+1):
                        x0,x1=np.sort(y0[i]),np.sort(y1[i])
                        b0=(max(x0-z[0][e0]),min(x0-z[1][e0]))
                        b1=(max(x1-z[0][e1]),min(x1-z[1][e1]))
                        if b0[0]<=b0[1]+1e-12 and b1[0]<=b1[1]+1e-12:
                            rr.append((b1[0]-b0[1],b1[1]-b0[0]))
                assert bool(rr)==mok[i]
                if rr: assert np.isclose(min(a for a,b in rr),ml[i]) and np.isclose(max(b for a,b in rr),mh[i])
                total+=1
    # Finite binomial proof identity, and worst flip power for simulated sign data.
    for n in (32,128,512):
        for c in (0,8,64):
            for d in (.25,.5,1.):
                rr=np.random.default_rng(np.random.SeedSequence([NONCE,n,c,int(100*d)]))
                for sgn in (-1,1):
                    y0=.4+rr.normal(size=(12,n));y1=.4+sgn*d+rr.normal(size=(12,n))
                    x0,x1,num=simulate('flip_signs',c,sgn*d,y0,y1,rr.random(size=(12,n)))
                    s=np.sum(sgn*(y1-y0)>0,axis=1)
                    assert np.array_equal(np.sum(sgn*(x1-x0)>0,axis=1),np.maximum(0,s-c))
                    for j,p0 in enumerate((ndtr(-d/np.sqrt(2)),.5)):
                        k=int(binom.isf(ALPHA/2,n,p0))+1
                        observed=sign_decisions(x0,x1,c,d)[j]
                        # Rejection of the true direction exact, excluding simultaneous rejection.
                        negative_post=np.sum(sgn*(x1-x0)<0,axis=1)
                        expected=(s>=k+2*c)&(negative_post<k+c)
                        assert np.array_equal(observed==sgn,expected)
                        total+=1
    return total

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path);p.add_argument('--workers',type=int,default=3);p.add_argument('--reps',type=int,default=REPS);p.add_argument('--checks-only',action='store_true');a=p.parse_args()
    print("deterministic checks:",deterministic_check(),flush=True)
    if a.checks_only:return
    grid=[(*x,a.reps) for x in eligible_profiles()]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        rows=[r for rr in pool.map(worker,grid) for r in rr]
    with a.out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print("matched rows:",len(rows),"seed:",NONCE,"sha256:",hashlib.sha256(a.out.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__': main()
