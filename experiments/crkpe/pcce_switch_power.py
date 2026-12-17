#!/usr/bin/env python3
"""Exact fixed-horizon comparison; outputs rows as CSV to stdout. No SciPy deps."""
import csv
import math
import sys
P=(.55,.65,.75,.90,.98)

def tails(n,p):
    assert 0<p<1
    mode=min(n,int((n+1)*p)); mass=[0.]*(n+1); mass[mode]=1.
    for i in range(mode,n): mass[i+1]=mass[i]*(n-i)/(i+1)*p/(1-p)
    for i in range(mode,0,-1): mass[i-1]=mass[i]*i/(n-i+1)*(1-p)/p
    norm=math.fsum(mass); accum=0.; out=[0.]*(n+2)
    for i in reversed(range(n+1)):
        accum+=mass[i];out[i]=min(1.,accum/norm)
    return out

def loge(n,s):
    a=[s*math.log(2*q)+(n-s)*math.log(2*(1-q)) for q in P]
    h=max(a);return h+math.log(sum(math.exp(x-h) for x in a)/len(a))

def grid():
    for n in (32,64,128,256,512,1024):
        t0=tails(n,.5)
        for alpha in (.05,.05/(24*23)):
            ke=next((s for s in range(n+1) if loge(n,s)>=-math.log(alpha)),n+1)
            kb=next(s for s in range(n+2) if t0[s]<=alpha)
            for p in (.65,.75):
                t=tails(n,p)
                for c in (0,8,64):
                    yield [n,alpha,p,c,ke,kb,t0[ke],t0[kb],t[min(n+1,ke+2*c)],t[min(n+1,kb+2*c)]]
if __name__=="__main__":
    rows=list(grid());assert len(rows)==72
    r=next(r for r in rows if r[:4]==[256,.05,.65,8]);assert r[4:6]==[154,142] and .344<r[8]<.345 and .877<r[9]<.879
    w=csv.writer(sys.stdout);w.writerow("pairs alpha clean_positive_prob cap mixture_clean_cutoff binom_clean_cutoff null_tail_at_mixture_cutoff null_tail_at_binom_cutoff worst_power_mix worst_power_binom".split());w.writerows(rows)
