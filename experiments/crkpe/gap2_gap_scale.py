"""Exploratory positive control: same trial setup, vary the planted top gap."""
import argparse,itertools,json,statistics,sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from experiments.crkpe.run_gap_retry import worker
from experiments.crkpe.gap2_data import fixture

def summarize(rows):
    tally={"scope":"predeclared exploratory positive control; does not alter the 15% primary gate","runs":len(rows),"conditions":{}}
    best={}
    for r in rows:
        k=(r['regime'],r['gap'],r['instance'])
        if k not in best: best[k]=int(np.argmax(fixture(r).f))
    for gap,alg in itertools.product((.025,.075),("mvr","v2-envelope","v3-gap")):
        z=[r for r in rows if r['gap']==gap and r['policy']==alg]
        tally['conditions'][str((gap,alg))]=dict(n=len(z),final_singleton=sum(x['active_final']==1 for x in z),failures=sum(x['failures'] for x in z),opt_best_recommended=sum(x['arm_recommended']==best[(x['regime'],x['gap'],x['instance'])] for x in z),median_normalized_regret=statistics.median(x['normalized_regret'] for x in z))
    return tally

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,required=True);ap.add_argument("--workers",type=int,default=2)
    a=ap.parse_args()
    jobs=[dict(regime=geo,kernel="matern32",K=8,T=4095,C_cap=8,attack=attack,instance=i,replicate=0,gap=gap)
          for geo,gap,attack,i in itertools.product(("near-tie-correlated","near-tie-separated"),(.025,.075),("clean","qa-half-cap"),range(937101,937104))]
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/"manifest.json").write_text(json.dumps(jobs,indent=2)+"\n")
    rows=[];blocks=[]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        for r,b in pool.map(worker,[(job,True) for job in jobs]):
            rows.extend(r);blocks.extend(b)
    for k,v in (("rows",rows),("blocks",blocks)):
        (a.out/(k+".jsonl")).write_text("".join(json.dumps(x,allow_nan=False,sort_keys=True)+"\n" for x in v))
    (a.out/'summary.json').write_text(json.dumps(summarize(rows),indent=2)+'\n')
if __name__=="__main__":main()
