"""Check primal/dual quality on the prior Kaggle inputs, not a new BO benchmark."""
import argparse,csv,json,math,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from bo_research.crkpe.gap_witness import solve_witness
from bo_research.crkpe.gap_dual_check import check_dual

def main():
    p=argparse.ArgumentParser();p.add_argument("input",type=Path);p.add_argument("out",type=Path);a=p.parse_args()
    rows=list(csv.DictReader(a.input.open())); vals=[]
    for x in rows:
        geo,n,C,seed=x["geometry"],int(x["n"]),int(x["C_cap"]),int(x["seed"])
        rng=np.random.default_rng([seed,8841]); m,r=8,4
        F=rng.normal(size=(m,r))
        if geo=="near_collinear": F[:,1:]*=.07
        F/=np.maximum(1.,np.linalg.norm(F,axis=1))[:,None]
        counts=np.ones(m,dtype=int)+rng.multinomial(n-m,np.full(m,1/m)); i,j=sorted(rng.choice(m,2,replace=False))
        h=F[i]-F[j]; B,sig,delta=1.5,.25,.1; L=B+sig*math.sqrt(2*math.log(4*n/delta))
        sd=sig*math.sqrt(2*math.log(4*m*m/delta)); w=solve_witness(F,counts,h,C,B,sd,L,1.,maxiter=180)
        d=check_dual(F,counts,h,w.weights,C,B,sd,L)
        remote=float(x["oracle_radius"])
        assert d.lower<=remote+1e-7 and d.lower<=w.width+1e-8, (x,d,w)
        vals.append(dict(seed=seed,geometry=geo,n=n,cap=C,remote_radius=remote,local_radius=w.width,lower=d.lower,
                         local_exact_radius_error=abs(w.width-remote),ratio=d.lower/max(remote,1e-15)))
    rr=np.array([x["ratio"] for x in vals])
    summary=dict(n=len(vals),weak_duality_violations=0,median_dual_over_kaggle_primal=float(np.median(rr)),
        min_dual_over_kaggle_primal=float(rr.min()),count_relative_gap_le_1percent=int(np.sum(rr>=.99)),
        max_local_replay_radius_error=max(x["local_exact_radius_error"] for x in vals))
    a.out.write_text(json.dumps(dict(summary=summary,rows=vals),indent=2)+"\n")
    print(json.dumps(summary))
if __name__=="__main__":main()
