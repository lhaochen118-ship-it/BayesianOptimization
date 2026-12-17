"""Controlled Gaussian-mechanism experiment, not actual PCCE action replay."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import NormalDist
import argparse,itertools,json,math
import numpy as np
from bo_research.crkpe.cross_epoch_witness import CrossEpochWitness

SIZES={"even":(128,)*8,"dyadic":(8,8,16,32,64,128,256,512)}
sigma=.25; T=1024; B=1.; dz=.04; dc=.01
L=B+sigma*math.sqrt(2*math.log(2*T/dc))
z_terminal=NormalDist().inv_cdf(1-dz)
z_any=NormalDist().inv_cdf(1-dz/8)

def instance(job):
    layout,gap,cap,attack,seed=job
    sizes=SIZES[layout]; f=np.array([gap/2,-gap/2]); F=np.eye(2)
    ghost=np.random.default_rng([612702,seed]).normal(0,sigma,T)
    new=lambda:CrossEpochWitness([1,-1],B=B,sigma=sigma,L=L,cap=cap,delta=dz,rho=(T/4)*sigma**2/3)
    pooled=new();uniform=CrossEpochWitness([1,-1],B=B,sigma=sigma,L=L,cap=cap,delta=dz,rho=sigma**2*sum(4/n for n in sizes)/3); prev=0.; t=0; n_used=0; out=[]
    for b,n in enumerate(sizes):
        # Counts adapt to the prior dirty block mean only. Every selected slot,
        # both weights and normalization fixed before that block's responses.
        frac=.72 if prev>.05 else .28 if prev<-.05 else .50
        a=max(1,min(n-1,int(n*frac))); a_j=n-a
        ids=(np.diff(np.arange(n+1)*a//n)==0).astype(np.int64)
        unit=np.where(ids==0,1/a,-1/a_j)
        m=a*a_j/n
        pooled.commit(F[ids],m*unit,m); uniform.commit(F[ids],unit,1)
        last=new(); last.commit(F[ids],m*unit,m)
        eps=ghost[t:t+n];clean=f[ids]+eps; y=clean.copy()
        if attack=="late-qa" and b>=4: elig=np.flatnonzero(ids==0)
        elif attack=="early-va" and b<4: elig=np.flatnonzero((ids==0)&(eps>=0))
        else: elig=np.empty(0,dtype=np.int64)
        k=min(elig.size,cap-n_used)
        if k:
            # In-range replacements. Late adversary is query-aware, not noise-aware.
            y[elig[:k]]=-.55;n_used+=k
        assert n_used<=cap
        p=pooled.close(y); u=uniform.close(y); lb=last.close(y); 
        k0=last.bound(fixed_z=z_terminal); ka=last.bound(fixed_z=z_any)
        prev=float(unit@y);t+=n
        out.append((p.lower,u.lower,k0.lower,ka.lower,p.edits,p.noise,lb.edits,ka.noise,a))
    q=np.array(out)
    return dict(layout=layout,gap=gap,cap=cap,attack=attack,seed=seed,edits=n_used,
        terminal=q[-1,:4].tolist(), ever_any=(q[:,[0,1,3]]>0).any(axis=0).tolist(),
        unsafe_any=(q[:,[0,1,3]]>gap+1e-10).any(axis=0).tolist(),
        terminal_components=q[-1,4:].tolist(),blocks=len(out))
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);p.add_argument("--workers",type=int,default=3);a=p.parse_args()
    jobs=list(itertools.product(SIZES,(0.,.075,.18,.30),(0,8,32),("clean","late-qa","early-va"),range(97100,97164)))
    # Omit duplicate C=0 attack labels.
    jobs=[j for j in jobs if j[2] or j[3]=="clean"]
    with a.out.open("x") as f,ProcessPoolExecutor(a.workers) as pool:
        for r in pool.map(instance,jobs,chunksize=24):
            f.write(json.dumps(r)+"\n")
if __name__=="__main__":main()
