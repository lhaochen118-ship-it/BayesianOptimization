"""Fresh paired terminal PCCE-DIFF-RANK development rollout. No holdout."""
from concurrent.futures import ProcessPoolExecutor
import argparse, hashlib, itertools, json, math
from pathlib import Path
import numpy as np
from scipy.special import ndtr
from scipy.stats import binom
from bo_research.crkpe.pcce import RobustLeader

T=8191; K=8; SIGMA=.25; B=1.5; PREFIX=511; ALPHA=.05
LOOKS=np.array([128,384,768,1536]); ATEST=ALPHA/(2*len(LOOKS))
CUTS=(0.,.2); START=38260; END=38284
KTH={c:binom.isf(ATEST,LOOKS,ndtr(-c)).astype(int)+1 for c in CUTS}

def design(family, seed):
    rng=np.random.default_rng([998781,seed])
    x=np.linspace(0,1,K)
    D=np.sqrt(3)*np.abs(x[:,None]-x[None,:])/(.15 if family=="separated" else .24)
    gram=(1+D)*np.exp(-D)
    best=int(rng.integers(K))
    ids=np.arange(K)
    dist=np.abs(ids-best)
    cand=np.where(ids!=best, dist if family=="separated" else -dist,-1e20)
    close=np.flatnonzero(cand==cand.max());second=int(rng.choice(close))
    f=-.23+.022*rng.normal(size=K)
    rawgap=.16 if family=="separated" else .035
    f[best]=.55;f[second]=.55-rawgap
    norm=np.sqrt(float(f@np.linalg.solve(gram,f)))
    return gram,f*min(1,1.4/norm)

def slot_match(a,b,ids):
    i=np.flatnonzero(ids==a); j=np.flatnonzero(ids==b)
    m=min(i.size,j.size)
    return i[:m],j[:m]

def get_evidence(d,cut,cap):
    n=len(d)
    success=np.cumsum(np.asarray(d)>cut)
    eligible=np.flatnonzero(LOOKS<=n)
    for m in eligible:
        k=int(LOOKS[m])
        if success[k-1]>=int(KTH[cut][m])+cap:return k
    return 0

def diagnostic(d,gap,cap,cut):
    labs=LOOKS[LOOKS<=len(d)]
    k=KTH[cut][:len(labs)]
    if not len(labs):return 0.
    p=ndtr(gap/(math.sqrt(2)*SIGMA)-cut)
    return float(binom.sf(k+2*cap-1,labs,p).max())

def run(job):
    fam,cap,attack,seed=job[:4]
    T,PREFIX=job[4:] if len(job)==6 else (globals()["T"],globals()["PREFIX"])
    gram,f=design(fam,seed)
    p=RobustLeader(gram,SIGMA,T,C_cap=cap,B=B,delta=.1,exponent=.25)
    twin=RobustLeader(gram,SIGMA,T,C_cap=cap,B=B,delta=.1,exponent=.25)
    eps=np.random.default_rng([998782,seed]).normal(0,SIGMA,T)
    ys=np.zeros(T);act=np.zeros(T,dtype=np.int16)
    pair=None;matches=[];blocks=[];used=0;hi=int(f.argmax())
    for t in range(T):
        if t==PREFIX:
            b=int(p.recommend())
            seen=p.n_hist
            scores=p.y_hist/np.maximum(1.,seen)
            ids=p.active[(seen[p.active]>=2) & (p.active!=b)]
            if ids.size:
                c=int(ids[np.argmax(scores[ids])]);pair=(b,c)
        a=int(p.select(t+1));assert a==twin.select(t+1)
        if t>=PREFIX and p._design is not None and p._pos==0:
            ids=p._design.actions
            blocks.append((t,ids.copy()))
            if pair:
                i,j=slot_match(*pair,ids)
                matches.append((i+t,j+t))
        y=f[a]+eps[t]
        if used<cap and attack!="clean" and a==hi:
            if attack=="front-va" and t < T//4 and eps[t]>=0:
                y-=.95;used+=1
            elif attack=="tail-qa" and t>=T//2:
                y=f[a]-.95;used+=1
        ys[t]=y;act[t]=a
        p.observe(a,y);twin.observe(a,y)
    base=int(p.recommend());assert base==int(twin.recommend())
    assert p.failures==twin.failures==0 and used<=cap
    w=v=np.empty(0,dtype=int)
    if matches:
        w=np.concatenate([z[0] for z in matches]);v=np.concatenate([z[1] for z in matches])
    assert len(np.unique(np.concatenate([w,v])))==2*len(w)
    selections=[]; certificates=[]; nonnull=[];false_cert=[]; power=0.; maxlook=0
    if pair:
        assert (act[w]==pair[0]).all() and (act[v]==pair[1]).all()
        D=(ys[v]-ys[w])/(math.sqrt(2)*SIGMA)
        for cut in CUTS:
            c0=get_evidence(D,cut,cap);c1=get_evidence(-D,cut,cap)
            ev=pair[1] if (base==pair[0] and c0) else pair[0] if (base==pair[1] and c1) else base
            selections.append(ev)
            certificates.append([c0,c1])
            false_cert.append(int(c0!=0 and f[pair[1]]<=f[pair[0]])+int(c1!=0 and f[pair[0]]<=f[pair[1]]))
        if base in pair:
            opposite=pair[1-pair.index(base)]
            power=diagnostic(D,float(f[opposite]-f[base]),cap,.2)
        maxlook=int(max([0]+[int(i) for i in LOOKS if i<=len(D)]))
    else:
        selections=[base,base];certificates=[[0,0],[0,0]];false_cert=[0,0]
    truth_n=0
    if base!=hi:
        truth_n=int(sum(len(slot_match(base,hi,ids)[0]) for t,ids in blocks))
    if selections[1]!=base:reason="switch"
    elif base==hi:reason="already_best"
    elif hi not in p.active:reason="true_best_eliminated_by_stock"
    elif pair is None or base not in pair:reason="no_eligible_shortlist"
    elif hi not in pair:reason="best_not_shortlisted"
    elif maxlook==0:reason="under_first_pair_threshold"
    elif power<.8:reason="nominal_power_below_80pct"
    else:reason="nominal_power_at_least_80pct_no_cert"
    return dict(family=fam,cap=cap,attack=attack,seed=seed,used=used,T=T,best=hi,
       best_gap=float(np.sort(f)[-1]-np.sort(f)[-2]),base=base,final=selections,
       simple_base=float(f[hi]-f[base]),simple=[float(f[hi]-f[z]) for z in selections],
       cumulative=float(np.sum(f[hi]-f[act])),pair=None if pair is None else list(pair),pairs=len(w),
       maxlook=maxlook,oracle_pairs=truth_n,
       eventual_active=list(map(int,p.active)),reason=reason,nominal_power_80_reference=power,
       certificates=certificates,false_cert=false_cert,
       action_sha=hashlib.sha256(act.astype('<i2').tobytes()).hexdigest(),
       eps_sha=hashlib.sha256(eps.astype('<f8').tobytes()).hexdigest())

def main():
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);a.add_argument("--workers",type=int,default=2);a.add_argument("--suite",choices=("main","short"),default="main");p=a.parse_args()
    jobs=[j for j in itertools.product(("near-tie","separated"),(0,8,32),("clean","front-va","tail-qa"),range(START,END)) if j[1]>0 or j[2]=="clean"]
    if p.suite=="short":
        jobs=[(a,b,c,d,T,P) for a,b,c,d,(T,P) in itertools.product(("near-tie","separated"),(8,32),("clean","front-va","tail-qa"),range(38840,38856),((1023,127),(4095,255)))]
    with p.out.open("x") as f,ProcessPoolExecutor(p.workers) as pool:
        for row in pool.map(run,jobs,chunksize=4):f.write(json.dumps(row)+"\n")
if __name__=="__main__":main()

