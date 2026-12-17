"""Direction C: enumerable hard-count graph oracle, composite Bernoulli models."""
import argparse
import itertools
import json
import math
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix
FIXTURES = {
 'simple':[(0,.19,.24),(1,.75,.67)],
 'offset':[(0,.10,.37),(0,.32,.67),(0,.60,.89),
           (1,.37,.10),(1,.67,.32),(1,.89,.60)],
 'xor':[(0,.16,.16),(0,.84,.84),(1,.16,.84),(1,.84,.16)],
 'fold':[(0,.23,.23),(0,.79,.77),(1,.51,.48),(1,.49,.63)],
}
def graph(n0,n1,C):
    xy=np.array(list(itertools.product(range(n0+1),range(n1+1))))
    A=np.abs(xy[:,None,:]-xy[None,:,:]).sum(2)<=C
    return xy,[np.flatnonzero(a) for a in A]
def masses(xy,n0,n1,ws):
    def pmf(n,p):
        return np.array([math.comb(n,k)*p**k*(1-p)**(n-k) for k in range(n+1)])
    return np.array([pmf(n0,p)[xy[:,0]]*pmf(n1,q)[xy[:,1]] for _,p,q in ws])
def evaluate(x,P,labels,g):
    certify=[]; false=[]
    for p,k in zip(P,labels):
        certify.append(p@np.array([x[v,k].min() for v in g]))
        false.append(p@np.array([x[v,1-k].max() for v in g]))
    return dict(worst_correct=min(certify),worst_error=max(false),per_world_correct=certify,per_world_error=false)
def invert(P,labels,g,delta,method):
    W,N=P.shape
    plaus=np.zeros((N,2),bool)
    for i,(p,k) in enumerate(zip(P,labels)):
        rivals=P[labels!=k]; valid=np.ones(N,bool)
        if method=='mix':
            scores=[np.log(p)-np.log(rivals.mean(0))]; alpha=delta
        elif method=='types':
            scores=[np.log(p)]; alpha=delta
        else:
            scores=[np.log(p)-np.log(q) for q in rivals]; alpha=delta/len(rivals)
        for l in scores:
            order=np.argsort(l)
            r=np.searchsorted(np.cumsum(p[order]),alpha,side='right')
            thresh=l[order[r]]
            accepted=l>=thresh-1e-12
            valid&=np.array([np.any(accepted[v]) for v in g])
        plaus[:,k]|=valid
    return (plaus & (plaus.sum(1,keepdims=True)==1)).astype(float)
def oracle(P,labels,g,delta,det=False):
    W,N=P.shape; H=2*N; size=H+2*W*N+1; col=[]; row=[]; val=[]; rhs=[]
    def push(xs,b):
        row.extend([len(rhs)]*len(xs))
        for c,v in xs: col.append(c); val.append(v)
        rhs.append(b)
    for i in range(N): push(((2*i,1),(2*i+1,1)),1)
    for j,(p,k) in enumerate(zip(P,labels)):
        us=H+2*j*N; es=us+N
        for n,vs in enumerate(g):
            for v in vs:
                push(((us+n,1),(2*v+k,-1)),0)
                push(((2*v+1-k,1),(es+n,-1)),0)
        push([(es+n,pn) for n,pn in enumerate(p)],delta)
        push([(size-1,1)]+[(us+n,-pn) for n,pn in enumerate(p)],0)
    mat=coo_matrix((val,(row,col)),shape=(len(rhs),size)).tocsr()
    obj=np.zeros(size);obj[-1]=-1
    if det:
        ii=np.zeros(size);ii[:H]=1
        p=milp(obj,integrality=ii,bounds=Bounds(0,1),constraints=LinearConstraint(mat,-np.inf,np.array(rhs)),options={'time_limit':3.,'mip_rel_gap':1e-8})
        assert p.status==0, p.message
        ev=evaluate(np.round(p.x[:H].reshape(N,2)),P,labels,g)
        assert ev['worst_error']<=delta+1e-9 and abs(ev['worst_correct']+p.mip_dual_bound)<=1e-8
        ev['dual_bound']=-p.mip_dual_bound
        return ev
    r=linprog(obj,A_ub=mat,b_ub=rhs,bounds=(0,1),method='highs',options={'dual_feasibility_tolerance':1e-9,'primal_feasibility_tolerance':1e-9})
    assert r.success, r.message
    y=np.minimum(r.ineqlin.marginals,0)
    dual_upper=-(np.dot(y,np.array(rhs))+np.minimum(obj-mat.T@y,0).sum())
    x=np.clip(r.x[:H].reshape(N,2),0,1)
    x=x/np.maximum(1,x.sum(1,keepdims=True))
    raw=evaluate(x,P,labels,g)
    x *= min(1,delta/max(raw['worst_error'],1.e-100))
    v=evaluate(x,P,labels,g)
    assert v['worst_error']<=delta+1e-13
    assert v['worst_correct']>=-r.fun-1e-7 and dual_upper-v['worst_correct']<=1e-7, (v['worst_correct'], -r.fun, dual_upper, raw['worst_error'], delta, mat.shape)
    v['dual_bound']=dual_upper
    # Deterministic rounding, NOT the deterministic optimum.
    ar=np.zeros_like(x); success=(x.max(1)>=.5)
    ar[np.flatnonzero(success),x.argmax(1)[success]]=1
    return v,evaluate(ar,P,labels,g),int(np.any((x>1e-8)&(x<1-1e-8),axis=1).sum())
def run():
    rows=[]
    for n,C,delta,(fixture,ws) in itertools.product(((5,5),(7,7),(10,7),(10,10),(12,12)),(0,1,2),(.05,.10),FIXTURES.items()):
        xy,G=graph(*n,C);P=masses(xy,*n,ws);labels=np.array([z[0] for z in ws])
        np.testing.assert_allclose(P.sum(1),1.,atol=2e-14,rtol=0)
        vals={m:evaluate(invert(P,labels,G,delta,m),P,labels,G) for m in ('types','mix','bank')}
        vals['LP'],vals['round'],fractional=oracle(P,labels,G,delta)
        for m in ('types','mix','bank'):
            assert vals[m]['worst_error']<=delta+1e-12 and vals[m]['worst_correct']<=vals['LP']['dual_bound']+1e-9
        rows.append(dict(n0=n[0],n1=n[1],cap=C,delta=delta,model=fixture,results=vals,fractional_nodes=fractional))
    summary={}
    for f in tuple(FIXTURES)+('overall',):
        rr=[r for r in rows if r['model']==f or f=='overall'];w=lambda r,m:r['results'][m]['worst_correct']
        gains=[w(r,'LP')-max(w(r,m) for m in ('mix','bank')) for r in rr]
        summary[f]=dict(n=len(rr),LP_mean=float(np.mean([w(r,'LP') for r in rr])),mean_gap_vs_both=max(0,float(np.mean(gains))),worst_false_risk_ratio=max(r['results']['LP']['worst_error']/r['delta'] for r in rr),max_round_risk_ratio=max(r['results']['round']['worst_error']/r['delta'] for r in rr),round_unsafe=sum(r['results']['round']['worst_error']>r['delta']+1e-12 for r in rr),improved=sum(d>1e-8 for d in gains),tied=sum(abs(d)<=1e-8 for d in gains),max_gap=max(gains),fractional=sum(r['fractional_nodes']>0 for r in rr),dual_gap=max(r['results']['LP']['dual_bound']-w(r,'LP') for r in rr),max_types_gap_vs_mix=max(w(r,'types')-w(r,'mix') for r in rr),mean_types_gap_vs_mix=float(np.mean([w(r,'types')-w(r,'mix') for r in rr])))
    return {'summary':summary,'rows':rows}
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--out',type=Path)
    args=a.parse_args()
    r=run()
    if args.out:
        args.out.write_text(json.dumps(r,indent=2,default=lambda z:z.item())+'\n')
    print(json.dumps(r['summary'],indent=2,default=lambda z:z.item()))
