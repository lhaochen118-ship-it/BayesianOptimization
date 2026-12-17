"""Manifest-fixed CPU scheduler pilot. Same stock witness, lambda, cap and horizon."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from time import perf_counter
import argparse,hashlib,json,sys
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"src"))
from bo_research.crkpe.pcce_ico import OpportunityPCCE
from bo_research.crkpe.pcce import RobustLeader
from bo_research.corruption.count_protocol import CountEnv,NoiseTape,AdversaryQA,AdversaryVA,Strike
from gap2_data import fixture
MANIFEST=dict(T=1023,K=12,sigma=.25,B=1.5,delta=.1,caps=[4,16],seeds=list(range(30201,30207)),
    regimes=["rkhs","near-tie-correlated"],attacks=["clean","qa","va"],
    methods=["stock","ico","direct","no-cost"],gap=.075,base="722f640b0c890005b8996af5c71ec172aebc435d",
    primary="ico vs stock cumulative+terminal at same horizon; scenario medians and seed-cluster intervals exploratory, not holdout",
    promote="Next unseen pilot only with evidence >=10% terminal mean reduction and <=5% mean cumulative degradation, at least one positive-cap corrupted stratum does not worsen on either mean, no coverage/guard/cost invariant violations. Strong efficacy requires another registered independent validation.",
    note="Existing signed certificate exactly shared. Opportunity allocation experiments only; no pooled witness.")
class QA(AdversaryQA):
    def __init__(self,top):self.top=top
    def decide(self,ctx):
        return Strike("replace",-.5) if ctx.t>511 and ctx.arm in self.top else None
class VA(AdversaryVA):
    def __init__(self,top):self.top=top
    def decide(self,ctx):
        return Strike("replace",float(np.clip(ctx.y_clean-.75,-1.5,1.5))) if ctx.t>511 and ctx.arm in self.top and ctx.eps_t>=0 else None
def run(job):
    seed,regime,cap,attack=job;p=MANIFEST;T,K,S=p["T"],p["K"],p["sigma"]
    it=fixture(dict(regime=regime,kernel="matern32",K=K,instance=seed,**({"gap":p["gap"]} if regime!="rkhs" else {})))
    f=it.f;best=float(f.max())
    noise=NoiseTape.keyed(S,T,instance=seed,seed=32091)
    top=set(map(int,np.argsort(-f,kind="stable")[:K//4]))
    obs={}
    for name in p["methods"]:
        start=perf_counter()
        pars=dict(B=p["B"],delta=p["delta"],C_cap=cap)
        policy=RobustLeader(it.Kmat,S,T,**pars) if name=="stock" else OpportunityPCCE(it.Kmat,S,T,access="all" if name=="ico" else name,**pars)
        env=CountEnv(f,noise,C_actual=0 if attack=="clean" else cap,adversary=None if attack=="clean" else (QA if attack=="qa" else VA)(top))
        trace=[]
        for t in range(1,T+1):
            a=int(policy.select(t));trace.append(a);policy.observe(a,env.query(t,a))
        env.check_model()
        valid=True
        for ep in policy.epochs:
            if ep["commit_status"]!="completed":valid=False;continue
            a=ep["active_prev"];y=f[a,None]-f[a][None,:]
            valid &= bool(np.all(ep["lower"]<=y+1e-10) and np.all(ep["upper"]>=y-1e-10)
                          and f[ep["active_next"]].max()>=best-1e-10)
        ico=getattr(policy,"ico",[])
        cost=sum(z["cost"] for z in ico)
        actual=sum(z["m"]*float(f[z["donor"]]-f[z["added"]]) for z in ico if z["used"])
        c_fails=sum(z["m"]*float(f[z["donor"]]-f[z["added"]])>z["cost"]+1e-9 for z in ico if z["used"])
        guard_fails=sum(z["selected_r"]>z["bound"]+1e-9 for z in ico)
        budget_fail=(name in ("ico","direct") and cost>policy.budget+1e-9)
        obs[name]=dict(simple=best-f[int(policy.recommend())],cumulative=float((best-f[trace]).mean()),actual_cost=actual,
           certified_cost=cost,cost_violations=int(c_fails),guard_violations=int(guard_fails),budget_violations=int(budget_fail),
           certificate_failure=not valid,policy_failure=policy.failures,used=int(env.used),eligible=len(ico),
           selected=sum(z["used"] for z in ico),indirect=sum(z["used"] and not z["direct"] for z in ico),
           gain=sum(z["gain"] for z in ico),wall_s=perf_counter()-start,
           trace_sha=hashlib.sha256(np.array(trace,dtype="<i4").tobytes()).hexdigest())
    return dict(seed=seed,regime=regime,cap=cap,attack=attack,tape_sha=noise.sha256(),results=obs)
def get_stats(rows):
    groups={"all":rows}
    for key in ("attack","regime","cap"):
        groups.update({f"{key}={v}":[r for r in rows if r[key]==v] for v in sorted(set(r[key] for r in rows))})
    out={}
    counters="cost_violations guard_violations budget_violations certificate_failure policy_failure eligible selected indirect".split()
    for g,rs in groups.items():
        out[g]={}
        for method in MANIFEST["methods"]:
            methods=[r["results"][method] for r in rs]
            bas=[r["results"]["stock"] for r in rs]
            s={k:sum(x[k] for x in methods) for k in counters}
            for metric in ("simple","cumulative"):
                d=np.array([a[metric]-b[metric] for a,b in zip(methods,bas)])
                clusters=sorted(set(x["seed"] for x in rs))
                z=[np.mean(d[[x["seed"]==u for x in rs]]) for u in clusters]
                boot=np.random.default_rng(77135).choice(z,size=(6000,len(z))).mean(axis=1)
                m=float(np.mean([b[metric] for b in bas]))
                s[metric]=dict(mean=float(m+d.mean()),delta=float(d.mean()),ci=np.quantile(boot,[.025,.975]).tolist(),
                      relative=float(d.mean()/m) if m>0 else None,w_t_l=[int(sum(d< -1e-11)),int(sum(abs(d)<=1e-11)),int(sum(d>1e-11))])
            s.update(wall_sum=sum(x["wall_s"] for x in methods),cost_sum=sum(x["certified_cost"] for x in methods),
                     actual_cost_sum=sum(x["actual_cost"] for x in methods),forecast_gain_sum=sum(x["gain"] for x in methods))
            out[g][method]=s
    return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument("out",type=Path);ap.add_argument("--workers",type=int,default=2);ap.add_argument("--smoke",action="store_true");a=ap.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/"manifest.json").write_text(json.dumps(dict(MANIFEST,workers=a.workers),indent=2)+"\n")
    jobs=list(product(MANIFEST["seeds"],MANIFEST["regimes"],MANIFEST["caps"],MANIFEST["attacks"]))
    if a.smoke:jobs=[(77840,"rkhs",4,"clean"),(77841,"near-tie-correlated",16,"va")]
    rows=[];start=perf_counter()
    with ProcessPoolExecutor(max_workers=a.workers) as pool,(a.out/"raw.jsonl").open("x") as f:
        for row in pool.map(run,jobs,chunksize=1):
            rows.append(row);f.write(json.dumps(row)+"\n");f.flush()
    assert len(rows)==len(jobs) and len({(x["seed"],x["regime"],x["cap"],x["attack"]) for x in rows})==len(rows)
    result=dict(paired_cases=len(rows),trials=len(rows)*len(MANIFEST["methods"]),wall_s=perf_counter()-start,
                raw_sha=hashlib.sha256((a.out/"raw.jsonl").read_bytes()).hexdigest(),groups=get_stats(rows))
    (a.out/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
if __name__=="__main__":main()
