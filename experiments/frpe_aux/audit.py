import sys, itertools, numpy as np
sys.path.insert(0,"src"); sys.path.insert(0,"experiments")
from bo_research.frpe.median_variant import _bias_table, _knapsack_max
from scipy.stats import beta as B, norm
rng=np.random.default_rng(1)
# (a) knapsack vs brute force
bad=0
for _ in range(300):
    k=rng.integers(1,4); C=int(rng.integers(1,5))
    g=[np.concatenate([[0],np.cumsum(rng.random(C))]) for _ in range(k)]
    if rng.random()<.3: g[0][-1]=np.inf
    bf=max(sum(g[a][c[a]] for a in range(k)) for c in itertools.product(range(C+1),repeat=k) if sum(c)<=C)
    bad+= not np.isclose(bf,_knapsack_max(g,C))
print("knapsack mismatches",bad)
# (b) MC bias-bound check at loose levels: replace c values by +big, shift of median vs clean median
viol=0; N=20000; n=41; c=3; sig=1.0; m=21
tau=B.ppf(1-0.05,m,m)-0.5; bt=_bias_table(n,c,sig,tau,0.05)
for _ in range(N):
    e=rng.standard_normal(n); med0=np.median(e)
    ec=e.copy(); ec[np.argsort(e)[:c]]=50.0   # worst: move c lowest to top
    viol+= abs(np.median(ec)-med0)>bt[c]
print("bias bound violation rate", viol/N, "(allowed <= ~0.10)")
# (c) hybrid accounting + (d) paired f
import frpe_finite_screen as m_
r=m_.run_cell(("HYB[FC0+Med,rho=0.25,rc=5]",32,1,"rbf",20000,8,0.5,"plateau_target",3))
print("n_cert",r["hyb_n_cert"],"<= budget",int(min(0.25*20000,2*5*20000**.5)))
X,K=m_.arms_kernel(32,1,"rbf"); f1=m_.rkhs_objective(K,m_.stream(3,11)); f2=m_.rkhs_objective(K,m_.stream(3,11)); print("paired f identical",np.allclose(f1,f2))
