"""Separated-means power / harmful-switch control for a **given** two-arm shortlist."""
import argparse,itertools,json
from pathlib import Path
import numpy as np
from pcce_terminal_pilot import decisions
def main():
    p=argparse.ArgumentParser();p.add_argument("outfile",type=Path);out=p.parse_args().outfile
    rows=[]
    for n,cap,gap,attack in itertools.product([64,256],[4,16],[-.20,.025,.10,.30],["clean","lateQA","lateVA"]):
        counts=[0,0,0]
        for seed in range(128):
            ar=np.random.default_rng([20261217,4470,seed]).normal(0,.25,(2,n))
            mu=np.array([0.,gap]);z=ar+mu[:,None]
            if attack!="clean":
                # Push true best downward; query-only QA sees no clean noise; VA uses it.
                j=int(np.argmax(mu));idx=np.arange(n) if attack=="lateQA" else np.flatnonzero(ar[j]>=0)
                idx=idx[:cap]
                z[j,idx]=-.5 if attack=="lateQA" else np.clip(z[j,idx]-.75,-1.5,1.5)
            point,rec,sw=decisions(z,[0,1],cap)
            counts[0]+=sw;counts[1]+=int(sw and gap<0);counts[2]+=int(point==int(gap>0))
        rows.append(dict(per_arm=n,cap=cap,gap=gap,attack=attack,n_seeds=128,certified_switches=counts[0],false_switches=counts[1],point_correct=counts[2]))
    with out.open("x") as f:json.dump(rows,f,indent=2);f.write("\n")
if __name__=="__main__":main()
