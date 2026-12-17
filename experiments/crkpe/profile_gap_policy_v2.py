import numpy as np
from time import perf_counter
from bo_research.crkpe.gap_policy_v2 import choose_envelope_design
from bo_research.crkpe.prototype import factor_kernel,epoch_lambda
rng=np.random.default_rng(61982)
ts=[];sr=[];accepted=0;checks=[]
for k in (8,32):
 for n in (256,8192):
  for kind in ('rbf','matern32','identity'):
   x=np.sort(rng.uniform(size=k));d=abs(x[:,None]-x)/.2
   F=factor_kernel(np.exp(-d*d/2) if kind=='rbf' else (1+np.sqrt(3)*d)*np.exp(-np.sqrt(3)*d) if kind=='matern32' else np.eye(k))
   for cap in (0,8,64):
    lam=epoch_lambda(n,cap,.25)
    t=perf_counter()
    z=choose_envelope_design(F,np.arange(k),n,lam,B=1.5,sigma=.25,q=4.,L=3.,C_cap=cap)
    elapsed=perf_counter()-t
    ts.append(elapsed); sr.append(z.score_gap/z.score_mvr)
    if z.selected_name=='gap':
        accepted+=1
        checks.append(z.worst_all_gap/z.ceiling_ref)
        assert z.score_gap<z.score_mvr and z.worst_all_gap<z.ceiling_ref
    print(k,n,kind,cap,z.selected_name,z.n_moves,round(sr[-1],5),round(elapsed,5),flush=True)
imaxs=[t for i,t in enumerate(ts) if i>=27]
print(dict(fixtures=len(ts),accepted=accepted,best=min(sr),median=float(np.median(sr)),max_s=max(ts),p95_worst_k32_n8192=float(np.quantile(imaxs,.95)),ceil_max=max(checks)))

