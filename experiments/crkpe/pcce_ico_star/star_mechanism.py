#!/usr/bin/env python3
"""Predeclared PCCE-ICO Gaussian finite-star mechanism only; not transfer or online PCCE.

Python 3 / NumPy / SciPy. python -B star_mechanism.py --out NEW_DIRECTORY
--out omitted: print compact JSON summary only. No benchmark inputs or credentials.
"""
from __future__ import annotations
import argparse, hashlib, json, math, platform
from pathlib import Path
import numpy as np
from scipy.special import ndtr
from scipy.stats import beta
import scipy

MANIFEST=dict(seed=2026122303,reps=2000, arms=[2,4], delta=.1,
 gap=[.125,.25,.5,1.0], cap=[0,4,16,32],
 eta_ratio=[.025,.1,.3,.8], orientations=[1,-1],
 factors=[.45,.8,1.05,1.55,2.3], scenarios=["clean","va-cross"],
 methods=["direct","uniform","tvkl","guard","minimax"])
# m is exact fixed suffix count per group, shared by all methods for a task.
# n_q uniform in all groups per method; n_p=m-n_q; no learned rank/tape in a design.

def design(m,j,d,eta,c,ori):
    # Probe shift magnitude sqrt(2)*d. Sign -ori for the actual mean shift.
    pq=2*ndtr(d)-1; pp=2*ndtr(d/math.sqrt(2))-1
    nq=np.arange(m+1,dtype=np.int64); np_=m-nq
    tv=nq*pq+np_*pp; kl=(2*nq+np_)*d*d
    thresh_tv=(c+1)*(1-2*MANIFEST["delta"])
    de=MANIFEST["delta"]; thresh_kl=(1-2*de)*math.log((1-de)/de)
    pen=c+math.sqrt(.5*m*math.log(j/de))
    lb=(tv>=thresh_tv)&(kl>=thresh_kl)
    guaranteed=tv/2>pen
    probe0=eta if ori==1 else eta+math.sqrt(2)*d
    probe1=d+eta+math.sqrt(2)*d if ori==1 else d+eta
    cost0=j*(nq*d+np_*probe0)
    cost1=2*d*nq*(j-1)+np_*(probe1+(j-1)*(d+probe0))
    def best(ok,cost):
        # Exact integer enumeration; on ties, prefer more direct counts (stable).
        ids=np.flatnonzero(ok)
        if not len(ids): return m
        return int(ids[-1-np.argmin(cost[ids[::-1]])])
    picks=[m,(m+1)//2,best(lb,cost0),best(guaranteed,cost0),
           best(guaranteed,np.maximum(cost0,cost1))]
    return picks,[(float(tv[q]),float(kl[q]),bool(lb[q]),bool(guaranteed[q]),
                   float(cost0[q])/(j*m),float(cost1[q])/(j*m)) for q in picks]

def packed_prefix(sizes,p,rng,reps):
    """Exact jointly nested binomial sums, i.e. repeated use of Gaussian sign tape prefixes."""
    out={0:np.zeros((len(p),reps),dtype=np.int64)}
    a=out[0]; prev=0
    for n in sorted(set(sizes)-{0}):
        a=a+rng.binomial(n-prev,p[:,None],size=(len(p),reps))
        out[n]=a
        prev=n
    return out

def adversarial_update(counts,counts_n,true,target,c):
    """Chronological Q group 1, P group 1, ...; take first eligible sign reversals.
    Algebraic batch version of a causal per-read VA rule (not a choice after tape).
    Indices true/target: 0 is common base; j+1 is alternative j.
    """
    changed=counts.copy()
    rem=np.full(counts.shape[-1],c,dtype=np.int64)
    for g in range(counts.shape[0]):
        toward=int(target==g+1)-int(true==g+1)
        if not toward: continue
        for k,n in enumerate(counts_n):
            has = n-counts[g,k] if toward>0 else counts[g,k]
            spend=np.minimum(has,rem)
            changed[g,k]+=toward*spend
            rem-=spend
    assert np.all(changed>=0) and np.all(changed<=np.array(counts_n)[None,:,None])
    assert np.all(np.abs(changed-counts).sum(axis=(0,1))==c-rem)
    return changed,c-rem

def smoke():
    rr=np.random.default_rng(42)
    for _ in range(200):
        j=4;q,p=rr.integers(0,11,2);c=int(rr.integers(0,25))
        true,target=rr.choice(np.arange(j+1),size=2,replace=False)
        tape=[[rr.integers(0,2,n) for n in (q,p)] for _ in range(j)]
        counts=np.array([[v.sum() for v in arms] for arms in tape])[:,:,None]
        tape2=[[v.copy() for v in arms] for arms in tape]
        rem=c
        for g in range(j):
            toward=int(target==g+1)-int(true==g+1)
            for ar in tape2[g]:
                for z in range(len(ar)):
                    if rem and ((toward>0 and ar[z]==0) or (toward<0 and ar[z]==1)):
                        ar[z]=int(toward>0);rem-=1
        output,used=adversarial_update(counts,(q,p),true,target,c)
        assert np.array_equal(output[:,:,0],[[v.sum() for v in arms] for arms in tape2])
        assert used[0]==c-rem
    d=.25;c=16;j=2;picks,rec=design(4096,j,d,.025,c,-1)
    assert picks[0]==picks[2]==picks[3]==4096 and rec[0][3]
    picks,rec=design(4096,j,d,.025,c,1)
    assert picks[3]==0 and rec[3][3] and rec[3][4]<rec[0][4]
    picks2,rec2=design(1,j,d,.025,c,1)
    assert all(q in (0,1) for q in picks2) and not any(a[3] for a in rec2)
    # Non-oracle score: even every changed observed sign leaves design independent.
    # Causal proposal contains no observations or true/target label in its signature.

def smoke_tail():
    rr=np.random.default_rng(57)
    xx=packed_prefix([3,9,20],np.array([.2,.8]),rr,500)
    assert np.all(xx[9]>=xx[3]) and np.all(xx[9]-xx[3]<=6)
    assert np.all(xx[20]>=xx[9]) and np.all(xx[20]-xx[9]<=11)
    assert np.max(abs(xx[20].mean(axis=1)/20-np.array([.2,.8])))<.03

def candidate_m(j,d,c,factor):
    # Nonnegative root of (2Φ(d)-1)m/2 ≥ C + sqrt(m log(j/δ)/2).
    a=(2*ndtr(d)-1)/2; b=math.sqrt(math.log(j/MANIFEST["delta"])/2)
    root=(b+math.sqrt(b*b+4*a*c))/(2*a)
    return max(2,int(math.ceil(factor*root*root)))

def run():
    smoke(); smoke_tail()
    reps=MANIFEST["reps"]; rows=[]; cased=-1
    policy=MANIFEST["methods"]
    for j in MANIFEST["arms"]:
      for d in MANIFEST["gap"]:
       for c in MANIFEST["cap"]:
        for r in MANIFEST["eta_ratio"]:
         for o in MANIFEST["orientations"]:
          for f in MANIFEST["factors"]:
           cased+=1
           # same groups and noise across all methods; eta affects only mean offset, not sign.
           m=candidate_m(j,d,c,f); qs,cert=design(m,j,d,r*d,c,o)
           pp=[m-q for q in qs]
           for t in [0,1,2]:  # alternatives 1 and 2 symmetry; 2 used for cross attack alt-v-alt.
            target=1 if t==0 else 0 if t==1 else 1
            pq=np.repeat(ndtr(-d),j); pr=np.repeat(ndtr(-d/math.sqrt(2)),j)
            if t>0: pq[t-1]=1-pq[t-1]; pr[t-1]=1-pr[t-1]
            rr=np.random.default_rng(np.random.SeedSequence([MANIFEST["seed"],cased,t]))
            Q=packed_prefix(qs,pq,rr,reps); P=packed_prefix(pp,pr,rr,reps)
            for ss in MANIFEST["scenarios"]:
             actual=c if ss=="va-cross" else 0
             row=dict(case=cased,j=j,gap=d,cap=c,eta_over_gap=r,orientation=o,factor=f,
                      m=m,T=j*m,world=t,attacker_target=target,scenario=ss)
             for i, method in enumerate(policy):
              q,p=qs[i],pp[i]
              z,spent=adversarial_update(np.stack((Q[q],P[p]),axis=1),(q,p),t,target,actual)
              # For Gaussian equal-variance likelihood-sign test, threshold direction
              # is arm-specific. h_j vs h0 is 2*(#plus)-m; h_j vs h_k is their difference.
              S=np.vstack((np.zeros((1,reps),dtype=np.int64),2*z.sum(axis=1)-m))
              winner=np.argmax(S,axis=0)  # exact tie to smallest public ID
              if i==0: dwin=winner
              delta_score = np.where(t==0,1,np.where(winner==0,1,np.where(winner==t,0,2)))*d
              if t==0: delta_score=(winner!=t)*d
              err=winner!=t
              row[method]=dict(n_q=q,n_p=p,tv=cert[i][0],kl=cert[i][1],lower_constraints=cert[i][2],
                       sign_guard=cert[i][3],cum_mean=cert[i][4 if t==0 else 5],
                       errors=int(err.sum()),wrong_on_direct_right=int((err&(dwin==t)).sum()),
                       right_on_direct_wrong=int(((winner==t)&(dwin!=t)).sum()),
                       simple_mean=float(np.mean(delta_score)),mean_spent=float(spent.mean()),
                       max_spent=int(spent.max()))
             rows.append(row)
    return rows

def summary(rows):
    reps=MANIFEST["reps"]; p=MANIFEST["methods"]
    def describe(xx):
        if not xx:return None
        return {a:dict(cells=len(xx),err=sum(r[a]["errors"] for r in xx)/(reps*len(xx)),
          paid=float(np.mean([r[a]["cum_mean"] for r in xx])),
          simple=float(np.mean([r[a]["simple_mean"] for r in xx])),
          fraction_probe=float(np.mean([r[a]["n_p"]/r["m"] for r in xx])),
          guard=sum(r[a]["sign_guard"] for r in xx),
          bought_benefit=sum(r[a]["right_on_direct_wrong"] for r in xx)/(reps*len(xx)),
          bought_harm=sum(r[a]["wrong_on_direct_right"] for r in xx)/(reps*len(xx)),
          lower=sum(r[a]["lower_constraints"] for r in xx)) for a in p}
    sets=dict(full=rows)
    for w in [0,1,2]:
      for o in [1,-1]:
        sets[f"world{w}_ori{o}_va"]=[r for r in rows if r["world"]==w and r["orientation"]==o and r["scenario"]=="va-cross"]
        sets[f"world{w}_ori{o}_any"]=[r for r in rows if r["world"]==w and r["orientation"]==o]
    sets["hard_guard_positive_reference"]=[r for r in rows if r["world"]==0 and r["orientation"]==1 and r["scenario"]=="va-cross" and r["cap"] and r["guard"]["sign_guard"] and r["guard"]["n_p"]>0]
    sets["lower_not_upper"]= [r for r in rows if r["scenario"]=="va-cross" and r["cap"] and r["tvkl"]["lower_constraints"] and not r["tvkl"]["sign_guard"]]
    sets["all_cert_reference"]=[r for r in sets["hard_guard_positive_reference"] if r["direct"]["sign_guard"] and r["uniform"]["sign_guard"]]
    for j in MANIFEST["arms"]:
       for e in MANIFEST["eta_ratio"]:
          sets[f"reference_geometry_j{j}_eta{e}"]=[r for r in sets["hard_guard_positive_reference"] if r["j"]==j and r["eta_over_gap"]==e]
    out={k:describe(v) for k,v in sets.items()}
    out["observed_nonvacuity"]={a:dict(
        n_cell=sum(r[a]["sign_guard"] for r in rows),
        max_err=max((r[a]["errors"]/reps for r in rows if r[a]["sign_guard"]),default=0.),
        good_upper_bounds=int(sum((beta.ppf(.95,1+r[a]["errors"],reps-r[a]["errors"])<.1) 
                for r in rows if r[a]["sign_guard"] and r[a]["errors"]<reps)),
        violations=sum(r[a]["max_spent"]>r["cap"] for r in rows)) for a in p}
    return out

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",type=Path)
    opt=ap.parse_args()
    rows=run(); sums=summary(rows)
    case_count=len({r["case"] for r in rows})
    result=dict(manifest=MANIFEST,cases=case_count,cells=len(rows),draws_per_policy=len(rows)*MANIFEST["reps"],
                summaries=sums,python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__)
    if opt.out is not None:
        opt.out.mkdir(parents=True,exist_ok=False)
        table={"manifest.json":MANIFEST,"summary.json":result,"raw_rows.json":rows}
        for name,d in table.items():
            (opt.out/name).write_text(json.dumps(d,separators=(",",":"),sort_keys=True)+"\n")
        names=[*table]
        digest={n:hashlib.sha256((opt.out/n).read_bytes()).hexdigest() for n in names}
        digest["script"]=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        (opt.out/"receipt.json").write_text(json.dumps(digest,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,separators=(",",":"),sort_keys=True))
if __name__=="__main__":main()

