from bo_research.crkpe.gap_witness import *
import numpy as np
from scipy import __version__ as scipy_ver
from math import sqrt
f=np.array([[1.]])
r=solve_witness(f,[11],[1.],2,1.,.1,1.)
assert abs(r.width-(.1/sqrt(11)+4/11))<2e-7, r
assert r.width < width(f,np.array([11]),[1.],[11/12],2,1.,.1,1.)[0]
r0=solve_witness(f,[11],[1.],0,1.,.1,0.)
assert abs(r0.width-.1/sqrt(11))<2e-7, r0
r1=solve_witness(f,[11],[1.],10**12,1.,.1,1.)
assert r1.width==1.
assert solve_witness(f,[3],[0.],1,1.,.5,1.).width==0.
rng=np.random.default_rng(20261217)
maxrel=0.; beats=0; success=0
for j in range(48):
    m=1+j%4
    n=rng.integers(1,5,m)
    F=rng.normal(0,.45,(m,3))
    h=rng.normal(0,.45,(3,))
    C=j%int(n.sum()+2)
    B=float(1+j%3)
    L=.8
    s=.14
    lam=1+j%4
    a=solve_witness(F,n,h,C,B,s,L,lam=lam)
    z=np.repeat(F,n,axis=0)
    nn=np.ones(len(z),dtype=np.int64)
    b=solve_witness(z,nn,h,C,B,s,L,lam=lam)
    krr=n*(F@np.linalg.solve(lam*np.eye(F.shape[1])+(F.T*n)@F,h))
    upper=width(F,n,h,krr,int(C),B,s,L)[0]
    assert a.width<=upper
    maxrel=max(maxrel,abs(a.width-b.width)/(1+abs(a.width)))
    success+=int(a.solver_success)
    beats+=int(a.width+1e-7<upper)
    q=rng.normal(0,1,m)
    full=np.repeat(q/n,n)
    np.testing.assert_allclose(width(F,n,h,q,C,B,s,L),width(z,nn,h,full,C,B,s,L),atol=1e-12,rtol=1e-12)
assert maxrel<4e-6,maxrel
print("48 grouped and flattened random trials; width max relative difference",maxrel,"beats KRR",beats,"SLSQP successful",success,"SciPy",scipy_ver)

