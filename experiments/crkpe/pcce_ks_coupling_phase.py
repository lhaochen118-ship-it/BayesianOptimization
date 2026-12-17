#!/usr/bin/env python3
"""Supplement: exact coupling phase-bound checks and Gaussian tie control."""
from concurrent.futures import ProcessPoolExecutor
import csv
from pathlib import Path
import numpy as np
from scipy.special import ndtr
from scipy.stats import binom,beta
from pcce_ks_shared_budget_trial import bounds_matrix,ks_decisions,sign_decisions,simulate
NONCE=202612172127
B=3000
B0=500
N=(128,512,1536)
GAPS=(.25,.5,1.)
RATIOS=(.80,.98,1.,1.02,1.15)

def interval(k,n,alpha=.05):
    return (0. if k==0 else beta.ppf(alpha/2,k,n-k+1),
            1. if k==n else beta.ppf(1-alpha/2,k+1,n-k))

def coupled(arg):
    i,j,n,d=arg
    rng=np.random.default_rng(np.random.SeedSequence([NONCE,i,j]))
    a=.4-d;b=.4+d;mid=.4
    x=a+rng.standard_normal((B,n));u=rng.uniform(size=(B,n))
    mismatch=u>np.exp(np.minimum(0.,(b-a)*(x-mid)))
    y=np.where(mismatch,2*mid-x,x)
    s=mismatch.sum(axis=1);ii=np.cumsum(mismatch,axis=1)
    q=2*ndtr(d)-1
    assert abs(np.mean(y)-b)<.02 and abs(np.std(y)-1)<.03
    for rho in RATIOS:
        c=round(rho*n*q/2)
        # Alternating minimal merge, then each path reverts to original clean values.
        even=mismatch&(ii<=2*c)&(ii%2==0)
        odd=mismatch&(ii<=2*c)&(ii%2==1)
        z0=np.where(odd,y,x);z1=np.where(even,x,y)
        assert np.all(np.sum(z0!=x,axis=1)<=c) and np.all(np.sum(z1!=y,axis=1)<=c)
        match=np.all(z0==z1,axis=1)
        assert np.array_equal(match,s<=2*c)
        k=int(match.sum()); p=float(binom.cdf(2*c,n,q))
        low,high=interval(k,B,.05/(len(N)*len(GAPS)*len(RATIOS)))
        yield dict(n_pairs=n,gap=d,cap=c,phase_ratio=rho,phase_ratio_actual=2*c/(n*q),reps=B,match=k,exact_match=p,match_lo=low,match_hi=high,in_simultaneous_interval=int(low<=p<=high),minimax_error_lower=p/2)

def strict_null(arg):
    i,n,c=arg
    rng=np.random.default_rng(np.random.SeedSequence([NONCE,10,i]))
    y0=.4+rng.normal(size=(B0,n));y1=.4+rng.normal(size=(B0,n));u=rng.uniform(size=(B0,n))
    z=bounds_matrix(n,c)
    rows=[]
    for d in (-1,1):
        # Artificial directional edit at equal true means; "flip_signs" depends only on ordering.
        x0,x1,_=simulate('flip_signs',c,d,y0,y1,u)
        k,_=ks_decisions(x0,x1,c,.01,z)[1:]
        s=sign_decisions(x0,x1,c,0.)[1]
        for name,stat in [('ks_strict',k),('sign_strict',s)]:
            fail=int(np.sum(stat!=0))
            lo,up=interval(fail,B0)
            rows.append(dict(n_pairs=n,cap=c,target_dir=-d,method=name,reps=B0,false_switch=fail,proportion=fail/B0,ci_lo=lo,ci_hi=up))
    return rows

def couple_list(arg): return list(coupled(arg))

def write(name,rows):
    with Path(name).open('w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)

if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex:
        rows=[r for z in ex.map(couple_list,[(i,j,n,d) for i,n in enumerate(N) for j,d in enumerate(GAPS)]) for r in z]
        write('pcce_ks_coupling_phase.csv',rows)
        null=[r for z in ex.map(strict_null,[(i,n,c) for i,n in enumerate(N) for c in (0,8,64)]) for r in z]
        write('pcce_ks_strict_null.csv',null)
    print(len(rows),sum(r['in_simultaneous_interval'] for r in rows),len(null),NONCE)
