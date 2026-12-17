"""CR1-R V3: a simultaneous ambiguity-weighted design reallocation.

No peak exploitation, witness or estimator changes. All search and priorities
freeze before the block; the base signed KRR is used on every response.
"""
from dataclasses import dataclass

import numpy as np

from .gap_policy import GapChoice, GapDirected, _cov, _top_count_scores
from .prototype import Design, epoch_lambda, make_design


MAX_ARMS = 64
MAX_N = 16384
ROUNDS = 3
TILT = (.2, .55, 1.1, 2.2)
EPS = 1e-12


@dataclass(frozen=True)
class ExchangeChoice:
    design: GapChoice
    ambiguity_mvr: float | None = None
    ambiguity_gap: float | None = None
    selected_worst_all: float | None = None
    priority_mass_top_quartile: float | None = None


def _radius_and_sensitivity(X, H, counts, *, lam, B, sigma_q, L, cap):
    R, chol = _cov(X, counts, lam)
    v = R @ H
    g = X @ v
    g2 = g*g
    q2 = np.sum(v*H, axis=0)
    r = (B*lam*np.linalg.norm(v, axis=0)
         + sigma_q*np.sqrt(counts @ g2)
         + 2*L*_top_count_scores(g[None], counts[None], cap)[0])
    lever = g2/np.maximum(q2,EPS)
    if not np.isfinite(r).all() or not np.isfinite(lever).all():
        raise FloatingPointError("nonfinite radius geometry")
    return r, lever, R, chol


def _priority(H, i, j, reference, previous_mu):
    """Fixed prior ambiguity weights with modest nonzero influence for nonleaders."""
    if previous_mu is None:
        return np.ones(len(i))/len(i)
    gains = np.max(previous_mu)-previous_mu
    gaps = np.maximum(gains[i],gains[j])
    norm = np.maximum(.5*reference, EPS)
    # When both arms are close to the prior incumbent relative to the
    # reference contrast width, their comparison receives weight near 1.
    # Floor prevents basing the allocation on one possibly corrupted incumbent.
    ratio = np.minimum(gaps/norm,1e6)
    w = .05 + .95/(1 + ratio*ratio)
    w[np.sum(H*H,axis=0) <= EPS**2] = 0.
    return w/w.sum() if w.any() else np.ones(len(w))/len(w)


def _apportion(prob, n):
    ideal = n*prob/np.sum(prob)
    counts = np.floor(ideal).astype(np.int64)
    extras = n - counts.sum()
    if not (0 <= extras <= len(counts)):
        raise FloatingPointError("integer apportionment failed")
    order = np.argsort(counts-ideal,kind="stable")
    counts[order[:extras]] += 1
    return counts


def _schedule(active, mvr, counts, original):
    """Keep earliest MVR visits; phase-interleave destinations for vacated slots."""
    actions = mvr.actions.copy()
    local_mvr = np.searchsorted(active,actions)
    holes = np.zeros(len(actions),dtype=np.bool_)
    deficit = np.maximum(counts-original,0)
    grouped = []
    phases = []
    for i,c in enumerate(counts):
        if original[i]>c:
            holes[np.flatnonzero(local_mvr==i)[c:]] = True
        if deficit[i]:
            grouped.extend([active[i]]*int(deficit[i]))
            phases.extend((np.arange(deficit[i])+.5)/deficit[i])
    order = np.argsort(phases,kind="stable")
    actions[holes] = np.asarray(grouped,dtype=np.int64)[order]
    actions.flags.writeable = False
    return actions


def choose_exchange_design(F, active, n, lam, *, B, sigma, q, L, C_cap,
                           previous_mu=None, mode="gap"):
    active = np.asarray(active, dtype=np.int64)
    k = len(active)
    if mode not in {"gap","mvr"} or k<2 or n<1 or lam<1 or np.any(active[1:]<=active[:-1]):
        raise ValueError("expected mode gap/mvr and sorted active set of size at least 2")
    if previous_mu is not None:
        previous_mu = np.asarray(previous_mu,dtype=np.float64)
        if previous_mu.shape!=(k,) or not np.isfinite(previous_mu).all():
            raise ValueError("previous_mu must be finite and aligned to active")
    mvr = make_design(F,active,n,lam)
    a = min(n,C_cap)
    ceiling = 2*(B*np.sqrt(lam)+sigma*q)*mvr.qmax+4*L*a*mvr.qmax**2
    if k > MAX_ARMS or n > MAX_N:
        return ExchangeChoice(GapChoice(mvr,mvr,None,None,None,"mvr","outside_size_cap",ceiling))
    X = F[active]
    original = np.bincount(np.searchsorted(active,mvr.actions),minlength=k)
    i,j=np.triu_indices(k,1)
    H = (X[i]-X[j]).T
    opts=dict(lam=lam,B=B,sigma_q=sigma*q,L=L,cap=a)
    try:
        ref, sensitivity, _, _ = _radius_and_sensitivity(X,H,original,**opts)
        weights = _priority(H,i,j,ref,previous_mu)
        mass = float(np.sort(weights)[-max(1,len(weights)//4):].sum())
        def objective(r):
            # Same fixed pair weights on every candidate. Target the exact
            # symmetric RKHS+noise+top-C width, not just its variance proxy.
            return float(np.sqrt(np.dot(weights,r*r)))
        ref_score,ref_med = objective(ref),float(np.median(ref))
        ref_worst = float(ref.max())
        if mode=="mvr" or n<max(8,k) or ref_score<EPS:
            reason = ("mode_mvr" if mode=="mvr" else "tiny_or_zero_block")
            pick = GapChoice(mvr,mvr,None,ref_med,None,"mvr",reason,ceiling)
            return ExchangeChoice(pick,ref_score,None,ref_worst,mass)
        tol = EPS*max(1.,ceiling)
        best_score,count,best = ref_score,original,None
        seen={tuple(original)}
        for _ in range(ROUNDS):
            # For h, d(h^T V^-1 h)/dc_j = -(x_j^T V^-1 h)^2.
            # This aggregated sensitivity is only a proposal direction. The
            # response-free full box width is then recomputed exactly.
            d = sensitivity@weights
            spread = float(np.ptp(d))
            if spread<=EPS:
                break
            centered=(d-d.min())/spread
            mix = .96*count/n + .04/k
            nxt=None
            for amp in TILT:
                prop=_apportion(mix*np.exp(amp*centered),n)
                key=tuple(prop)
                if key in seen:
                    continue
                seen.add(key)
                r,s,R,chol=_radius_and_sensitivity(X,H,prop,**opts)
                if r.max()>ceiling-tol:
                    continue
                score=objective(r)
                if score < best_score-EPS*max(1.,best_score):
                    best_score=score
                    nxt=(prop,s,r,R,chol)
            if nxt is None:
                break
            count,sensitivity,r,R,chol=nxt
            best=(r,R,chol)
        if best is None:
            pick=GapChoice(mvr,mvr,None,ref_med,None,"mvr","no_ambiguity_gain",ceiling)
            return ExchangeChoice(pick,ref_score,None,ref_worst,mass)
        r,R,chol=best
        actions=_schedule(active,mvr,count,original)
        qmax=float(np.sqrt(max(0.,np.max(np.sum(X*(X@R),axis=1)))))
        ld=max(0.,float(2*np.log(np.diag(chol)).sum()-R.shape[0]*np.log(lam)))
        gap=Design(actions,qmax,ld)
        worst=float(r.max())
        pick=GapChoice(gap,mvr,gap,ref_med,float(np.median(r)),"gap","lower_ambiguity_radius",ceiling,worst)
        return ExchangeChoice(pick,ref_score,best_score,worst,mass)
    except (np.linalg.LinAlgError,FloatingPointError):
        return ExchangeChoice(GapChoice(mvr,mvr,None,None,None,"mvr","numerical_fallback",ceiling))


class GapExchange(GapDirected):
    """V3: tilt the whole MVR allocation toward uncertain, likely close pairs."""
    label="CR1-R-Ambiguity"

    def _begin(self):
        n=2**self._epoch
        if self._seen+n>self.T or self.active.size==1:
            return
        self._lam=epoch_lambda(n,self.C_cap,self.exponent,self.regularization)
        prior=None
        if self.epochs and self.epochs[-1].get("commit_status")=="completed":
            last=self.epochs[-1]
            idx=np.searchsorted(last["active_prev"],self.active)
            prior=last["mu"][idx]
        c=choose_exchange_design(self.F,self.active,n,self._lam,B=self.B,sigma=self.sigma,
                                 q=self.q,L=self.L,C_cap=self.C_cap,previous_mu=prior,mode=self.design_mode)
        d=c.design
        self._design=d.selected
        self._design_record=dict(design_selected=d.selected_name,design_reason=d.reason,anchor=self.recommend(),
              score_mvr=d.score_mvr,score_gap=d.score_gap,ceiling_ref=d.ceiling_ref,worst_all_gap=d.worst_all_gap,
              selected_worst_all=c.selected_worst_all,q_mvr=d.mvr.qmax,q_gap=None if d.gap is None else d.gap.qmax,
              mvr_design_hash=d.mvr.digest,gap_design_hash=None if d.gap is None else d.gap.digest,
              ambiguity_score_mvr=c.ambiguity_mvr,ambiguity_score_gap=c.ambiguity_gap,
              priority_mass_top_quartile=c.priority_mass_top_quartile)
        if self.store_shadow_actions:
            self._design_record["nominal_mvr_actions"]=d.mvr.actions
            self._design_record["nominal_gap_actions"]=None if d.gap is None else d.gap.actions
        self._pos,self._y=0,np.empty(n,dtype=np.float64)
