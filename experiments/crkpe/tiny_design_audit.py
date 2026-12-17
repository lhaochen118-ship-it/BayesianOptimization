"""Frozen tiny all-count diagnostic and exact decision-resilience check; no BO benchmark."""
from __future__ import annotations
from itertools import combinations, product
import json
import numpy as np
from bo_research.crkpe.gap_witness import solve_witness, width

# Fixed before scoring, independent/exchangeable, rank-1, shared nuisance, asymmetric geometry.
FIXTURES = {
    "orthogonal": (np.eye(4), np.array([.82,-.35,-.30,-.30])),
    "split_shared": (np.array([[.92,.34,0.],[.92,-.34,0.],[.92,0.,.34],[.92,0.,-.34]]), np.array([.1,.95,.25])),
    "asymmetric": (np.array([[-1.,0.],[-.5,-.5],[0.,.5],[.15,.65]]), np.array([.25,.95])),
    "rank_one": (np.array([[-1.],[-.3],[.3],[1.]]), np.array([.95])),
}
N, C, B, U, L, LAMBDA = 8, 1, 1., .15, 1.15, 1.


def compositions(n, k):
    if k == 1:
        yield (n,)
        return
    for x in range(n,-1,-1):
        for t in compositions(n-x,k-1):
            yield (x,*t)


def krr_mvr(F, n, lam):
    g=lam*np.eye(F.shape[1])
    m=np.zeros(len(F), dtype=int)
    for _ in range(n):
        v=np.einsum("ij,ji->i",F,np.linalg.solve(g,F.T))
        j=int(np.flatnonzero(v>=v.max()-1e-12)[0])
        g+=np.outer(F[j],F[j])
        m[j]+=1
    return m


def top(a,k):
    k=min(len(a),k)
    return 0. if k==0 else np.sort(a)[-k:].sum()


def signed_lower(y,w,A,C,L):
    return w@ y - A - top(L*np.abs(w)+w*y,C)


def robust_decision_lcb(z0,w,A,C,L):
    return signed_lower(z0,w,A,2*C,L)


def literal_check():
    rng=np.random.default_rng(9181206)
    checks=0
    for n in (1,2,3,4,5):
        for c in range(n+1):
            for _ in range(10):
                z0=rng.uniform(-L,L,n)
                w=rng.normal(size=n)
                lo=robust_decision_lcb(z0,w,.2,c,L)
                vals=[]
                for k in range(c+1):
                    for locs in combinations(range(n),k):
                        for replacements in product((-L,L),repeat=k):
                            y=z0.copy();y[list(locs)]=replacements
                            vals.append(signed_lower(y,w,.2,c,L))
                np.testing.assert_allclose(lo,min(vals),rtol=1e-12,atol=1e-12)
                checks+=1
    return checks


def scores(F, theta, counts, do_opt):
    v=LAMBDA*np.eye(F.shape[1]) + F.T @ (counts[:,None]*F)
    inv=np.linalg.solve(v,np.eye(len(v)))
    m=counts>0; cm=counts[m]; X=F[m]
    ys=F@theta; jstar=int(np.argmax(ys))
    z0=np.repeat(np.clip(ys[m],-L,L),cm)
    signed=[]; sym=[]; survivor=0; margins=[]
    status_good=0
    for i,j in combinations(range(len(F)),2):
        h=F[i]-F[j]
        krr=cm*(X @ (inv@h))
        if do_opt:
            # The exact worst signed half-width has attack L top_(2C),
            # so pass the oracle L/2 and cap=2C; recompute both radii below.
            out=solve_witness(X,cm,h,2*C,B,U,L/2,lam=LAMBDA,maxiter=180)
            a=out.weights
            status_good+=int(out.solver_success)
        else:
            a=krr
        signed.append(width(X,cm,h,a,2*C,B,U,L/2)[0])
        sym.append(width(X,cm,h,a,C,B,U,L)[0])
        if jstar in (i,j):
            w=np.repeat(a/cm,cm)*(1. if jstar==i else -1.)
            A=B*np.linalg.norm(h-X.T@a)+U*np.linalg.norm(a/np.sqrt(cm))
            low=robust_decision_lcb(z0,w,A,C,L)
            margins.append(float(low))
            survivor+=int(low<=0)
    D=float(np.einsum("ij,jk,ik->i",F,inv,F).max())
    bound=(B*np.sqrt(LAMBDA)+U)*np.sqrt(D)+2*L*C*D
    assert len(margins)==len(F)-1
    return dict(envelope=float(max(signed)), guard_sym=float(max(sym)),
                bound=float(2*bound), counts=[int(x) for x in counts], 
                cumulative_true_gap=float(np.dot(counts,ys[jstar]-ys)),
                robust_guaranteed_reject=len(F)-1-survivor,
                worst_directional_margin=float(min(margins)), status_good=status_good)


def run():
    res={}
    for key,(F,th) in FIXTURES.items():
        mvr=krr_mvr(F,N,LAMBDA)
        base=scores(F,th,mvr,False)
        mvr_opt=scores(F,th,mvr,True)
        counts=[np.array(x,dtype=int) for x in compositions(N,len(F))]
        ridge=[scores(F,th,c,False) for c in counts]
        opt=[scores(F,th,c,True) for c in counts]
        lim=base["bound"]
        def row_key(x): return (x["envelope"],x["counts"])
        def choose(seq):return min(seq,key=row_key)
        rg=[x for x in ridge if x["guard_sym"]<=lim+1e-12]
        og=[x for x in opt if x["guard_sym"]<=lim+1e-12]
        exact_ridge=choose(rg)
        exact_opt=choose(og+[base])
        assert exact_ridge["envelope"]<=base["envelope"]+1e-12
        assert exact_opt["envelope"]<=base["envelope"]+1e-12
        opt_decision=min(rg,key=lambda x:(-x["robust_guaranteed_reject"],-x["worst_directional_margin"],x["envelope"]))
        res[key]=dict(n_count_schedules=len(counts),mvr_ridge=base,mvr_optimized=mvr_opt,
                    exact_ridge_guarded=exact_ridge,enumerated_witness_guarded=exact_opt,
                    exact_ridge_unguarded=choose(ridge),enumerated_witness_unguarded=choose(opt),
                    exact_ridge_guarded_decision_diagnostic=opt_decision,
                    ridge_feasible_count=len(rg),witness_feasible_count=len(og))
    return res

if __name__=="__main__":
    print(json.dumps(dict(config=dict(n=N,C=C,B=B,sigma_times_q=U,L=L,lam=LAMBDA),
                          exact_hamming_replacement_checks=literal_check(),fixtures=run()),
                     sort_keys=True,indent=2))

