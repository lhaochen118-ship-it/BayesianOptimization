#!/usr/bin/env python3
"""Scalar fixed-n residual confidence inversion diagnostic; no BO run."""
import csv, itertools, math, sys
import numpy as np
from scipy.integrate import quad
from scipy.special import logsumexp, ndtr

NONCE=202612172258
R=256
LAM=np.array([.125,.25,.5,1.])
B=(1.,2.,8.,16.)

def mgf(b,u):
    return np.exp(u*u/2)*(ndtr(b-u)-ndtr(-b-u))+ndtr(-b)*(np.exp(b*u)+np.exp(-b*u))

def checks():
    n=0
    for b,u in itertools.product((.1,.5,1.,2.,8.),(-2.,-.13,0.,.49,1.9)):
        z=quad(lambda x: math.exp(u*x-x*x/2)/math.sqrt(2*math.pi),-b,b)[0]
        z+=(math.exp(-b*u)+math.exp(b*u))*float(ndtr(-b))
        assert np.isclose(mgf(b,u),z,rtol=1e-12);n+=1
    raw=np.array([-2.,-.6,.2,.7,2.])
    w=np.array([.3,-.2,0.,2.,-1.])
    for b,c,extra in itertools.product((.5,1.,2.),range(4),range(3)):
        z=w*np.clip(raw,-b,b)
        ans=sum(z)-sum(sorted(b*abs(w)+z,reverse=True)[:c+extra])
        def edit(vals, count):
            for ix in itertools.combinations(range(len(vals)),min(len(vals),count)):
                s=vals.copy()
                s[list(ix)]=-b*abs(w[list(ix)])
                yield s
        brute=min(sum(tape) for alt in edit(z,extra) for tape in edit(alt,c))
        assert abs(ans-brute)<1e-11;n+=1
    return n

def grid():
    for ni,n in enumerate((256,1024,4096)):
        for hi,h in enumerate((0.,.25,.5)):
            rng=np.random.default_rng(np.random.SeedSequence([NONCE,ni,hi]))
            x=np.sort(rng.standard_normal((R,n))+h,axis=1)[:,::-1]
            for b in B:
                s=np.clip(x,-b,b)
                for c in (0,8,64):
                    k=min(2*c,n)
                    worst=s[:,k:].sum(axis=1)-k*b
                    ev=logsumexp(worst[:,None]*LAM-n*np.log(mgf(b,LAM)),axis=1)-math.log(len(LAM))
                    yield (n,h,b,c,R,int((ev>=math.log(20)).sum()))
if __name__=='__main__':
    print("deterministic checks:",checks(),file=sys.stderr)
    w=csv.writer(sys.stdout);w.writerow("n standard_shift score_bound cap replicates correct_or_null_certificates".split());w.writerows(grid())
