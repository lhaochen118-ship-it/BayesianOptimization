"""Finite-quantized two-probe robust likelihood oracle; no simulation/no holdout."""
import argparse,csv,itertools,json,math
from pathlib import Path

def binpmf(n,p):
    return [math.comb(n,k)*p**k*(1-p)**(n-k) for k in range(n+1)]
def bernkl(k,n,p):
    return sum(q*math.log(q/z) for q,z in ((k/n,p),(1-k/n,1-p)) if q)*n
def scores(n,p):
    weights=binpmf(n,p)
    values=[bernkl(k,n,p) for k in range(n+1)]
    return list(zip(values,weights))
def tail(groups,threshold):
    return math.fsum(w for d,w in groups if d>=threshold-1e-12)
def alternatives(n0,n1,c):
    states=list(itertools.product(range(n0+1),range(n1+1)))
    neighbors={}
    for a,b in states:
        neighbors[a,b]=[(j,k) for j in range(max(0,a-c),min(n0,a+c)+1)
                        for k in range(max(0,b-c+abs(j-a)),min(n1,b+c-abs(j-a))+1)]
    return states,neighbors
def fit(n0,n1,c,models,delta):
    states,neighbors=alternatives(n0,n1,c)
    joint_masks={s:0 for s in states}; box_masks=joint_masks.copy(); lr_masks=joint_masks.copy()
    def logit(p): return math.log(p)-math.log1p(-p)
    w0,w1=(logit(p1)-logit(p0) for p0,p1 in zip(*models))
    lr={(a,b):w0*a+w1*b for a,b in states}
    lr_ext={s:(min(lr[q] for q in neighbors[s]),max(lr[q] for q in neighbors[s])) for s in states}
    for i,(p0,p1) in enumerate(models):
        u=scores(n0,p0);v=scores(n1,p1)
        tab={(a,b):(u[a][0]+v[b][0],u[a][1]*v[b][1]) for a,b in states}
        dist=sorted(tab.values(),reverse=True); total=start=0
        pvals={}
        while start<len(dist):
            end=start
            while end<len(dist) and dist[end][0]>=dist[start][0]-1e-12: end+=1
            total+=math.fsum(w for _,w in dist[start:end])
            for d,_ in dist[start:end]:pvals[d]=total
            start=end
        pv0=[tail(u,d) for d,_ in u];pv1=[tail(v,d) for d,_ in v]
        sign=1 if i==0 else -1
        lr_dist=sorted([(sign*lr[q],tab[q][1]) for q in states])
        t_cum=0.0; ix=0
        while ix<len(lr_dist):
            j=ix
            while j<len(lr_dist) and lr_dist[j][0]<=lr_dist[ix][0]+1e-12: j+=1
            t_cum+=math.fsum(q[1] for q in lr_dist[ix:j])
            if t_cum>=1-delta: break
            ix=j
        lr_quantile=lr_dist[ix][0]
        for s in states:
            robust_p=max(pvals[tab[q][0]] for q in neighbors[s])
            if robust_p>delta:joint_masks[s]|=1<<i
            if (lr_ext[s][0] if i==0 else -lr_ext[s][1])<=lr_quantile+1e-12:lr_masks[s]|=1<<i
            a,b=s
            if max(pv0[max(0,a-c):min(n0,a+c)+1])>delta/2 and max(pv1[max(0,b-c):min(n1,b+c)+1])>delta/2:box_masks[s]|=1<<i
    rows=[]
    for i,(p0,p1) in enumerate(models):
        w0=binpmf(n0,p0);w1=binpmf(n1,p1)
        for method,mask in [('joint',joint_masks),('per_probe',box_masks),('likelihood_ratio',lr_masks)]:
            robust=math.fsum(w0[a]*w1[b] for a,b in states if all(mask[q]==(1<<i) for q in neighbors[a,b]))
            err=math.fsum(w0[a]*w1[b] for a,b in states if any(mask[q]==(1<<(1-i)) for q in neighbors[a,b]))
            assert err<=delta+1e-12
            rows.append(dict(world=i,method=method,guaranteed_certification=robust,possible_error=err,cap=c,n0=n0,n1=n1,delta=delta,p00=models[0][0],p01=models[0][1],p10=models[1][0],p11=models[1][1]))
    return rows
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):raise ValueError('out must be empty')
    rows=[]
    for (n0,n1),c,models in itertools.product(((8,8),(12,12),(18,8),(16,16),(24,24)),(0,1,2,3,5),(((.15,.25),(.65,.75)),((.25,.25),(.65,.65)),((.18,.80),(.74,.30)),((.40,.42),(.62,.65)))):
        rows.extend(fit(n0,n1,c,models,.05))
    s={}
    for i,other in enumerate(('per_probe','likelihood_ratio'),1):
        compare=[rows[k]['guaranteed_certification']-rows[k+i]['guaranteed_certification'] for k in range(0,len(rows),3)]
        k=max(range(len(compare)),key=compare.__getitem__);w=min(range(len(compare)),key=compare.__getitem__)
        s[other]=dict(comparisons=len(compare),positive=sum(x>1e-12 for x in compare),negative=sum(x< -1e-12 for x in compare),unchanged=sum(abs(x)<=1e-12 for x in compare),average_delta=sum(compare)/len(compare),max_false_certification=max(r['possible_error'] for r in rows),best_set=rows[3*k:3*k+3],worst_set=rows[3*w:3*w+3])
    with (out/'rows.csv').open('w',newline='') as f:
        wri=csv.DictWriter(f,fieldnames=list(rows[0]));wri.writeheader();wri.writerows(rows)
    (out/'summary.json').write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(s))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--out',type=Path,required=True);main(a.parse_args().out)
