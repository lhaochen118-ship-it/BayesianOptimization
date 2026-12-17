"""Deterministic subset for the finite edited-type graph."""
import argparse,itertools,json
from pathlib import Path
import numpy as np
from ico_type_graph import FIXTURES,graph,masses,evaluate,invert,oracle
def run():
    rows=[]
    for n,cap,(model,ws) in itertools.product(((5,5),(7,7)),(0,1),FIXTURES.items()):
        delta=.05
        xy,G=graph(*n,cap);P=masses(xy,*n,ws);labels=np.asarray([w[0] for w in ws])
        det=oracle(P,labels,G,delta,det=True);rp=oracle(P,labels,G,delta)[0]
        base=max(evaluate(invert(P,labels,G,delta,m),P,labels,G)['worst_correct'] for m in ('mix','bank'))
        assert det['worst_correct']>=base-1e-8
        rows.append(dict(n=list(n),cap=cap,model=model,det=det,randomized=rp,competitor=base))
    gaps=[r['det']['worst_correct']-r['competitor'] for r in rows]
    return dict(rows=rows,improved=sum(g>1e-8 for g in gaps),ties=sum(abs(g)<=1e-8 for g in gaps),mean_improvement=np.mean(gaps).item(),max_improvement=max(gaps),mean_randomized_advantage=np.mean([r['randomized']['worst_correct']-r['det']['worst_correct'] for r in rows]).item(),max_risk=max(r['det']['worst_error'] for r in rows),max_mip_bound_gap=max(abs(r['det']['dual_bound']-r['det']['worst_correct']) for r in rows))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);a=p.parse_args()
    a.out.write_text(json.dumps(run(),indent=2,default=lambda z:z.item())+'\n')
