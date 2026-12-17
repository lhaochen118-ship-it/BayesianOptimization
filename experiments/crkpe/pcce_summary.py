"""Report paired means with shared seed IDs explicit; no iid-case inference."""
import json
from pathlib import Path
import sys
import numpy as np


def summarize(rows, policy, baseline):
    a,b=[np.array([x[k]["regret"]/(3*x["T"]) for x in rows]) for k in (policy,baseline)]
    guards=[g for x in rows for g in x[policy]["guards"]]
    by_seed={}
    for sd in sorted(set(x["seed"] for x in rows)):
        idx=np.array([x["seed"]==sd for x in rows])
        by_seed[sd]=float((a-b)[idx].mean())
    return dict(n=len(rows),left=float(a.mean()),right=float(b.mean()),wins=int((a<b).sum()),
                ties=int((a==b).sum()),losses=int((a>b).sum()),rel_reduction=float(1-a.mean()/b.mean()),
                mean_delta_by_seed=by_seed,guard_blocks=len(guards),
                scored_epochs=sum(x[policy]["coverage_epochs"] for x in rows),
                median_symmetric_ratio_vs_same_support_mvr=float(np.median([g["r_med"]/g["ref_med"] for g in guards])))


def aggregate(folder):
    keys=("kernel","T","cap","seed","attack","arms","tape_sha")
    def key(row): return tuple(row[k] for k in keys)
    def read(tier):
        rows=[json.loads(line) for line in (folder/(tier+"_raw.jsonl")).read_text().splitlines()]
        assert len(rows)==len(set(map(key,rows)))==96
        return {key(r):r for r in rows}
    base,leader,stress=map(read,["pcce","leader","stealth"])
    assert base.keys()==leader.keys()
    pilot=[base[k]|leader[k] for k in base]
    results={}
    for name,rows,policy,ref in [
        ("PCCE-CW",pilot,"PCCE","CW"),("PCCE-MVR",pilot,"PCCE","MVR"),
        ("R-CW",pilot,"R","CW"),("R-MVR",pilot,"R","MVR"),("R-PCCE",pilot,"R","PCCE"),
        ("stress-R-CW",list(stress.values()),"R","CW")]:
        out={"all":summarize(rows,policy,ref)}
        for dim in ("attack","cap","kernel","T"):
            for v in sorted(set(x[dim] for x in rows)):
                out[dim+"="+str(v)]=summarize([x for x in rows if x[dim]==v],policy,ref)
        results[name]=out
    return results


if __name__=="__main__":
    folder=Path(sys.argv[1])
    with (folder/"summary.json").open("x") as fh:
        fh.write(json.dumps(aggregate(folder),indent=2)+"\n")
