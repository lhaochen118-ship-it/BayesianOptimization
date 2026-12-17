"""S11 for the forced-support PCCE-RF branch with independent seed stream."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
import json
import math
from pathlib import Path
import sys
import numpy as np
from scipy.stats import beta

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from bo_research.crkpe.recycle import RecycledLeader
from bo_research.corruption.count_protocol import CountEnv, NoiseTape
from run_smoke_gates import EarlyQA, PositiveVA

def test_profile(job):
    name,kind,actual,ix=job
    rng=np.random.default_rng([20261217,2702,ix])
    K=np.eye(4); B=1.5; v=rng.normal(size=4); f=B*v/np.linalg.norm(v)
    p=RecycledLeader(K,.25,127,B=B,C_cap=8,exponent=.25)
    best=int(np.argmax(f))
    adv=EarlyQA(best,-p.L) if kind=="qa" else PositiveVA(best,p.L) if kind=="va" else None
    env=CountEnv(f,NoiseTape(rng.normal(0,.25,127)),C_actual=actual,adversary=adv)
    for t in range(1,128):
        arm=p.select(t); p.observe(arm,env.query(t,arm))
    env.check_model()
    covered=[]
    for e in p.epochs:
        if "lower" not in e: continue
        fs=f[e["active_prev"]]; target=fs[:,None]-fs[None,:]
        covered.append(bool(np.all(e["lower"]<=target+1e-10) and np.all(e["upper"]>=target-1e-10)))
    assert all(w["forced"] <= w["full"]+1e-10 for w in p.width_diag)
    assert all(g["r_max"] <= g["bound"]+1e-10 for g in p.guards)
    return name, bool(all(covered)) if covered else None, int(p.failures), bool(best in p.active), env.used

def main():
    ap=ArgumentParser();ap.add_argument("--workers",type=int,default=2);ap.add_argument("--out",type=Path,required=True)
    a=ap.parse_args()
    profiles=[("clean_at_cap","clean",0),("qa_at_cap","qa",8),("va_at_cap","va",8),("va_below_cap","va",3)]
    jobs=[(*kind,j) for kind in profiles for j in range(512)]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        rows=list(pool.map(test_profile,jobs,chunksize=8))
    out={}
    for name,*_ in profiles:
        rs=[r for r in rows if r[0]==name];n=sum(r[1] is not None for r in rs);bad=sum(r[1] is False for r in rs)
        ub=float(beta.ppf(.95,bad+1,n-bad)) if bad<n else 1.
        out[name]=dict(n=n,joint_failures=bad,joint_failure_CP95_upper=ub,engine_failures=sum(r[2] for r in rs),
                       opt_lost=sum(not r[3] for r in rs),total_edits=sum(r[4] for r in rs))
        assert n==512 and ub<=.15 and not out[name]["engine_failures"] and not out[name]["opt_lost"],out
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open("x") as f: f.write(json.dumps(dict(S11=out),indent=2)+"\n")
if __name__=="__main__": main()
