"""Strict join of fresh cloud/Kaggle paired PCCE replication shards."""
import argparse, hashlib, itertools, json
from collections import defaultdict
from pathlib import Path
import numpy as np

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",required=True,type=Path); ap.add_argument("shards",nargs=2,type=Path)
    a=ap.parse_args(); refs=set(); rows=[]; base=None
    for path in a.shards:
        cfg=(path/"pcce_manifest.json").read_bytes()
        if base is None: base=cfg
        assert base==cfg,"manifest content mismatch"
        rec=json.loads((path/"pcce_replication_receipt.json").read_text())
        raw=(path/"pcce_replication_rows.jsonl").read_bytes()
        assert hashlib.sha256(raw).hexdigest()==rec["sha256"]
        assert hashlib.sha256(cfg).hexdigest()==rec["manifest_sha256"]
        ix=rec["index"]; assert ix in (0,1) and ix not in refs
        refs.add(ix)
        incoming=[json.loads(s) for s in raw.splitlines()]
        assert len(incoming)==rec["n"]
        for x in incoming:
            assert x["seed"]%2==ix and set(("CW","R")) <= set(x)
            x["shard"]=ix
        rows.extend(incoming)
    m=json.loads(base)
    ids={(r["kernel"],r["T"],r["cap"],r["seed"],r["attack"],r["arms"]) for r in rows}
    expected=set(itertools.product(m["kernels"],m["horizons"],m["caps"],m["seeds"],m["attacks"],m["arms"]))
    assert len(rows)==len(ids) and ids==expected,"duplicate or missing jobs"
    def stats(rr):
        groups=defaultdict(list); diffs=[]
        ar=[];br=[]
        for r in rr:
            t=r["T"]*3
            x,y=r["R"]["regret"]/t,r["CW"]["regret"]/t
            ar.append(x);br.append(y);diffs.append(x-y);groups[r["seed"]].append(x-y)
        seeds=[float(np.mean(v)) for v in groups.values()]
        boot=np.random.default_rng(20261217).choice(seeds,(10000,len(seeds)),replace=True).mean(axis=1)
        return dict(n=len(rr),instance_clusters=len(seeds),cluster_bootstrap_ci95=[float(z) for z in np.quantile(boot,[.025,.975])],
           r_mean=float(np.mean(ar)),cw_mean=float(np.mean(br)),mean_delta=float(np.mean(diffs)),
           relative_reduction=1-sum(ar)/sum(br) if sum(br) else None,
           mean_delta_by_seed={str(k):float(np.mean(v)) for k,v in sorted(groups.items())},
           wins=sum(d< -1e-12 for d in diffs),ties=sum(abs(d)<=1e-12 for d in diffs),
           losses=sum(d>1e-12 for d in diffs),
           scored_epochs=sum(r["R"]["coverage_epochs"] for r in rr),guard_blocks=sum(len(r["R"]["guards"]) for r in rr))
    out={"scope":m["scope"],"paired":stats(rows),"profiles":{p:stats([r for r in rows if r["attack"]==p]) for p in m["attacks"]},
         "shards":{str(ix):stats([r for r in rows if r["shard"]==ix]) for ix in sorted(refs)}}
    a.out.write_text(json.dumps(out,indent=2)+"\n")
if __name__=="__main__": main()
