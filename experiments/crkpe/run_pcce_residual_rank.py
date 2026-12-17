"""Shared-C residual ranks, identical precommitted actual PCCE-R final trajectories."""
import argparse,hashlib,json,sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product,combinations
from pathlib import Path
from time import perf_counter
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"src"))
from bo_research.crkpe.pcce import RobustLeader
from bo_research.crkpe.pcce_residual_rank import plan,certify
from bo_research.corruption.count_protocol import CountEnv,NoiseTape,AdversaryQA,AdversaryVA,Strike
from gap2_data import fixture

CFG=dict(T=2047,K=16,B=1.5,sigma=.25,base_delta=.05,rank_delta=.05,regimes=["rkhs","near-tie-correlated"],
         seeds=list(range(48871,48877)),caps=[4,16],attacks=["clean","qa-interior","va-interior"],
         gate="Advance only after nonvacuity: >=10% width reduction on identical block relative to signed KRR in at least one predeclared cap-positive correlated/attack cell, plus at least one nontrivial newly certified decision and no coverage issues. Not a final method PASS.",
         groups="direct vs pooled geometry-only vs pooled prior; identical cap and delta; direct KS sensitivity control",
         source="722f640b0c890005b8996af5c71ec172aebc435d")
class QA(AdversaryQA):
    def __init__(self,top):self.top=top
    def decide(self,c):
        return Strike("replace",-.5) if c.t>=804 and c.arm in self.top else None
class VA(AdversaryVA):
    def __init__(self,top):self.top=top
    def decide(self,c):
        return Strike("replace",float(np.clip(c.y_clean-.75,-1.5,1.5))) if c.t>=804 and c.arm in self.top and c.eps_t>=0 else None
def run(job):
    seed,regime,cap,attack=job
    c=CFG;B,S,T,K=c["B"],c["sigma"],c["T"],c["K"]
    it=fixture(dict(regime=regime,kernel="matern32",K=K,instance=seed,**({"gap":.075} if regime!="rkhs" else {})))
    f=it.f;best=int(f.argmax())
    noise=NoiseTape.keyed(S,T,instance=seed,seed=114706)
    top=set(map(int,np.argsort(-f,kind="stable")[:K//4]))
    env=CountEnv(f,noise,C_actual=0 if attack=="clean" else cap,adversary=None if attack=="clean" else (QA if attack=="qa-interior" else VA)(top))
    p=RobustLeader(it.Kmat,S,T,B=B,C_cap=cap,delta=c["base_delta"])
    start=(T+1)//2;tr=[]
    for t in range(1,start):
        a=p.select(t);tr.append(a);p.observe(a,env.query(t,a))
    first=p.select(start)
    active=tuple(map(int,p.active));pr=p.epochs[-1]
    base=dict(seed=seed,regime=regime,cap=cap,attack=attack,noise_sha=noise.sha256(),active=len(active),
              best_active=best in active,source_sizes=[],comparisons={})
    ya=[]
    design=p._design.actions.copy() if p._design is not None else np.full(T-start+1,first,dtype=int)
    if len(design)!=T-start+1:raise RuntimeError("not a planned complete block")
    G=B*np.linalg.norm(p.F[:,None,:]-p.F[None,:,:],axis=-1)
    low0,hi0=-G.copy(),G.copy()
    if "lower" in pr and pr["commit_status"]=="completed":
        ind=pr["active_prev"];ix=np.ix_(ind,ind);low0[ix]=pr["lower"];hi0[ix]=pr["upper"]
    ps={}
    for i,j in combinations(active,2):
        ps[i,j]=[plan(p.F,design,i,j,low0,hi0,B,pool=q,history=h) for q,h in [(False,False),(True,False),(True,True)]]
        base["source_sizes"].append([len(ps[i,j][0].rows_i)+len(ps[i,j][0].rows_j),
                                     len(ps[i,j][1].rows_i)+len(ps[i,j][1].rows_j)])
    for t in range(start,T+1):
        a=first if t==start else p.select(t)
        assert a==int(design[t-start])
        y=env.query(t,a);ya.append(y);tr.append(a);p.observe(a,y)
    env.check_model();y=np.array(ya);inc=p.recommend()
    base.update(stock_rec=inc,policy_failure=p.failures,used=env.used,simple=float(f[best]-f[inc]),
                action_sha=hashlib.sha256(np.array(tr,dtype="<i4").tobytes()).hexdigest())
    if not ps:return base
    last=p.epochs[-1]
    if last["n"]!=len(y) or last["commit_status"]!="completed": raise RuntimeError("missing stock terminal certificate")
    labs=("direct-rank","pool-geometry","pool-prior","direct-ks")
    mis=c["rank_delta"]/(2*len(ps))
    for lab in labs:
        d=dict(n=len(ps),lower=0,widened=0,any_cover_failure=False,bad_intersection=0,pos=0,added_pos=0,
               min_relative=1.,width_sum=0.,stock_width_sum=0.,width_intersection_sum=0.,switch=False,
               unsafe_switch=False,terminal_simple=float(f[best]-f[inc]),used_extra_source=0,improvements=[])
        possible={}
        for (i,j),opts in ps.items():
            z=opts[dict(zip(labs,[0,1,2,0]))[lab]]
            L,U=certify(z,y,cap,mis,mode="ks" if lab=="direct-ks" else "rank",sigma=S)
            trues=f[i]-f[j];ind=active.index(i),active.index(j)
            bL=max(-z.radius,last["lower"][ind]);bU=min(z.radius,last["upper"][ind])
            if np.isnan(L) or np.isnan(U) or L>U: d["any_cover_failure"]=True; L,U=-z.radius,z.radius
            d["any_cover_failure"]|=bool(not L-1e-10<=trues<=U+1e-10 or not bL-1e-10<=trues<=bU+1e-10)
            w,bw=U-L,bU-bL
            iL,iU=max(L,bL),min(U,bU)
            if iL>iU: d["bad_intersection"]+=1;iL,iU=bL,bU
            d["width_sum"]+=w;d["stock_width_sum"]+=bw;d["width_intersection_sum"]+=iU-iL
            d["lower"]+=int(w<bw-1e-10);d["widened"]+=int(w>bw+1e-10)
            if bw>1e-12:
                d["min_relative"]=min(d["min_relative"],w/bw)
                if w<bw-1e-10:d["improvements"].append(1-w/bw)
            d["pos"]+=int(L>0 or U<0)
            d["added_pos"]+=int((L>0 or U<0) and not (bL>0 or bU<0))
            d["used_extra_source"]+=int(len(z.rows_i)+len(z.rows_j)>len(opts[0].rows_i)+len(opts[0].rows_j))
            if j==inc and L>0 and bL<=0:possible[i]=L
            if i==inc and U<0 and bU>=0:possible[j]=-U
        if possible:
            new=max(possible,key=possible.get);d["switch"]=True
            d["unsafe_switch"]=bool(f[new]<f[inc]-1e-10);d["terminal_simple"]=float(f[best]-f[new])
        base["comparisons"][lab]=d
    return base
def summary(rows):
    groups={"all":rows}
    for key in ("attack","regime","cap"):
        groups.update({f"{key}={v}":[r for r in rows if r[key]==v] for v in sorted(set(r[key] for r in rows))})
    stats={};fields="n lower widened any_cover_failure bad_intersection pos added_pos switch unsafe_switch used_extra_source width_sum stock_width_sum width_intersection_sum".split()
    for label,rr in groups.items():
        results={}
        for lab in ("direct-rank","pool-geometry","pool-prior","direct-ks"):
            a=[r["comparisons"][lab] for r in rr if lab in r["comparisons"]]
            d={k:sum(x[k] for x in a) for k in fields}
            d["relative_width"]=d["width_sum"]/d["stock_width_sum"] if d["stock_width_sum"] else None
            d["intersect_ratio"]=d["width_intersection_sum"]/d["stock_width_sum"] if d["stock_width_sum"] else None
            d["simple_mean"]=float(np.mean([x["terminal_simple"] for x in a])) if a else None
            lifts=[z for x in a for z in x["improvements"]]
            d["median_improvement_if_narrower"]=float(np.median(lifts)) if lifts else None
            results[lab]=d
        stats[label]=dict(cases=len(rr),pairless=sum(not r["comparisons"] for r in rr),stock_simple=float(np.mean([r["simple"] for r in rr])),methods=results)
    return stats
def main():
    ap=argparse.ArgumentParser();ap.add_argument("out",type=Path);ap.add_argument("--smoke",action="store_true")
    ap.add_argument("--workers",default=2,type=int);c=ap.parse_args()
    c.out.mkdir(parents=True,exist_ok=False)
    (c.out/"manifest.json").write_text(json.dumps(dict(CFG,workers=c.workers,smoke=c.smoke),indent=2)+"\n")
    jobs=list(product(CFG["seeds"],CFG["regimes"],CFG["caps"],CFG["attacks"]))
    if c.smoke:jobs=[(318811,"rkhs",4,"clean"),(398818,"near-tie-correlated",16,"va-interior")]
    t=perf_counter();rs=[]
    with ProcessPoolExecutor(max_workers=c.workers) as pool,(c.out/"raw.jsonl").open("x") as o:
        for r in pool.map(run,jobs,chunksize=1): rs.append(r);o.write(json.dumps(r,allow_nan=False)+"\n");o.flush()
    info=dict(wall_s=perf_counter()-t,n=len(rs),raw_sha256=hashlib.sha256((c.out/"raw.jsonl").read_bytes()).hexdigest(),summary=summary(rs))
    (c.out/"summary.json").write_text(json.dumps(info,indent=2)+"\n")
if __name__=="__main__":main()
