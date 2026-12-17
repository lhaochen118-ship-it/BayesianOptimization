"""Cluster-level descriptive bootstrap for the predeclared pilot. No row-level iid inference."""
import argparse,json
from pathlib import Path
import numpy as np
def summary(rows):
    by={}
    groups={"all":lambda x:True,**{a:lambda x,a=a:x["attack"]==a for a in ["clean","lateQA","lateVA"]},**{f"T{t}":lambda x,t=t:x["T"]==t for t in [639,1023]},**{f"C{c}":lambda x,c=c:x["cap"]==c for c in [4,16]}}
    for group,keep in groups.items():
        sub=[r for r in rows if keep(r)];seeds=sorted(set(r["seed"] for r in sub));by[group]={}
        for name in ["R2","M2","R4","M4","PCCE","CW"]:
            info={};data=[r["methods"][name] for r in sub];info["mean_simple"]=float(np.mean([r["simple"] for r in data]));info["mean_cumulative_per_round"]=float(np.mean([r["cumulative"] for r in data]));info["top1"]=sum(r["simple"]<1e-12 for r in data)
            if name.startswith("R"):info["switches"]=sum(r["switched"] for r in data);info["unsafe_switches"]=sum(r["unsafe_switch"] for r in data)
            if name in ("R2","R4","M2","M4"):info["oracle_shortlist_hits"]=sum(r["best_in_shortlist"] for r in data)
            for base in ["PCCE","CW"]:
                ds={}
                for metric in ["simple","cumulative"]:
                    obs=np.array([[r["methods"][k][metric] for k in [name,base]] for r in sub]);dif=obs[:,0]-obs[:,1];seedavg=[np.mean([d for d,r in zip(dif,sub) if r["seed"]==s]) for s in seeds];B=np.random.default_rng(129931).choice(seedavg,size=(9999,len(seeds))).mean(axis=1);baseavg=np.mean(obs[:,1])
                    ds[metric]=dict(delta=float(np.mean(dif)),paired_CI95=list(np.quantile(B,[.025,.975])),relative=float(np.mean(dif)/baseavg) if baseavg>0 else None,win_tie_loss=[int(np.sum(dif< -1e-12)),int(np.sum(np.abs(dif)<=1e-12)),int(np.sum(dif>1e-12))])
                info["vs_"+base]=ds
            by[group][name]=info
    return {"n":len(rows),"unique_cells":len(set((r["seed"],r["T"],r["cap"],r["attack"]) for r in rows)),"policy_failures":sum(r["policy_failures"] for r in rows),"epoch_failures":sum(r["epoch_failures"] for r in rows),"groups":by}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("folder",type=Path);a=p.parse_args()
    rows=[json.loads(l) for l in (a.folder/"raw.jsonl").read_text().splitlines()];out=summary(rows)
    with (a.folder/"summary.json").open("x") as f:f.write(json.dumps(out,indent=2)+"\n")
