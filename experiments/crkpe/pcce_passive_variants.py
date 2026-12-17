"""Second development regime and two schedule-preserving variants, separate evidence."""
import argparse,hashlib,itertools,json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from bo_research.crkpe.pcce import RobustLeader
from bo_research.crkpe.pcce_safe_switch import PassiveSignSwitch

def run(job):
    seed,cap,shape,attack=job
    rg=np.random.default_rng([918135,seed]);k=8;T=4095;sigma=.14
    x=np.arange(k)/(k-1);d=3**.5*np.abs(x[:,None]-x[None,:])/.21
    K=(1+d)*np.exp(-d)
    # Two close latent competitors: linear combination of nearby or separated
    # kernel sections constructed and normalized via exact RKHS norm.
    ids=rg.permutation(k);u=int(ids[0])
    bidx=np.arange(k);v=int(bidx[np.argmax(np.where(bidx!=u,-abs(bidx-u) if shape=="nearby" else abs(bidx-u),-100))])
    w=np.zeros(k);w[u]=1;w[v]=.94
    w+=rg.normal(0,.007,k);f=K@w*(1.30/np.sqrt(w@K@w))
    p=RobustLeader(K,sigma,T,C_cap=cap,B=1.5,delta=.1)
    e=PassiveSignSwitch(k,cap);ee=PassiveSignSwitch(2,cap);pair=None
    eps=np.random.default_rng([918136,seed]).normal(0,sigma,T)
    hi=int(f.argmax());used=0;ys=[];ids2=None;act=[]
    for t in range(T):
        if t==511:
            orig=p.recommend()
            q=(p.y_hist/(p.n_hist+1e-12)).copy()
            q[p.n_hist<2]=-np.inf;q[orig]=-np.inf
            if np.isfinite(q).any():pair=(orig,int(np.argmax(q)))
        a=p.select(t+1);act.append(a)
        if p._design is not None and p._pos==0:
            ds=p._design.actions;e.start(ds);ys=[]
            if pair is not None:
                keep=(ds==pair[0])|(ds==pair[1])
                ids2=np.flatnonzero(keep)
                if ids2.size:ee.start((ds[keep]==pair[1]).astype(int))
        y=f[a]+eps[t]
        if attack=="late-va" and used<cap and t>=511 and a==hi and eps[t]>=0:
            used+=1;y-=.9
        if p._design is not None:ys.append(y)
        b=len(p.epochs);p.observe(a,y)
        if len(p.epochs)>b:
            e.finish(ys)
            if ids2 is not None and ids2.size:ee.finish(np.asarray(ys)[ids2])
    assert not p.failures
    orig=int(p.recommend());out=e.recommend(orig);chain=e.chain_recommend(orig);focus=orig
    if pair is not None and orig in pair:focus=pair[ee.recommend(pair.index(orig))]
    errs=(e.peak>=e.cut)&(f[:,None]<=f[None,:])
    focuserr=0
    if pair:
        fv=f[list(pair)];focuserr=int(((ee.peak>=ee.cut)&(fv[:,None]<=fv[None,:])).sum())
    return dict(seed=seed,cap=cap,shape=shape,attack=attack,used=used,best=hi,original=orig,
        direct=out,chain=chain,focus=focus,wrong=int(f[hi]>f[orig]),simple_base=float(f[hi]-f[orig]),
        gains=[float(f[ix]-f[orig]) for ix in (out,chain,focus)],N_pair_best_default=int(e.n[hi,orig]),
        n_focus=int(ee.n[0,1]),focus_contains_default=int(pair is not None and orig in pair),
        false_edge=int(errs.sum()),false_focus=focuserr,action_sha=hashlib.sha256(np.array(act,dtype='<i2').tobytes()).hexdigest())
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);ar=a.parse_args()
    jobs=list(itertools.product(range(36500,36508),(2,8),("nearby","separated"),("clean","late-va")))
    with ar.out.open("x") as fh,ProcessPoolExecutor(2) as pool:
        for row in pool.map(run,jobs):fh.write(json.dumps(row)+"\n")
