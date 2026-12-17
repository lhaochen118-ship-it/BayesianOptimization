"""Adaptive clean-reference deleted-KL: exact transcript masses, float64 logs."""
import argparse,csv,itertools,json,math
from collections import defaultdict
from pathlib import Path
from ico_t1_exact import MODELS,RULES,routes
def audit(model,rule,n,k):
    p,q=MODELS[model]
    # Encode both action and y, allowing denominator exactly 16**t at each depth.
    m={0:(1,1,(0,0))}
    for t in range(n):
        nxt={}
        for h,(ref,alt,occ) in m.items():
            for a,aw in routes(rule,t,h):
                sim=p[a] if occ[a]<k[a] else q[a];v=list(occ);v[a]+=1
                for y,pw,qw in ((0,4-p[a],4-sim),(1,p[a],sim)):
                    nxt[4*h+2*a+y]=(ref*aw*pw,alt*aw*qw,tuple(v))
        m=nxt
    den=16**n
    assert sum(r for r,_,_ in m.values())==sum(s for _,s,_ in m.values())==den
    kl=math.fsum((r/den)*math.log(r/s) for r,s,_ in m.values() if r)
    coef=[sum(r*max(0,v[a]-k[a]) for r,s,v in m.values())/den for a in range(2)]
    armkl=[(i*math.log(i/j)+(4-i)*math.log((4-i)/(4-j)))/4 for i,j in zip(p,q)]
    rhs=sum(x*y for x,y in zip(coef,armkl));err=abs(kl-rhs); assert err < 4e-13
    # Reveals Jensen gap; replacing E[(N-k)+] by (EN-k)+ is not an identity.
    naive=sum(max(0,sum(r*v[a] for r,s,v in m.values())/den-k[a])*armkl[a] for a in range(2))
    return [model,rule,n,*k,kl,rhs,naive,err]
def main(out):
    out.mkdir(exist_ok=True,parents=True)
    if any(out.iterdir()):raise ValueError('out must be empty')
    rows=[audit(m,r,n,k) for m,r,n in itertools.product(list(MODELS)[:4],RULES,(2,3,4,5,6)) for k in itertools.product(range(3),repeat=2) if sum(k)<=2]
    with (out/'rows.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(('model','policy','n','k0','k1','path_kl','tail_kl','naive_kl','abs_error'));w.writerows(rows)
    s=dict(rows=len(rows),identity_violations=0,naive_smaller_rows=sum(v[6]-v[7]>1e-10 for v in rows),maximum_absolute_error=max(v[-1] for v in rows))
    (out/'summary.json').write_text(json.dumps(s,indent=2)+'\n'); print(s)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);main(p.parse_args().out)
