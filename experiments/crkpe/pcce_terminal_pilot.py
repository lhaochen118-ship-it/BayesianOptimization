"""PCCE-R equal-budget conditional terminal experiment. No legacy benchmarks rerun."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import product
from math import comb
import argparse, copy, hashlib, json, sys
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from bo_research.crkpe.pcce import RobustLeader
from bo_research.crkpe.clip_kcw_oful import ClipKCWOFUL
from bo_research.corruption.count_protocol import CountEnv,NoiseTape,Strike,AdversaryQA,AdversaryVA
CFG=dict(seeds=list(range(17620,17632)),horizons=[639,1023],caps=[4,16],
         attacks=["clean","lateQA","lateVA"],K=16,suffix=128,sigma=.25,B=1.5,delta=.1,
         kernel="matern32",source="bb271753054ff17c3d5120fe9281b22052504e2a",
         note="Synthetic discovery only. Primary R2 (certified switch) vs stock PCCE-R. M2/M4 mandatory point-estimator ablations; R4 wider-shortlist variant. Gate: >=10% reduction mean terminal simple regret, <=5% relative increase in mean cumulative vs stock; paired cluster upper CI <0 on terminal difference, separate clean/QA/VA and horizon. No global best certificate. No G3.")
def problem(seed,K):
    rng=np.random.default_rng([20261217,seed]); x=np.sort(rng.uniform(size=K))
    dist=3**.5*np.abs(x[:,None]-x[None,:])/.2; gram=(1+dist)*np.exp(-dist)
    ids=rng.choice(K,max(4,K//4),replace=False); alpha=np.zeros(K);alpha[ids]=rng.normal(size=len(ids))
    f=gram@alpha;f*=1.5/np.sqrt(alpha@f)
    return gram,f
class QA(AdversaryQA):
    def __init__(self,start,top):self.start,self.top=start,top
    def decide(self,ctx):
        return Strike("replace",-.5) if ctx.t>self.start and ctx.arm in self.top else None
class VA(AdversaryVA):
    def __init__(self,start,top):self.start,self.top=start,top
    def decide(self,ctx):
        return Strike("replace",float(np.clip(ctx.y_clean-.75,-1.5,1.5))) if ctx.t>self.start and ctx.arm in self.top and ctx.eps_t>=0 else None
def shortlist(p,k):
    F=p.F;A=F[p.active];V=max(p.sigma**2,1e-6)*np.eye(F.shape[1])+F.T@(p.n_hist[:,None]*F)
    L=np.linalg.cholesky(V);mu=A@np.linalg.solve(L.T,np.linalg.solve(L,F.T@p.y_hist))
    inc=int(p.recommend());return list(dict.fromkeys([inc]+[int(p.active[j]) for j in np.argsort(-mu,kind="stable")]))[:k]
@lru_cache(None)
def rank(n,k,delta):
    # largest 1-index r satisfying two sided coverage across all k finalists
    r=0;tail=0
    for j in range(n):
        tail+=comb(n,j)
        if tail/2**n>delta/(2*k): break
        r=j+1
    return r
def bounds(x,r,e):
    j=r-1-e
    if j<0:return -np.inf,np.inf
    return x[j],x[-1-j]
def test_pair(x,y,cap,k,delta=.1):
    r=rank(len(x),k,delta);s=rank(len(y),k,delta)
    # x challenger vs y incumbent. At most cap gross replacements shared.
    return min(bounds(x,r,e)[0]-bounds(y,s,cap-e)[1] for e in range(cap+1))
def decisions(xs,ids,cap):
    vals=[np.sort(np.array(a,dtype=float)) for a in xs]
    winner=int(np.argmax([np.median(x) for x in vals]));k=len(ids);inc=ids[0]
    switch=winner!=0 and test_pair(vals[winner],vals[0],cap,k)>0
    return ids[winner],ids[winner] if switch else inc,bool(switch)
def run(job):
    seed,T,cap,attack=job;K=CFG["K"];gram,f=problem(seed,K)
    tape=NoiseTape(np.random.default_rng([20261217,seed,352]).normal(0,.25,T))
    split=T-CFG["suffix"]; top=set(map(int,np.argsort(-f,kind="stable")[:K//4]))
    def makeenv():return CountEnv(f,tape,C_actual=0 if attack=="clean" else cap,adversary=None if attack=="clean" else (QA if attack=="lateQA" else VA)(split,top))
    qw=dict(B=1.5,delta=.1,C_cap=cap)
    R=RobustLeader(gram,.25,T,exponent=.25,**qw); CW=ClipKCWOFUL(gram,.25,T,**qw)
    r_env=makeenv();cw_env=makeenv()
    def run_range(p,env,rounds):
        for t in rounds:
            a=p.select(t);p.observe(a,env.query(t,a))
    run_range(R,r_env,range(1,split+1))
    def digest(env):
        ar=np.array([e.arm for e in env.audit],dtype="<i4");ys=np.array([e.y for e in env.audit],dtype="<f8")
        return hashlib.sha256(ar.tobytes()+ys.tobytes()).hexdigest()
    base_digest=digest(r_env); out=dict(seed=seed,T=T,cap=cap,attack=attack,tape=tape.sha256(),prefix=base_digest,methods={})
    def record(name,env,arm,extra=None):
        env.check_model()
        if len(env.audit)!=T:raise RuntimeError("wrong total budget")
        d=dict(rec=int(arm),simple=float(max(f)-f[arm]),cumulative=float(sum(max(f)-f[e.arm] for e in env.audit)/T),used=env.used)
        if extra:d.update(extra)
        out["methods"][name]=d
    inc=R.recommend()
    for nshort in (2,4):
        ids=shortlist(R,nshort);k=len(ids);env=copy.deepcopy(r_env)
        assert digest(env)==base_digest
        xs=[[] for _ in ids]
        for t in range(split+1,T+1):
            j=(t-split-1)%k;xs[j].append(env.query(t,ids[j]))
        point,rec,sw=decisions(xs,ids,cap)
        info=dict(inc=int(inc),shortlist=ids,best_in_shortlist=bool(int(np.argmax(f)) in ids))
        record(f"M{nshort}",env,point,info)
        record(f"R{nshort}",env,rec,dict(**info,switched=sw,unsafe_switch=bool(sw and f[rec]<f[inc]-1e-12)))
    run_range(R,r_env,range(split+1,T+1));run_range(CW,cw_env,range(1,T+1))
    record("PCCE",r_env,R.recommend());record("CW",cw_env,CW.recommend())
    out["policy_failures"]=int(R.failures+CW.failures)
    out["epoch_failures"]=sum(not np.all((ep["lower"]<=f[ep["active_prev"],None]-f[ep["active_prev"]][None,:]+1e-10)&(ep["upper"]>=f[ep["active_prev"],None]-f[ep["active_prev"]][None,:]-1e-10)) for ep in R.epochs)
    return out
def main():
    cli=argparse.ArgumentParser();cli.add_argument("--out",type=Path,required=True);cli.add_argument("--workers",type=int,default=2);args=cli.parse_args()
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/"manifest.json").write_text(json.dumps(CFG,indent=2)+"\n")
    jobs=list(product(CFG["seeds"],CFG["horizons"],CFG["caps"],CFG["attacks"]))
    with ProcessPoolExecutor(max_workers=args.workers) as pool,(args.out/"raw.jsonl").open("x") as fp:
        for row in pool.map(run,jobs,chunksize=1):fp.write(json.dumps(row,separators=(",",":"))+"\n");fp.flush()
if __name__=="__main__":main()
