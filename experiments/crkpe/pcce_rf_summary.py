"""Pair RF with cached PCCE-R and same-cap CW. Check all stealth tapes analytically."""
import json
from pathlib import Path
import math
import sys
import numpy as np
from run_pcce import B,SIGMA,DELTA,make_instance


def summarize(rows):
    rf,r,cw=[np.array([x[k]["regret"]/(3*x["T"]) for x in rows]) for k in ("RF","R","CW")]
    widths=[w for x in rows for w in x["RF"]["widths"]]
    assert all(w["forced"] <= w["full"]+1e-10 for w in widths)
    def ratios(ws): return float(np.median([w["forced"]/w["full"] for w in ws]))
    eligible=[w for w in widths if w["n"]>=24]
    out=dict(n=len(rows),regret_rf=float(rf.mean()),regret_r=float(r.mean()),regret_cw=float(cw.mean()),
             n_blocks=len(widths),median_ratio=ratios(widths),eligible_blocks=len(eligible),
             median_ratio_eligible=ratios(eligible),
             median_of_case_median_ratios=float(np.median([ratios(x["RF"]["widths"]) for x in rows])))
    for key,ref in (("R",r),("CW",cw)):
        out[key]=dict(wins=int((rf<ref).sum()),ties=int((rf==ref).sum()),losses=int((rf>ref).sum()),
                      relative_reduction=float(1-rf.mean()/ref.mean()))
    return out


def analyze(pilot,rf):
    def read(path):
        keys=("kernel","T","cap","seed","attack","arms","tape_sha")
        rows=[json.loads(line) for line in path.read_text().splitlines()]
        out={tuple(row[k] for k in keys):row for row in rows}
        assert len(rows)==len(out)==96
        return out
    a=read(rf/"recycle_raw.jsonl")
    b=read(pilot/"leader_raw.jsonl")
    c=read(pilot/"pcce_raw.jsonl")
    assert a.keys()==b.keys()==c.keys()
    rows=[a[k]|b[k]|c[k] for k in a]
    results={"all":summarize(rows),"attacked":summarize([x for x in rows if x["attack"]!="clean"])}
    for dim in ("attack","cap","kernel","T"):
        for val in sorted({r[dim] for r in rows}):
            results[dim+"="+str(val)]=summarize([r for r in rows if r[dim]==val])

    # Pathwise equality, not a new benchmark. For every arm and noise step, including
    # VA where eps>=0 before a 0.75 downward shift, the box below contains all outputs.
    worst=float("inf")
    stress=read(pilot/"stealth_raw.jsonl")
    for row in stress.values():
        _,f=make_instance(row["kernel"],row["seed"],row["arms"])
        T=row["T"]
        noise=np.random.default_rng([20261217,row["seed"],918]).normal(0,SIGMA,T)
        L=B+SIGMA*math.sqrt(2*math.log(4*T/DELTA))
        bound=max(abs(f.max()+noise.max()),abs(f.min()+noise.min()),1.,abs(f.min()-.75))
        worst=min(worst,L-bound)
    assert worst>0
    results["stress_identity"]={"n_analytically_checked":len(stress),"min_margin":float(worst)}
    return results


if __name__=="__main__":
    base,output=map(Path,sys.argv[1:3])
    with (output/"summary.json").open("x") as fh:
        fh.write(json.dumps(analyze(base,output),indent=2)+"\n")
