"""Manifest-friendly synthetic GAP-DESIGN fixtures, with unchanged policy API."""
from __future__ import annotations
import math
from dataclasses import dataclass

import numpy as np

B = 1.5
LENGTH = 0.2
NU = {"matern32":1.5, "matern52":2.5}
REGIMES = ("rkhs", "near-tie-correlated", "near-tie-separated")
DEFAULT_GAP = 0.025
GAPS = (0.0125,0.025,0.075)
PEAK_HEIGHT = 0.56
EDGE_WIDTH = 0.10


@dataclass(frozen=True)
class Fixture:
    x: np.ndarray
    Kmat: np.ndarray
    f: np.ndarray
    norm: float
    support: tuple[int,...]

    def info(self):
        best,runner = np.argsort(-self.f,kind="stable")[:2]
        remainder = np.delete(self.f, [best,runner])
        return {"rkhs_norm":self.norm, "best":int(best), "runner_up":int(runner),
                "gap":float(self.f[best]-self.f[runner]),
                "runner_up_minus_tail_max":float(self.f[runner]-np.max(remainder)),
                "pair_distance":float(abs(self.x[best]-self.x[runner])),
                "pair_correlation":float(self.Kmat[best,runner]),
                "condition_number":float(np.linalg.cond(self.Kmat)),
                "len_support":len(self.support)}


def _gram(kind,x):
    nu=NU[kind]
    d=math.sqrt(2*nu)*np.abs(x[:,None]-x[None,:])/LENGTH
    return (1+d+(d*d/3 if kind=="matern52" else 0.0))*np.exp(-d)


def _near_tie(task, regime):
    kind,n,iid=str(task["kernel"]),int(task["K"]),int(task["instance"])
    delta=float(task.get("gap",DEFAULT_GAP))
    if delta not in GAPS:
        raise ValueError(f"near-tie gap must be registered in {GAPS}")
    # Stable across both topologies and objective gaps; topology-specific RNG
    # or outcome-dependent redraws are deliberately not used.
    rng=np.random.default_rng([20261217,iid,n,47])
    def band(count):
        return EDGE_WIDTH * (np.arange(count)+rng.uniform(.22,.78,count))/count
    n_left=(n-2)//2
    decoy=np.r_[band(n_left),1.-band(n-2-n_left)]
    phase=rng.uniform(-np.pi,np.pi)
    rewards=.10+.08*(2*decoy-1)**2+.03*np.sin(4*np.pi*decoy+phase)
    pair=(.45,.55) if regime=="near-tie-correlated" else (.25,.75)
    perm=rng.permutation(n)
    x=np.r_[pair,decoy][perm]
    f=np.r_[PEAK_HEIGHT,PEAK_HEIGHT-delta,rewards][perm]
    Kmat=_gram(kind,x)
    # For the unique minimum-norm kernel interpolant on these distinct nodes,
    # f=K alpha and ||f||_H^2=f^T K^{-1} f=||chol(K)^{-1} f||_2^2.
    # No jitter, projection, shrinkage, heuristic rescaling, or new draws.
    L=np.linalg.cholesky(Kmat)
    norm=float(np.linalg.norm(np.linalg.solve(L,f)))
    order=np.argsort(-f,kind="stable")
    if not np.array_equal(perm[order[:2]],[0,1]) or not math.isclose(f[order[0]]-f[order[1]],delta,rel_tol=0.,abs_tol=1e-14):
        raise ArithmeticError("fixture does not realize the prescribed top-two order and gap")
    if norm > B or not np.isfinite(norm):
        raise ArithmeticError("fixed fixture violates the RKHS norm contract; do not silently rescale")
    return Fixture(x,Kmat,f,norm,tuple(range(n)))


def _generic(task):
    # Byte-identical V1 geometry/rewards for the same kernel, K and instance.
    kind,n,iid=str(task["kernel"]),int(task["K"]),int(task["instance"])
    rng=np.random.default_rng([20261217,iid,n,11])
    x=np.sort(rng.uniform(0.0,1.0,n))
    Kmat=_gram(kind,x)
    support=rng.choice(n,max(2,n//4),replace=False)
    a=np.zeros(n)
    a[support]=rng.standard_normal(len(support))
    f=Kmat@a
    scale=B/math.sqrt(float(a@f))
    f *= scale
    # Exact representer norm from original coefficients, numerically stable
    # even if a legacy seed drew almost-neighboring points.
    norm=math.sqrt(float((scale*a)@f))
    return Fixture(x,Kmat,f,norm,tuple(map(int,support)))


def fixture(task):
    regime=task.get("regime","rkhs")
    if regime not in REGIMES or task["kernel"] not in NU or not (4<=int(task["K"])<=32):
        raise ValueError("registered regime/kernel with 4<=K<=32 required")
    if int(task["instance"])<0:
        raise ValueError("instance must be nonnegative")
    if regime=="rkhs":
        if task.get("gap") is not None:
            raise ValueError("generic RKHS gap is incidental; pass no gap instead of pretending it is fixed")
        return _generic(task)
    return _near_tie(task,regime)


def make_instance(task):
    payload=fixture(task)
    return payload.Kmat,payload.f
