"""Exploratory regret study separate from CR1's signed-width gate. No holdout claim."""
import argparse
import hashlib
import itertools
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"src"))
from bo_research.crkpe.pcce import PCCE, RobustLeader
from bo_research.crkpe.prototype import CRKPE
from bo_research.crkpe.clip_kcw_oful import ClipKCWOFUL
from bo_research.corruption.count_protocol import CountEnv, NoiseTape, AdversaryQA, AdversaryVA, Strike
from run_pilot import B, SIGMA, DELTA, NU, ATTACKS, make_instance, PilotQA, PilotVA

class HiddenVA(AdversaryVA):
    def __init__(self,top):
        self.top=top
    def decide(self,ctx):
        if ctx.arm in self.top and ctx.eps_t>=0:
            return Strike("replace",ctx.y_clean-.75)
        return None

def run(job):
    tier,kernel,T,cap,seed,attack,arms=job
    K,f=make_instance(kernel,seed,arms)
    noise=np.random.default_rng([20261217,seed,918]).normal(0,SIGMA,T)
    L=B+SIGMA*math.sqrt(2*math.log(4*T/DELTA))
    top_set=set(map(int,np.argsort(-f,kind="stable")[:max(1,arms//4)]))
    cfg=dict(B=B,delta=DELTA,C_cap=cap)
    d=1/(2*NU[kernel]+1)
    if tier=="pcce":
        policies={"CW":ClipKCWOFUL(K,SIGMA,T,**cfg),
                  "MVR":CRKPE(K,SIGMA,T,mode="signed",exponent=d,**cfg),
                  "PCCE":PCCE(K,SIGMA,T,exponent=d,direct_v0=True,**cfg)}
    elif tier=="leader":
        policies={"R":RobustLeader(K,SIGMA,T,exponent=d,**cfg)}
    elif tier=="stealth":
        policies={"CW":ClipKCWOFUL(K,SIGMA,T,**cfg),
                  "R":RobustLeader(K,SIGMA,T,exponent=d,**cfg)}
    else:
        raise ValueError("unknown tier")
    actual=0 if attack=="clean" else cap
    fstar=f.max()
    result=dict(kernel=kernel,T=T,cap=cap,seed=seed,attack=attack,arms=arms,tape_sha=hashlib.sha256(noise.tobytes()).hexdigest())
    for name,p in policies.items():
        worst={int(np.argmin(f))}
        if tier=="stealth":
            attacker=PilotQA(top_set,.5) if attack=="qa-inner" else PilotQA(worst,-1.0) if attack=="qa-boost" else HiddenVA(top_set)
        else:
            attacker=PilotQA(top_set,L) if attack=="qa-best" else PilotVA(top_set,L) if attack=="va-positive" else None
        env=CountEnv(f,NoiseTape(noise),C_actual=actual,adversary=attacker)
        r=0.; actions=[]
        for t in range(1,T+1):
            a=int(p.select(t))
            y=env.query(t,a)
            p.observe(a,y)
            r+=fstar-f[a]; actions.append(a)
        env.check_model()
        entries=getattr(p,"epochs",[])
        for e in entries:
            x=e["active_prev"]
            truth=f[x,None]-f[x][None,:]
            assert (e["lower"] <= truth+1e-10).all() and (e["upper"] >= truth-1e-10).all()
            assert f[e["active_next"]].max()==fstar
        assert p.failures==0
        guards=getattr(p,"guards",[])
        assert all(g["r_max"]<=g["bound"]+1e-10 for g in guards)
        result[name]=dict(regret=float(r), used=int(env.used), coverage_epochs=len(entries), guards=guards, action_sha=hashlib.sha256(np.asarray(actions,dtype=np.uint8).tobytes()).hexdigest())
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--tier",required=True,choices=("pcce","leader","stealth"))
    parser.add_argument("--workers",type=int,default=2)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    stress=args.tier=="stealth"
    seeds=range(2600,2604) if stress else range(2470,2474)
    attacks=("qa-inner","qa-boost","va-hidden") if stress else ATTACKS
    jobs=list(itertools.product((args.tier,),NU,(2047,8191),(8,64),seeds,attacks,(24,)))
    args.out.mkdir(parents=True,exist_ok=True)
    with (args.out/(args.tier+"_raw.jsonl")).open("x") as f, ProcessPoolExecutor(max_workers=args.workers) as pool:
        for i,out in enumerate(pool.map(run,jobs,chunksize=1),1):
            f.write(json.dumps(out)+"\n"); f.flush()
            if i%24==0: print(f"{i/len(jobs):.0%}",flush=True)
if __name__=="__main__":
    main()
