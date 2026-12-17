"""Fresh S10-S12 checks. Not a benchmark or an asymptotic proof."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import json
import math
from pathlib import Path
import sys
import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr
from scipy.stats import beta, norm
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from bo_research.crkpe import CRKPE
from bo_research.corruption.count_protocol import CountEnv, NoiseTape, AdversaryQA, AdversaryVA, Strike

class EarlyQA(AdversaryQA):
    def __init__(self, arm, y): self.arm,self.y=arm,y
    def decide(self, ctx): return Strike("replace", self.y) if ctx.arm==self.arm else None

class PositiveVA(AdversaryVA):
    def __init__(self, arm, clip): self.arm,self.clip=arm,clip
    def decide(self, ctx):
        if ctx.arm==self.arm and ctx.eps_t>=0:
            return Strike("replace",ctx.y_clean-2*self.clip-.1)
        return None

def go(K, f, noise, *, cap, actual, sigma, B, mode, kind):
    p=CRKPE(K,sigma,len(noise),B=B,C_cap=cap,exponent=.25,mode=mode)
    best=int(np.argmax(f)); clip=B+sigma*math.sqrt(2*math.log(4*len(noise)/.1))
    adv=EarlyQA(best,-clip) if kind=="qa" else PositiveVA(best,clip) if kind=="va" else None
    env=CountEnv(f,NoiseTape(noise),C_actual=actual,adversary=adv)
    r=0.
    for t in range(1,len(noise)+1):
        arm=p.select(t); p.observe(arm,env.query(t,arm)); r+=f[best]-f[arm]
    env.check_model()
    covered=[]
    for e in p.epochs:
        if "lower" not in e: continue
        fs=f[e["active_prev"]]; target=fs[:,None]-fs[None,:]
        covered.append(bool(np.all(e["lower"]<=target+1e-10) and np.all(e["upper"]>=target-1e-10)))
    return p,env,r,bool(all(covered)) if covered else None

def focus(job):
    name,mode,kind,actual,ix=job
    rng=np.random.default_rng([20261217,701,ix])
    # 4-dimensional exact RKHS ball; seeds are independent within a profile.
    K=np.eye(4); B=1.5; v=rng.normal(size=4); f=B*v/np.linalg.norm(v)
    p,env,r,covered=go(K,f,rng.normal(0,.25,127),cap=8,actual=actual,sigma=.25,B=B,mode=mode,kind=kind)
    return name,covered,int(p.failures),bool(np.argmax(f) in p.active),env.used

def gate10():
    p,e,r,covered=go(np.eye(2),np.array([1.,0.]),np.zeros(2048),cap=3,actual=3,
                     sigma=0.,B=1.,mode="signed",kind="qa")
    g=dict(edits=e.used,active=p.active.tolist(),regret=r,certificate_covered=covered,failures=p.failures)
    assert g["edits"]==3 and g["active"]==[0] and covered is True and g["failures"]==0,g
    return g

def gate12():
    maxerr=0.
    for g in (0.,.25,1.,-1.):
        tv=2*ndtr(abs(g)/2)-1
        observed=quad(lambda y:max(0.,norm.pdf(y-g)-norm.pdf(y)),-np.inf,np.inf,epsabs=1e-11,points=None)[0]
        maxerr=max(maxerr,abs(observed-tv))
        # The reflection of the residual density lands on the target residual density.
        for y in np.linspace(-6,6,101):
            p,q=norm.pdf(y-g),norm.pdf(y)
            residue=max(0.,norm.pdf(g-y-g)-norm.pdf(g-y))
            maxerr=max(maxerr,abs(min(p,q)+residue-q))
    assert maxerr<1e-8,maxerr
    return dict(quadrature_and_density_max_abs=maxerr)
def main():
    ap=ArgumentParser();ap.add_argument("--workers",type=int,default=4);ap.add_argument("--out",type=Path,required=True)
    a=ap.parse_args()
    profiles=[("clean_at_cap","signed","clean",0),("qa_at_cap","signed","qa",8),
              ("va_at_cap","signed","va",8),("va_below_cap","signed","va",3)]
    jobs=[(*kind,j) for kind in profiles for j in range(512)]
    g10=gate10(); g12=gate12()
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        rows=list(pool.map(focus,jobs,chunksize=8))
    out={}
    for name,*_ in profiles:
        rs=[r for r in rows if r[0]==name];n=sum(r[1] is not None for r in rs);bad=sum(r[1] is False for r in rs)
        ub=float(beta.ppf(.95,bad+1,n-bad)) if bad<n else 1.
        out[name]=dict(n=n,joint_failures=bad,joint_failure_CP95_upper=ub,engine_failures=sum(r[2] for r in rs),
                       opt_lost=sum(not r[3] for r in rs),total_edits=sum(r[4] for r in rs))
        assert n==512 and ub<=.15 and not out[name]["engine_failures"],out
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(dict(S10=g10,S11=out,S12=g12),indent=2)+"\n")
if __name__=="__main__": main()
