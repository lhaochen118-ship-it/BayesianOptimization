"""Feasible grouped-dual lower bounds for the CR-KPE witness epigraph."""
from dataclasses import dataclass
import math
import numpy as np


@dataclass(frozen=True)
class DualCertificate:
    lower: float
    v: np.ndarray
    b: np.ndarray
    bias_norm: float
    noise_norm: float
    attack_l1: float
    attack_linf: float
    direction: str


def _norm(x):
    x = np.asarray(x)
    scale = float(np.max(np.abs(x))) if x.size else 0.
    return scale * float(np.linalg.norm(x / scale)) if scale else 0.


def _project(x, n, lim, budget):
    if lim == 0 or budget == 0:
        return np.zeros_like(x)
    a = np.abs(x)
    if np.dot(n, np.minimum(lim, a)) <= budget:
        return np.clip(x, -lim, lim)
    # Weighted capped soft threshold: g(t)=sum_j n_j min(lim,(|x_j|-t)_+).
    # On each segment g is linear; slope changes only at |x_j|-lim and |x_j|.
    mass = float(np.dot(n,np.minimum(lim,a)))
    events = sorted([(float(v-lim),-float(w)) for v,w in zip(a,n) if v>lim]
                    +[(float(v),float(w)) for v,w in zip(a,n) if v>0.])
    slope = -float(n[(a>0.)&(a<=lim)].sum())
    start = 0.
    for end,delta in events:
        mass_end = mass+slope*(end-start)
        if slope<0. and mass_end<=budget:
            tau = start+(mass-budget)/(-slope)
            return np.copysign(np.clip(a-tau,0.,lim),x)
        mass, start, slope = mass_end, end, slope+delta
    return np.zeros_like(x)


def check_dual(F, counts, h, w, C, B, noise_coeff, L):
    """Feasible lower bound; w is a primal vector of group TOTAL coefficients.

    Bounds in observation space: norm_n(a)=sqrt(sum_j n_j*a_j**2),
    norm_1,n(b)=sum_j n_j*abs(b_j), and norm_inf(b)=max_j abs(b_j).
    Constraint is F@v = a+b, with norms <= noise_coeff, 2L*C and 2L.
    A small bound does not imply a poor primal, only a weak dual candidate.
    """
    F, h, w = map(lambda x: np.asarray(x, dtype=float), (F, h, w))
    ints = np.asarray(counts)
    if (F.ndim != 2 or not len(F) or ints.shape != (len(F),)
            or ints.dtype.kind not in "iu" or np.any(ints <= 0)
            or h.shape != (F.shape[1],) or w.shape != (len(F),)
            or not all(np.isfinite(x).all() for x in (F,h,w))):
        raise ValueError("invalid grouped contrast shapes/counts")
    if not isinstance(C,(int,np.integer)) or isinstance(C,(bool,np.bool_)) or C<0:
        raise ValueError("expected integer cap")
    if not all(math.isfinite(x) and x >= 0 for x in (B,noise_coeff,L)):
        raise ValueError("invalid coefficients")
    n = ints.astype(float)
    g = np.sqrt(n)
    attack_inf = 2.*L
    C = min(int(C),sum(map(int,ints)))
    attack_l1 = attack_inf * C
    zero = DualCertificate(0.,np.zeros_like(h),np.zeros(len(n)),0.,0.,0.,0.,"zero")
    if B == 0 or not np.any(h):
        return zero
    r = h - F.T @ w
    rn, hn = _norm(r), _norm(h)
    dirs = [("contrast", h / hn)]
    if rn:
        r = r / rn
        v = h / hn
        dirs.append(("primal_residual",r))
        dirs.extend((f"residual_mix_{j}", r + j*v)
                    for j in (-1., -.25, -.0625, .0625, .25, 1.))
    best = zero
    safety = 1.-256*np.finfo(float).eps
    for key,d in dirs:
        nd = _norm(d)
        if not nd:
            continue
        v0 = (B/nd)*d
        x = F @ v0
        if not np.isfinite(x).all():
            continue
        if noise_coeff == 0:
            a1, ai = float(np.dot(n,np.abs(x))), float(np.max(np.abs(x)))
            scale = min([1., attack_inf/ai if ai else 1., attack_l1/a1 if a1 else 1.])*safety
            v = v0*scale
            b = F@v
        else:
            # Reproject at scaled v before deciding feasibility; linear scaling
            # of a projection from v0 is valid but generally loses most of the lower bound.
            b0 = _project(x,n,attack_inf,attack_l1)
            if _norm(g*(x-b0))<=noise_coeff:
                lo=1.
            else:
                lo,hi=0.,1.
                for _ in range(36):
                    mid=lo+(hi-lo)/2
                    y=x*mid
                    bmid=_project(y,n,attack_inf,attack_l1)
                    if _norm(g*(y-bmid))<=noise_coeff:
                        lo=mid
                    else:
                        hi=mid
            v=v0*(lo*safety)
            y=F@v
            b=_project(y,n,attack_inf,attack_l1)
            # Numerical feasibility check and safe common rescaling of v,b.
            rr=_norm(g*(y-b)); ai=float(np.max(np.abs(b))); a1=float(np.dot(n,np.abs(b)))
            alpha=min(1.,noise_coeff/rr if rr else 1.,attack_inf/ai if ai else 1.,
                      attack_l1/a1 if a1 else 1.)*safety
            v,b=v*alpha,b*alpha
        nv = _norm(v)
        nr = _norm(g*(F@v-b))
        ni = float(np.max(np.abs(b)))
        n1 = float(np.dot(n,np.abs(b)))
        if nv>B or nr>noise_coeff or ni>attack_inf or n1>attack_l1:
            continue
        # Dot product evaluated at wider precision; pad downward.
        products = np.asarray(h,np.longdouble)*np.asarray(v,np.longdouble)
        lower = float(np.sum(products)-np.sum(np.abs(products))*np.longdouble(64*np.finfo(float).eps))
        if lower>best.lower:
            best = DualCertificate(lower,v,b,nv,nr,n1,ni,key)
    return best

