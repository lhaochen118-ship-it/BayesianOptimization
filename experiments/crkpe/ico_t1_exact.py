"""Exact finite transcript audit of adaptive clean-reference TV/KL necessary conditions.
Usage: python experiments/crkpe/ico_t1_exact.py --out <new directory>.
Bernoulli model and routing probabilities have denominator four. Every n-round
trajectory probability is an integer numerator over 16**n: results here are
not Monte Carlo. Gaussian scalar cross-checks are labeled floating point.
"""
import argparse, math, csv, json, itertools
from collections import defaultdict
from pathlib import Path

MODELS = {
 'unchanged': ((1,3),(1,3)), 'alternate_sign': ((3,1),(1,3)),
 'one_informative': ((2,1),(2,3)), 'asymmetric': ((3,1),(2,3)),
 'opposite_endpoints': ((4,0),(0,4)), 'partial_singular': ((0,3),(0,1))}
RULES=('fixed0','alternate','follow_last','switch_on_zero','random_adaptive')
def routes(rule,t,h):
    last=h%4; a,y=divmod(last,2)
    if rule=='fixed0': p=0
    elif rule=='alternate': p=4*(t%2)
    elif rule=='follow_last': p=4*y if t else 0
    elif rule=='switch_on_zero': p=4*(a if y else 1-a) if t else 4
    else: p=(3 if y else 1) if t else 2
    return [(i,v) for i,v in enumerate((4-p,p)) if v]
def atoms(p,q):
    # Maximal Bernoulli coupling of raw alt X~Bern(q/4), ghost Y~Bern(p/4).
    return [(x,y,w) for x,y,w in
        ((1,1,min(p,q)),(0,0,4-max(p,q)),(1,0,max(q-p,0)),(0,1,max(p-q,0))) if w]
def clean(rule,n,p):
    mass={0:1}; cn=[0,0]  # final common denominator for expected visit counts
    for t in range(n):
        nxt=defaultdict(int)
        for h,w in mass.items():
            for a,aw in routes(rule,t,h):
                cn[a]+=w*aw*4*16**(n-t-1)
                for y,v in enumerate((4-p[a],p[a])):
                    if v: nxt[4*h+2*a+y]+=w*aw*v
        mass=nxt
    assert sum(cn)==n*16**n
    return mass,cn
def dirty(rule,n,p,q,cap):
    # (observed history, count) under the attack's own history. cap=None is ideal.
    mass={(0,0):1}
    for t in range(n):
        nxt=defaultdict(int)
        for (h,e),w in mass.items():
            for a,aw in routes(rule,t,h):
                for raw,ghost,bw in atoms(p[a],q[a]):
                    edit=raw!=ghost and (cap is None or e<cap)
                    z=ghost if edit else raw
                    nxt[(4*h+2*a+z,e+int(edit))]+=w*aw*bw
        mass=nxt
    obs=defaultdict(int); counts=defaultdict(int)
    for (h,e),w in mass.items(): obs[h]+=w; counts[e]+=w
    return obs,counts
def lp():
    from statistics import NormalDist
    Phi=NormalDist().cdf; rows=[]
    for T,D,sigma,C,delta in itertools.product((16,32,64,128,256),(0.125,0.25,0.5,1.),(.25,1.),(0,1,4),(.05,.2)):
        k=(1-2*delta)*math.log((1-delta)/delta)
        h=2*sigma**2*k/D**2; v=2*Phi(D/(2*sigma))-1;m=(C+1)*(1-2*delta)/v
        # An integer schedule is a discrete design check only; adaptive expected counts may be fractional.
        tested=[a for a in range(T+1) if (a*(T-a)/T>=h-1e-10 and min(a,T-a)>=m-1e-10)]
        cont=T>=max(4*h,2*m)-1e-10
        if cont:
            lower=max(m,(2*h)/(1+math.sqrt(max(0.,1-4*h/T))))
            pred=math.ceil(lower-1e-10)
            if pred>T/2 and (min(pred,T-pred)<m-1e-10 or pred*(T-pred)/T<h-1e-10): pred=None
        else: pred=None
        assert pred==(min(tested) if tested else None)
        rows.append({'T':T,'D':D,'sigma':sigma,'cap':C,'delta':delta,'feasible_integer':bool(tested),'min_bad':pred})
    return rows
def hybrid():
    # Reference/alternative Gaussian simple hypotheses; attacker spends one edit on arm 1.
    from statistics import NormalDist
    Phi=NormalDist().cdf;s=.1;d=(.001,1.);n=(1000,1);C=4;delta=.05
    kl=sum(ni*di**2/(2*s*s) for ni,di in zip(n,d))
    tv_supply=sum(ni*(2*Phi(di/(2*s))-1) for ni,di in zip(n,d))
    kl_req=(1-2*delta)*math.log((1-delta)/delta);tv_req=(C+1)*(1-2*delta)
    residual_kl=n[0]*d[0]**2/(2*s*s);err=(1-math.sqrt(residual_kl/2))/2
    assert kl>kl_req and tv_supply>tv_req and err>delta and C>=1
    # Two independent, pathwise attacks, on disjoint deterministic sets of <=C slots.
    energies=sorted([d[a]**2/s**2 for a in range(2) for _ in range(n[a])],reverse=True)
    erased=math.fsum(energies[2*C:]);resid_err=Phi(-math.sqrt(erased)/2)
    required_energy=4*NormalDist().inv_cdf(1-delta)**2
    assert abs(erased-.0993)<1e-12 and resid_err>err and erased<required_energy
    return dict(erased_energy=erased,erased_exact_error_lower=resid_err,required_energy=required_energy,sigma=s,clean_means=[.1,0],alternate_means=[.101,1],counts=n,C=C,delta=delta,clean_kl=kl,kl_required=kl_req,tv_supply=tv_supply,tv_required=tv_req,after_edit_kl=residual_kl,error_lower=err)
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):raise ValueError('output must be empty')
    rows=[]
    for (model,(p,q)),rule,n in itertools.product(MODELS.items(),RULES,(1,2,3,4,5,6)):
        den=16**n; ref,cn=clean(rule,n,p); ideal,edits=dirty(rule,n,p,q,None)
        assert ref==ideal and sum(ref.values())==den
        mean_num=sum(e*w for e,w in edits.items())
        assert 4*mean_num==sum(cn[a]*abs(p[a]-q[a]) for a in range(2))
        for cap in sorted(set((0,1,2,3,n,n+1))):
            att,used=dirty(rule,n,p,q,cap);assert max(used)<=cap and sum(att.values())==den
            tv2=sum(abs(ref.get(k,0)-att.get(k,0)) for k in ref.keys()|att.keys())
            tail=sum(w for e,w in edits.items() if e>cap)
            assert tv2<=2*tail and tail*(cap+1)<=mean_num
            assert cap<n or tv2==0
            if cap==0: assert att==clean(rule,n,q)[0]
            rows.append(dict(model=model,policy=rule,n=n,cap=cap,denominator=den,
                             n0_num=cn[0],n1_num=cn[1],mismatch_mean_num=mean_num,
                             transcript_L1_num=tv2,tail_num=tail))
    ll=lp();gg=hybrid()
    for file,data in [('adaptive_rows.csv',rows),('gaussian_integer_lp.csv',ll)]:
        with (out/file).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    total=len(rows); positive=sum(r['transcript_L1_num']>0 for r in rows)
    summary=dict(adaptive_rows=total,distinct_clean_routes=len(MODELS)*len(RULES)*6,
        changed_transcript_TV_positive=positive,unchanged_transcript_TV=total-positive,
        strict_coupling_inequality=sum(r['transcript_L1_num']<2*r['tail_num'] for r in rows),
        zero_violations=True,gaussian_integer_rows=len(ll),feasible=sum(r['feasible_integer'] for r in ll),
        hybrid_counterexample=gg)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--out',type=Path,required=True);main(a.parse_args().out)
