"""Deterministic paired outcomes and reproducibility receipt."""
import argparse,collections,hashlib,json,statistics
from pathlib import Path

def summary(rows):
    stocks=[r["simple_base"] for r in rows]
    ret=dict(n=len(rows),stock_mean_simple=statistics.mean(stocks),
       stock_wrong=sum(x>1e-12 for x in stocks),
       reasons=dict(collections.Counter(r["reason"] for r in rows)),
       oracle_median_pairs_for_wrong=statistics.median([r["oracle_pairs"] for r in rows if r["simple_base"]>1e-12])
                   if any(x>1e-12 for x in stocks) else None,
       actions_verified=sum(r["T"] for r in rows),used=sum(r["used"] for r in rows))
    for i,score in enumerate(("sign","diff_rank")):
        dy=[r["simple_base"]-r["simple"][i] for r in rows]
        pos=sum(d>1e-12 for d in dy);neg=sum(d< -1e-12 for d in dy)
        ret[score]=dict(better=pos,worse=neg,tied=len(dy)-pos-neg,
             switches=sum(r["base"]!=r["final"][i] for r in rows),
             mean_simple=statistics.mean(r["simple"][i] for r in rows),
             paired_mean_gain=statistics.mean(dy),
             false_cert=sum(r["false_cert"][i] for r in rows))
    return ret

def suite(path,count):
    raw=path.read_bytes();rows=[json.loads(z) for z in raw.splitlines()]
    keys=[(r["family"],r["cap"],r["attack"],r["seed"],r["T"]) for r in rows]
    assert len(rows)==len(set(keys))==count
    def ag(k):
        return {v:summary([r for r in rows if r[k]==v]) for v in sorted(set(r[k] for r in rows))}
    return dict(raw_sha256=hashlib.sha256(raw).hexdigest(),all=summary(rows),
        by_family=ag("family"),by_cap=ag("cap"),by_attack=ag("attack"),by_T=ag("T"),
        stock_misses=[dict((k,r[k]) for k in ["family","cap","attack","seed","T","pairs",
                   "oracle_pairs","reason","best_gap","simple_base","nominal_power_80_reference"])
                    for r in rows if r["simple_base"]>1e-12])

if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--main",type=Path,required=True);a.add_argument("--short",type=Path,required=True);a.add_argument("--out",type=Path,required=True);p=a.parse_args()
    s=dict(main=suite(p.main,336),short=suite(p.short,384),
       pinned_base="d2296b72ebaf915c0f9f12fa8bbd35c737f19bfc",
       verified_source_git_blobs={"pcce.py":"4dedf736f308f8c018c312c69afbd76a9e90e542","prototype.py":"02697caa2c171dbf54a34693b2c8d1bc0ad8f207"})
    with p.out.open("x") as f:json.dump(s,f,indent=2);f.write("\n")

