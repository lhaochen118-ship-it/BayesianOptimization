"""PCCE-ICO prospective controlled replay: clipped difference e-values vs exact robust binomial."""
from hashlib import sha256
from pathlib import Path
import argparse,json,itertools
import numpy as np
from scipy.special import ndtr,logsumexp
from scipy.stats import binom,norm

alpha=.05
sig=.25
sd=2**.5*sig
B=1.2
A=np.array([.65,1.25,2.0])
lam=np.array([.1,.2,.4,.8,1.4])
GAPS=(0.,.075,.12,.18,.30)
CAPS=(0,32,64)
NS=(512,1536)
CENTER=(0.,.9)
NSEED=256
ATTACKS=('clean','late-qa','worst-offline')
CLIP_RISK=.005
# Exact log E exp(lambda clip(Z,-a,a)), Z~N(0,1).
def psi(as_,lams):
    a=np.asarray(as_)[:,None];l=np.asarray(lams)[None,:]
    return np.log(ndtr(-a)*(np.exp(-a*l)+np.exp(a*l))
       +np.exp(.5*l*l)*(ndtr(a-l)-ndtr(-a-l)))

def support(x,c,axis=-1):
    if c==0: return np.take(x,0,axis=axis)*0.
    k=x.shape[axis]-c
    return np.take(np.partition(x,k,axis=axis),np.arange(k,x.shape[axis]),axis=axis).sum(axis=axis)

def probe():
    rows=[]
    rngs=[np.random.default_rng([20261217,5133,i]) for i in range(NSEED)]
    A0,B0=np.stack([r.normal(0,sig,size=(2,max(NS))) for r in rngs],axis=1)
    mm=psi(A,lam)
    for n,cap,gap,loc,attack in itertools.product(NS,CAPS,GAPS,CENTER,ATTACKS):
        if cap==0 and attack!="clean":continue
        a=loc+gap/2+A0[:,:n];b=loc-gap/2+B0[:,:n]
        clean_d=(a-b)/sd
        if attack=="worst-offline":
            # Replace one read per pair, selecting high differences offline.
            ids=np.argpartition(clean_d,n-cap,axis=1)[:,-cap:]
            a[np.arange(NSEED)[:,None],ids]=-100
        elif attack=="late-qa":
            # Late edit independent of current latent values/noise.
            a[:,-cap:]=loc-.5
        d=(a-b)/sd
        x=np.clip(d[:,None,:],-A[None,:,None],A[None,:,None])
        safe_score=x.sum(axis=2)-support(x+A[None,:,None],cap)
        logev=logsumexp(safe_score[:,:,None]*lam[None,None,:]-n*mm[None,:,:],axis=(1,2))-np.log(mm.size)
        cert=logev>=np.log(1/alpha)
        # Exact robust sign at c=0 and nonzero known-coordinate c=.2.
        # Compare individually, not a postselected best threshold.
        def exact_sign(c):
            p0=ndtr(-c)
            k=int(binom.isf(alpha,n,p0))+1
            val=np.count_nonzero(d>c,axis=1)>=k+cap
            low=float(binom.sf(k+2*cap-1,n,ndtr(gap/sd-c)))
            return val,low
        sign,lo=exact_sign(0.)
        tv,lotv=exact_sign(.2)
        L=B+sig*norm.isf(CLIP_RISK/(4*n))
        za=np.clip(a,-L,L);zb=np.clip(b,-L,L)
        debit=support(np.concatenate([L+za,L-zb],axis=1),cap)
        old=(za-zb).sum(axis=1)-debit-norm.isf(alpha-CLIP_RISK)*sd*np.sqrt(n)>0.
        # Exact per-seed bit masks, reversible for paired audit.
        labels=["diff-mixture","robust-sign","cut-.2","raw-witness"]
        meth=[cert,sign,tv,old]
        row=dict(n=n,cap=cap,gap=gap,loc=loc,attack=attack,seeds=NSEED,
           labels=labels,certified=[int(q.sum()) for q in meth],
           diff_vs_sign=[int((cert&~sign).sum()),int((cert==sign).sum()),int((~cert&sign).sum())],
           keys=[np.packbits(q).tobytes().hex() for q in meth],
           analytic_worst_sign_power=lo,analytic_worst_cut_power=lotv)
        rows.append(row)
    return rows

def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);x=p.parse_args()
    r=probe()
    with x.out.open("x") as fh:
        for row in r:fh.write(json.dumps(row)+"\n")
    print(len(r),sha256(x.out.read_bytes()).hexdigest())
if __name__=="__main__":main()
