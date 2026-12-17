"""CR1 V2: exact pre-y worst signed contrast envelope and MVR-guaranteed cap.

Only fixed-design allocation changes. Signed estimator, alpha spending,
clipping, and elimination are inherited verbatim from the pinned CR-KPE.
"""
from dataclasses import dataclass

import numpy as np

try:
    from .prototype import CRKPE, Design, epoch_lambda, make_design
    from .gap_policy import _cov, _top_count_scores, radii
    from .signed_envelope import signed_envelope_grouped
except ImportError:
    from prototype import CRKPE, Design, epoch_lambda, make_design
    from gap_policy import _cov, _top_count_scores, radii
    from signed_envelope import signed_envelope_grouped


MAX_K, MAX_N, N_CRITICAL, SHORTLIST = 32, 8192, 12, 16


@dataclass(frozen=True)
class EnvelopeChoice:
    selected: Design
    mvr: Design
    gap: Design | None
    score_mvr: float | None
    score_gap: float | None
    selected_name: str
    reason: str
    ceiling_ref: float | None = None
    worst_all_gap: float | None = None
    score_mvr_symmetric: float | None = None
    n_moves: int = 0


def envelope_scores(X, vc, counts, *, lam, B, sigma_q, L, C):
    """Exact grouped half-width bound, vc[b,:,j]=V_b^-1 h_j."""
    w = X @ vc
    A = B * lam * np.linalg.norm(vc, axis=1)
    A += sigma_q * np.sqrt(np.sum(counts[:, :, None] * w * w, axis=1))
    return A + L * _top_count_scores(w, counts, 2*C)


def _options(X, counts, H, R, i, j, shift, **opts):
    """Rank-two downdate/update scores on prescribed contrasts for exchange sea."""
    Z = R @ X.T
    K = X @ Z
    XRh = X @ (Rh := R @ H)
    u, v = Z[:, i].T, Z[:, j].T
    f1 = shift / (1. - shift * K[i, i])
    cross = K[i,j]
    plus = v + (f1*cross)[:, None] * u
    denom = 1. + shift * (K[j,j] + f1*cross*cross)
    downdated = Rh[None] + (f1[:,None,None]*u[:,:,None]) * XRh[i,None,:]
    v_h_new = downdated - ((shift/denom)[:,None,None]*plus[:,:,None]) * (
        XRh[j] + (f1*cross)[:,None]*XRh[i])[:,None,:]
    N = np.broadcast_to(counts, (len(i),len(X))).copy()
    rr = np.arange(len(i))
    N[rr,i] -= shift; N[rr,j] += shift
    out = envelope_scores(X, v_h_new, N, **opts)
    if not np.isfinite(out).all():
        raise FloatingPointError("invalid exact score")
    return out, N


def _schedule_with_counts(actions, active, counts_ref, counts, n_guard):
    """Change only needed slots of original MVR suffix; do not reorder unaffected slots."""
    result = actions.copy()
    excess = counts_ref - counts
    replace = []
    for ix in np.flatnonzero(excess>0):
        idx = np.flatnonzero(actions[n_guard:] == active[ix]) + n_guard
        take = int(excess[ix])
        if len(idx) < take:
            raise FloatingPointError("candidate does not preserve MVR guard")
        replace.extend(idx[-take:].tolist())
    repl_arms = np.repeat(active, np.maximum(0,-excess))
    result[np.sort(np.asarray(replace, dtype=np.int64))] = repl_arms
    result.flags.writeable = False
    return result


def choose_envelope_design(F, active, n, lam, *, B, sigma, q, L, C_cap, search="exchange", mode="gap"):
    """Six fixed-count transfer scales; no exhaustive/global-optimality claim.

    Uses the exact envelope over *all* active pairs for endpoint comparisons.
    A shortlist from the presently worst 12 contrasts limits cost. Only
    schemes with strict pre-y improvement and the unchanged directional
    certification ceiling (2 times MVR point radius) can be selected.
    """
    active = np.asarray(active, dtype=np.int64)
    if mode not in {"gap","mvr"} or search!="exchange" or len(active)<2:
        raise ValueError("expected within-block gap/mvr mode and >=2 arms")
    if np.any(active[1:]<=active[:-1]) or n<1 or lam<1:
        raise ValueError("active must be sorted/unique, n>=1, lambda>=1")
    mvr = make_design(F,active,n,lam)
    k = len(active)
    if k>MAX_K or n>MAX_N:
        return EnvelopeChoice(mvr,mvr,None,None,None,"mvr","outside_size_cap")
    X=F[active]
    i,j=np.triu_indices(k,1); H=(X[i]-X[j]).T
    C=min(n,C_cap)
    opts=dict(lam=lam,B=B,sigma_q=sigma*q,L=L,C=C)
    n_guard=(n+1)//2
    reference=np.bincount(np.searchsorted(active,mvr.actions),minlength=k)
    minimum=np.bincount(np.searchsorted(active,mvr.actions[:n_guard]),minlength=k)
    count=reference.copy()
    mvr_score=None
    try:
        R,chol=_cov(X,count,lam)
        material=(R@H)[None]
        s0=envelope_scores(X,material,count[None],**opts)[0]
        s0_sym=radii(X,H,material,count[None],**opts)[0]
        mvr_score = float(s0.max())
        mvr_sym = float(s0_sym.max())
        ceiling = 2.*(B*np.sqrt(lam)+sigma*q)*mvr.qmax+4.*L*C*mvr.qmax*mvr.qmax
        if mode=="mvr" or n<4:
            status="mode_mvr" if mode=="mvr" else "tiny_block"
            return EnvelopeChoice(mvr,mvr,None,mvr_score,None,"mvr",status,ceiling,None,mvr_sym)
        current=s0
        moves=0
        for b in sorted({max(1,n//s) for s in (16,32,64,128,256,n)},reverse=True):
            donors=np.flatnonzero(count-minimum>=b)
            i=np.repeat(donors,k);j=np.tile(np.arange(k),len(donors))
            allowed=i!=j;i,j=i[allowed],j[allowed]
            if not len(i):
                continue
            critical=np.argsort(-current,kind="stable")[:N_CRITICAL]
            ip_score,_=_options(X,count,H[:,critical],R,i,j,b,**opts)
            ranked=np.lexsort((j,i,ip_score.mean(axis=1),ip_score.max(axis=1)))[:SHORTLIST]
            ap,alts=_options(X,count,H,R,i[ranked],j[ranked],b,**opts)
            choice=np.lexsort((j[ranked],i[ranked],ap.mean(axis=1),ap.max(axis=1)))[0]
            tol=1e-11*max(1.,abs(float(current.max())))
            if ap[choice].max() >= current.max()-tol:
                continue
            nc=alts[choice]
            nr,nchol=_cov(X,nc,lam)
            actual=envelope_scores(X,(nr@H)[None],nc[None],**opts)[0]
            if actual.max() < current.max()-tol:
                count,R,chol,current=nc,nr,nchol,actual
                moves+=1
        if moves==0:
            return EnvelopeChoice(mvr,mvr,mvr,mvr_score,mvr_score,"mvr","no_envelope_gain",
                                  ceiling,mvr_sym,mvr_sym,0)
        cand_score=float(current.max())
        h=H[:,np.argmax(current)]; u=R@h; w=X@u
        A=B*lam*np.linalg.norm(u)+sigma*q*np.sqrt(np.dot(count,w*w))
        check=signed_envelope_grouped(w,count,cap=C,clip=L,base=A)
        if abs(check-cand_score)>1e-10*max(1.,abs(check)):
            raise FloatingPointError("ratio vs pinned scalar oracle differs")
        worst_sym=float(radii(X,H,(R@H)[None],count[None],**opts).max())
        candidate=Design(_schedule_with_counts(mvr.actions,active,reference,count,n_guard),
                         float(np.sqrt(max(0., np.max(np.sum(X*(X@R),axis=1))))),
                         max(0.,float(2.*np.log(np.diag(chol)).sum()-X.shape[1]*np.log(lam))))
        tol=1e-11*max(1.,abs(ceiling))
        if not np.isfinite(worst_sym) or worst_sym>ceiling-tol:
            return EnvelopeChoice(mvr,mvr,candidate,mvr_score,cand_score,"mvr",
                                  "exceeds_all_pair_ceiling",ceiling,worst_sym,mvr_sym,moves)
        return EnvelopeChoice(candidate,mvr,candidate,mvr_score,cand_score,"gap",
                              "lower_worst_signed_envelope",ceiling,worst_sym,mvr_sym,moves)
    except (FloatingPointError, np.linalg.LinAlgError, OverflowError):
        return EnvelopeChoice(mvr,mvr,None,mvr_score,None,"mvr","numerical_fallback")


class AllPairEnvelope(CRKPE):
    label="CR1-V2-AllPairEnvelope"

    def __init__(self,*args,design_mode="gap",store_shadow_actions=False,search="exchange",**kwargs):
        if design_mode not in {"gap","mvr"} or kwargs.get("mode","signed")!="signed" or search!="exchange":
            raise ValueError("use signed policy mode and exchange allocation search")
        kwargs["mode"]="signed"
        super().__init__(*args,**kwargs)
        self.design_mode=design_mode
        self.store_shadow_actions=bool(store_shadow_actions)
        self.search=search
        self._design_record=None

    def _begin(self):
        n=2**self._epoch
        if self._seen+n>self.T or self.active.size==1:
            return
        self._lam=epoch_lambda(n,self.C_cap,self.exponent,self.regularization)
        d=choose_envelope_design(self.F,self.active,n,self._lam,B=self.B,sigma=self.sigma,q=self.q,L=self.L,
                                 C_cap=self.C_cap,search=self.search,mode=self.design_mode)
        self._design=d.selected
        self._design_record=dict(design_selected=d.selected_name,design_reason=d.reason,anchor=self.recommend(),
                                 score_mvr=d.score_mvr, score_gap=d.score_gap,
                                 score_mvr_symmetric=d.score_mvr_symmetric,n_moves=d.n_moves,
                                 q_mvr=d.mvr.qmax,q_gap=None if d.gap is None else d.gap.qmax,
                                 mvr_design_hash=d.mvr.digest,
                                 gap_design_hash=None if d.gap is None else d.gap.digest,
                                 ceiling_ref=d.ceiling_ref,worst_all_gap=d.worst_all_gap)
        if self.store_shadow_actions:
            self._design_record["nominal_mvr_actions"]=d.mvr.actions
            self._design_record["nominal_gap_actions"]=None if d.gap is None else d.gap.actions
        self._pos,self._y=0,np.empty(n,dtype=np.float64)

    def observe(self,arm,y):
        n=len(self.epochs)
        super().observe(arm,y)
        if len(self.epochs)>n:
            self.epochs[-1].update(self._design_record)
            self._design_record=None

    tell=observe

