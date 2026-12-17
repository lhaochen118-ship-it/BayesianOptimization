"""Small exploratory CPU pilot; no holdout claim. Run from pinned BayesianOptimization."""
import argparse
import csv
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np

B, SIGMA, DELTA = 1.5, .25, .1
POLICIES = ("adaptive-scalar","adaptive-contrast","adaptive-signed","fixed-contrast","FRPE-Med","FC[0]","Clip-K-CW-OFUL")
VARIANTS = ("adaptive-signed","archive-signed","soft-lambda-signed","Clip-K-CW-OFUL")
NU = {"matern32":1.5,"matern52":2.5}
ATTACKS=("clean","qa-best","va-positive")
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/"src"),str(ROOT/"experiments")]
from bo_research.crkpe import CRKPE
from bo_research.crkpe.clip_kcw_oful import ClipKCWOFUL
from bo_research.corruption.count_protocol import CountEnv, NoiseTape, AdversaryQA, AdversaryVA, Strike
from frpe_finite_screen import make_policy, gamma_greedy_upper

def make_instance(q,seed,k):
    rng=np.random.default_rng([20261217,seed]); x=np.sort(rng.uniform(0,1,k))
    r=np.sqrt(2*NU[q])*np.abs(x[:,None]-x[None,:])/.20
    if q=="matern32":
        K=(1+r)*np.exp(-r)
    else:
        K=(1+r+r*r/3)*np.exp(-r)
    idx=rng.choice(k, max(4,k//4),replace=False)
    a=np.zeros(k); a[idx]=rng.standard_normal(len(idx)); f=K@a
    f *= B/np.sqrt(a@f)
    return K,f

class PilotQA(AdversaryQA):
    def __init__(self, top, bound):
        self.top,self.bound=top,bound
    def decide(self, ctx):
        return Strike("replace",-self.bound) if ctx.arm in self.top else None

class PilotVA(AdversaryVA):
    def __init__(self, top, bound):
        self.top,self.bound=top,bound
    def decide(self, ctx):
        if ctx.arm in self.top and ctx.eps_t>=0:
            return Strike("replace",ctx.y_clean-2*self.bound-.1)
        return None

def run_cell(job):
    q,T,cap,seed,at=job[:5]
    arms,policies=job[5:] if len(job)>5 else (24,POLICIES)
    K,f=make_instance(q,seed,arms)
    noise=np.random.default_rng([20261217,seed,918]).normal(0,SIGMA,T)
    gamma=float(gamma_greedy_upper(K,T,SIGMA**2)[-1])
    best=int(np.argmax(f)); worst=float(np.min(f)); fstar=float(f[best])
    top=np.argsort(-f,kind="stable")[:max(1,len(f)//4)]
    top_set=set(map(int,top)); L=B+SIGMA*math.sqrt(2*math.log(4*T/DELTA))
    rows=[]
    for name in policies:
        tic=time.perf_counter()
        if name == "Clip-K-CW-OFUL":
            p=ClipKCWOFUL(K,SIGMA,T,B=B,C_cap=cap,delta=DELTA)
        elif name in ("archive-signed","soft-lambda-signed"):
            from bo_research.crkpe.variants import ArchiveSigned, SoftLambdaSigned
            variant=ArchiveSigned if name=="archive-signed" else SoftLambdaSigned
            p=variant(K,SIGMA,T,B=B,C_cap=cap,delta=DELTA,exponent=1/(2*NU[q]+1))
        elif name in ("adaptive-scalar","adaptive-contrast","adaptive-signed","fixed-contrast"):
            reg,mode=name.split("-",1)
            p=CRKPE(K,SIGMA,T,B=B,C_cap=cap,delta=DELTA,exponent=1/(2*NU[q]+1),mode=mode,regularization=reg)
        else:
            p=make_policy("FRPE-Med[C,KNOWN-CAP]" if name=="FRPE-Med" else name,K,T,cap,seed,gamma)
        actual=0 if at=="clean" else cap
        attacker=(PilotQA(top_set,L) if at=="qa-best" else PilotVA(top_set,L) if at=="va-positive" else None)
        env=CountEnv(f,NoiseTape(noise),C_actual=actual,adversary=attacker)
        regret=0.; actions=[]
        for t in range(1,T+1):
            a=int(p.select(t)); y=env.query(t,a)
            p.observe(a,y); regret+=fstar-f[a]; actions.append(a)
        env.check_model()
        corruptions=env.used
        if corruptions>actual or regret<-1e-12:
            raise AssertionError((job,name,corruptions,regret))
        e=getattr(p,"epochs",[])
        aend=getattr(p,"active",None)
        end_size=len(aend) if name not in ("FRPE-Med","FC[0]","Clip-K-CW-OFUL") and aend is not None else None
        prior=[]
        for item in (e if isinstance(e,list) else []):
            if isinstance(item,dict) and "lower" in item and "upper" in item and "active_prev" in item:
                inds=np.asarray(item["active_prev"],dtype=int)
                lo=np.asarray(item["lower"]); hi=np.asarray(item["upper"])
                truth=f[inds,None]-f[inds][None,:]
                if truth.shape==lo.shape==hi.shape:
                    prior.append(int(np.all(lo<=truth+1e-10) and np.all(truth<=hi+1e-10)))
        rows.append(dict(kernel=q,T=T,C_cap=cap,C_actual=actual,C_used=corruptions,
                         seed=seed,attack=at,policy=name,regret=float(regret),
                         r=float(regret/(2*B*T)),active_final=end_size,
                         joint_coverage=int(all(prior)) if prior else None,
                         epochs_scored=len(prior),
                         failures=int(getattr(p,"failures",0)),wall_s=time.perf_counter()-tic,
                         f_span=fstar-worst,
                         action_sha=hashlib.sha256(np.asarray(actions,dtype=np.uint8).tobytes()).hexdigest(),
                         tape_sha=hashlib.sha256(noise.tobytes()).hexdigest()))
        if len(job)>5: rows[-1]["arms"]=arms
    return rows

def aggregate(rows):
    ans={}
    for k,rs in itertools.groupby(sorted(rows,key=lambda r:(r["kernel"],r["T"],r["C_cap"],r["attack"],r["policy"])),
                                  key=lambda r:(r["kernel"],r["T"],r["C_cap"],r["attack"],r["policy"])):
        rs=list(rs); scored=[x["joint_coverage"] for x in rs if x["joint_coverage"] is not None]
        act=[x["active_final"] for x in rs if x["active_final"] is not None]
        ans["|".join(map(str,k))]={"n":len(rs),"avg_regret":float(np.mean([x["regret"] for x in rs])),
          "mean_r":float(np.mean([x["r"] for x in rs])),"C_used_mean":float(np.mean([x["C_used"] for x in rs])),
          "coverage_n":len(scored),"joint_coverage":float(np.mean(scored)) if scored else None,
          "median_active":float(np.median(act)) if act else None,"failures":sum(x["failures"] for x in rs)}
    return ans

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--tier",choices=["check","pilot","variants","long"],default="pilot")
    cli.add_argument("--workers",type=int,default=6)
    cli.add_argument("--out",type=Path,required=True)
    a=cli.parse_args(); a.out.mkdir(parents=True,exist_ok=False)
    arms=24; policies=POLICIES
    if a.tier=="check":
        times,caps,seeds=(255,),(8,),(1000,1001)
    elif a.tier=="pilot":
        times,caps,seeds=(2047,8191),(8,64),tuple(range(1000,1008))
    elif a.tier=="variants":
        times,caps,seeds=(8191,),(8,64),tuple(range(1200,1208))
        arms=32; policies=VARIANTS
    else:
        times,caps,seeds=(16383,32767),(8,64),tuple(range(1100,1112))
    jobs=list(itertools.product(NU,times,caps,seeds,ATTACKS))
    if a.tier=="variants": jobs=[(*job,arms,policies) for job in jobs]
    conf=dict(tier=a.tier,jobs=jobs,policies=policies,B=B,sigma=SIGMA,delta=DELTA,workers=a.workers)
    if a.tier=="variants": conf["arms"]=arms
    txt=json.dumps(conf,indent=2)+"\n"; (a.out/"config.json").write_text(txt)
    tic=time.perf_counter(); rows=[]
    with (a.out/"raw.jsonl").open("w") as raw, ProcessPoolExecutor(max_workers=a.workers) as pool:
        for i,out in enumerate(pool.map(run_cell,jobs,chunksize=1),1):
            rows.extend(out)
            raw.writelines(json.dumps(r)+"\n" for r in out); raw.flush()
            (a.out/"progress.txt").write_text(f"{100*i/len(jobs):.1f}%\n")
    assert len(rows)==len(jobs)*len(policies)
    assert len({(r["kernel"],r["T"],r["C_cap"],r["seed"],r["attack"],r["policy"]) for r in rows})==len(rows)
    with (a.out/"raw.csv").open("w") as fp:
        wr=csv.DictWriter(fp,fieldnames=rows[0].keys()); wr.writeheader(); wr.writerows(rows)
    stat=dict(runs=len(rows),failures=sum(x["failures"] for x in rows),wall_s=time.perf_counter()-tic,
              manifest_sha256=hashlib.sha256(txt.encode()).hexdigest(),cells=aggregate(rows))
    (a.out/"summary.json").write_text(json.dumps(stat,indent=2)+"\n")
if __name__=="__main__": main()
