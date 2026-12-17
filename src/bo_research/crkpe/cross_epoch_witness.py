"""Committed linear contrast witnesses under one global count budget.

For bounded RKHS features and independent Gaussian clean innovations, kept at
all measured slots whether edited or not. For clarity, float64 reference.
"""
from dataclasses import dataclass
import heapq
import math
import numpy as np

def mixture_boundary(variance: float, rho: float, error: float) -> float:
    if not (variance >= 0 and rho > 0 and 0 < error < 1):
        raise ValueError("bad mixture parameters")
    if variance == 0:
        return 0.
    return math.sqrt((variance + rho)*(math.log1p(variance/rho)-2*math.log(error)))

@dataclass(frozen=True)
class Certificate:
    lower: float
    mass: float
    signal: float
    bias: float
    noise: float
    edits: float
    variance: float
    rows: int

class CrossEpochWitness:
    def __init__(self,h,*,B,sigma,L,cap,delta,rho):
        self.h=np.array(h,dtype=float,copy=True)
        if self.h.ndim!=1 or not all(np.isfinite(self.h)):
            raise ValueError("h must be a finite vector")
        if not (all(math.isfinite(x) for x in (B,sigma,L,delta,rho))
                and min(B,sigma,L)>=0 and int(cap)==cap and cap>=0 and 0<delta<1 and rho>0):
            raise ValueError("invalid public model")
        self.h.flags.writeable=False
        self.B,self.sigma,self.L,self.cap,self.delta,self.rho=B,sigma,L,int(cap),delta,rho
        self._pending=None
        self._project=np.zeros_like(self.h)
        self._V=self._signal=self._mass=0.
        self._largest=[]
        self._rows=self._blocks=0

    def commit(self,features,weights,mass):
        if self._pending is not None:
            raise ValueError("previous commitment not finished")
        x=np.array(features,dtype=float,copy=True); w=np.array(weights,dtype=float,copy=True)
        if not (w.ndim==1 and w.size>0 and x.shape==(w.size,self.h.size)
                and np.isfinite(x).all() and np.isfinite(w).all() and math.isfinite(mass) and mass>=0):
            raise ValueError("invalid design")
        x.flags.writeable=w.flags.writeable=False
        self._pending=(w,float(mass),x.T@w)

    def close(self,observed):
        if self._pending is None:
            raise ValueError("commit an immutable witness before outcomes")
        w,m,p=self._pending
        y=np.asarray(observed,dtype=float)
        if y.shape!=w.shape:
            raise ValueError("unexpected response shape")
        z=np.clip(np.nan_to_num(y,nan=0.,posinf=self.L,neginf=-self.L),-self.L,self.L)
        self._signal+=float(w@z);self._V+=float(w@w)*self.sigma**2
        self._project+=p;self._mass+=m;self._rows+=len(w);self._blocks+=1;self._pending=None
        if self.cap:
            for v in self.L*np.abs(w)+w*z:
                if len(self._largest)<self.cap:
                    heapq.heappush(self._largest,float(v))
                elif v>self._largest[0]:
                    heapq.heapreplace(self._largest,float(v))
        return self.bound()

    def bound(self,*,fixed_z=None):
        """Optional deterministic terminal Gaussian z for a single block only.

        Caller must ensure selection of this single block is predeclared and
        weights are committed before its outcomes. No use on pooled weights.
        """
        if fixed_z is not None and (not math.isfinite(fixed_z) or fixed_z<0 or self._blocks!=1):
            raise ValueError("invalid fixed Gaussian z")
        if self._mass<=0:
            lower=-math.inf
        bias=self.B*np.linalg.norm(self._mass*self.h-self._project)
        noise=(mixture_boundary(self._V,self.rho,self.delta) if fixed_z is None
               else fixed_z*math.sqrt(self._V))
        edits=math.fsum(self._largest)
        if self._mass>0:
            lower=(self._signal-bias-noise-edits)/self._mass
        return Certificate(lower,self._mass,self._signal,float(bias),noise,edits,self._V,self._rows)
