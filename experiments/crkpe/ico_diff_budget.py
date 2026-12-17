"""Outcome-independent exact sign-test power table and adjacent smoke checks."""
from pathlib import Path
import argparse,itertools,json,numpy as np
from scipy import integrate
from scipy.special import ndtr
from scipy.stats import binom,norm
from ico_diff_test_probe import A,lam,psi,sd,alpha
def smoke():
    for a,l in itertools.product(A,lam):
        mgf=integrate.quad(lambda z: np.exp(l*z)*norm.pdf(z),-a,a)[0]+ndtr(-a)*(np.exp(l*a)+np.exp(-l*a))
        assert abs(np.exp(psi([a],[l])[0,0])-mgf)<1e-12
    for n,c in itertools.product((10,50,512,1536),(0.,.2,.5)):
        p0=ndtr(-c);k=int(binom.isf(alpha,n,p0))+1
        assert binom.sf(k-1,n,p0)<=alpha+1e-14<binom.sf(k-2,n,p0)
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    smoke()
    n=np.arange(1,8193)
    rows=[]
    for d,C,c in itertools.product((.075,.12,.18,.30),(0,32,64),(0.,.2,"target-midpoint")):
        v=d/(2*sd) if c=="target-midpoint" else c
        k=binom.isf(alpha,n,ndtr(-v)).astype(np.int64)+1
        power=binom.sf(k+2*C-1,n,ndtr(d/sd-v))
        i=np.flatnonzero(power>=.8)
        rows.append(dict(delta=d,cap=C,threshold=c,threshold_value=v,
                         minimum_pairs_for_80_pct=int(n[i[0]]) if i.size else None,
                         worst_power_at_512=float(power[511]),worst_power_at_1536=float(power[1535])))
    with a.out.open("x") as fh:json.dump(rows,fh,indent=2);fh.write("\n")
if __name__=="__main__":main()
