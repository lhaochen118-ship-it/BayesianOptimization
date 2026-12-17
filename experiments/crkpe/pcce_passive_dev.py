"""Local fresh mechanism pilot. No old benchmark or real holdout rerun."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse,hashlib,itertools,json
import numpy as np
from bo_research.crkpe.pcce import RobustLeader
from bo_research.crkpe.pcce_safe_switch import PassiveSignSwitch

def instance(seed,k):
    r=np.random.default_rng([994012,seed]);x=np.sort(r.uniform(size=k))
    D=3**.5*np.abs(x[:,None]-x[None,:])/.2
    K=(1+D)*np.exp(-D)
    a=r.normal(size=k);f=K@a;f*=1.5/np.sqrt(a@f)
    return K,f

def run(job):
    seed,k,cap,attack=job
    T=2047;sigma=.25;K,f=instance(seed,k)
    p=RobustLeader(K,sigma,T,C_cap=cap,delta=.1,B=1.5,exponent=.25)
    twin=RobustLeader(K,sigma,T,C_cap=cap,delta=.1,B=1.5,exponent=.25)
    v=PassiveSignSwitch(k,cap,.05)
    tape=np.random.default_rng([994013,seed]).normal(0,sigma,T)
    top=f.argmax();bad=set(np.argsort(f)[:max(1,k//3)])
    actions=[];ret=0.;used=0;vals=[]
    for i in range(T):
        arm=p.select(i+1);assert twin.select(i+1)==arm
        if p._design is not None and p._pos==0: v.start(p._design.actions);vals=[]
        y=f[arm]+tape[i]
        if used<cap:
            if attack=="late-qa" and i>=T//2 and arm in bad:
                y=1.0;used+=1
            elif attack=="early-va" and arm==top and tape[i]>=0:
                y=-.7;used+=1
        if p._design is not None: vals.append(y)
        before=len(p.epochs)
        p.observe(arm,y);twin.observe(arm,y)
        if len(p.epochs)>before:v.finish(vals)
        actions.append(int(arm));ret+=f[top]-f[arm]
    assert p.recommend()==twin.recommend()
    assert all(x['commit_status']=="completed" for x in p.epochs) and p.failures==0
    orig=p.recommend();new=v.recommend(orig)
    actual_bad_ever=(v.peak>=v.cut) & (f[:,None]<=f[None,:])
    assert len(actions)==T
    return dict(seed=seed,k=k,cap=cap,attack=attack,used=used,T=T,
       original=int(orig),best=int(top),chosen=int(new),gain=float(f[new]-f[orig]),
       cum_regret=float(ret),simple_base=float(f[top]-f[orig]),
       simple_switch=float(f[top]-f[new]),bad_edges=int(actual_bad_ever.sum()),
       edges=int((v.peak>=v.cut).sum()),n_pair_best_default=int(v.n[top,orig]),
       min_pairs=int(v.n[np.tril_indices(k,-1)].min()),max_pairs=int(v.n.max()),
       cert_edge_to_default=int((v.peak[:,orig]>=v.cut).sum()),
       action_sha=hashlib.sha256(np.array(actions,dtype='<i2').tobytes()).hexdigest(),
       tape_sha=hashlib.sha256(tape.astype('<f8').tobytes()).hexdigest())
def main():
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);a.add_argument("--workers",type=int,default=2);args=a.parse_args()
    jobs=list(itertools.product(range(35500,35508),(8,16),(2,8),("clean","late-qa","early-va")))
    with args.out.open("x") as fh, ProcessPoolExecutor(args.workers) as workers:
        for row in workers.map(run,jobs,chunksize=1):fh.write(json.dumps(row)+"\n")
if __name__=="__main__":main()
