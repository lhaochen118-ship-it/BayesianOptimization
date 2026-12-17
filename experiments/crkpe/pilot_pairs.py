"""Cluster-paired descriptive statistics for CR-KPE exploratory CPU screens."""
import argparse
import csv
from collections import defaultdict
import gzip
import json
from pathlib import Path
import numpy as np
K=("kernel","T","C_cap","attack","seed")
CELL=K[:-1]
def f_open(path):
    return gzip.open(path,"rt") if str(path).endswith(".gz") else open(path)
def ci_and_delta(values):
    vs=np.asarray(values,dtype=float)
    rng=np.random.default_rng(20261217)
    b=rng.choice(vs,size=(10000,len(vs)),replace=True).mean(axis=1)
    return {"mean_delta":float(vs.mean()),"descriptive_CI95":[float(x) for x in np.quantile(b,[.025,.975])],
            "independent_clusters":len(vs)}
def analyze(src):
    with f_open(src) as fp: rows=list(csv.DictReader(fp))
    panel=defaultdict(dict)
    for row in rows:
        k=tuple(row[x] for x in K); p=row["policy"]
        if p in panel[k]: raise ValueError(f"duplicate row {k}, {p}")
        panel[k][p]=row
    methods=list(next(iter(panel.values())))
    expected=set(methods)
    if any(set(x)!=expected or len({v["tape_sha"] for v in x.values()})!=1 for x in panel.values()):
        raise ValueError("incomplete or unpaired panel")
    out={}
    for name in methods:
        own=[x[name] for x in panel.values()]
        out[name]={
            "n":len(own),"mean_normalized_regret":float(np.mean([float(r["r"]) for r in own])),
            "scored":sum(r["joint_coverage"] in ("0","1") for r in own),
            "coverage_failures":sum(r["joint_coverage"]=="0" for r in own),
            "contracted":sum(bool(r["active_final"]) and int(r["active_final"])<int(r.get("arms") or 24) for r in own),
            "engine_failures":sum(int(r["failures"]) for r in own),"comparisons":{}}
        bs=["Clip-K-CW-OFUL","adaptive-signed"]
        if name=="adaptive-signed" and "adaptive-scalar" in expected: bs.append("adaptive-scalar")
        for base in bs:
            if base==name or base not in expected: continue
            study={}
            for subset in ("all","clean","corrupted"):
                pairs=[(k,x) for k,x in panel.items() if subset=="all" or (k[3]=="clean")== (subset=="clean")]
                measures=defaultdict(list); cells=defaultdict(list); diffs=[]; orig=[]; own_r=[]
                for k,x in pairs:
                    a,b=map(float,(x[name]["r"],x[base]["r"]))
                    d=a-b; measures[k[-1]].append(d); diffs.append(d); orig.append(b); own_r.append(a)
                    cells[k[:-1]].append((a,b))
                if not pairs: continue
                per_cell=[]
                for group in cells.values():
                    ma,mb=np.mean(group,axis=0)
                    if mb>0: per_cell.append(float(ma/mb))
                study[subset]=dict(**ci_and_delta([np.mean(v) for v in measures.values()]),
                    pairs=len(diffs), wins=sum(d < -1e-12 for d in diffs), ties=sum(abs(d)<=1e-12 for d in diffs),
                    ratio_of_means=float(sum(own_r)/sum(orig)) if sum(orig)>0 else None,
                    cells=len(cells),cells_below_one=sum(r<1-1e-12 for r in per_cell),
                    cells_at_least_two=sum(r>=2 for r in per_cell))
            out[name]["comparisons"][base]=study
    return dict(total_runs=len(rows),cells=len({k[:-1] for k in panel}),same_tape_all=True,methods=out)
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("infile",type=Path);p.add_argument("outfile",type=Path)
    a=p.parse_args(); a.outfile.write_text(json.dumps(analyze(a.infile),indent=2)+"\n")
