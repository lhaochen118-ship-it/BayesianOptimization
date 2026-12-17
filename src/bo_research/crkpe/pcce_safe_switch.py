"""Passive, anytime robust paired-sign overlay for PCCE-R. Gaussian independent
clean noise (or paired sign probability <=1/2 under each directional null).
Do not use this evidence to alter the active set or the sampler.
"""
from itertools import combinations
import numpy as np


class PassiveSignSwitch:
    def __init__(self, k, cap, delta=.05, etas=(.55,.65,.75,.85,.95)):
        if int(k)!=k or k<1 or int(cap)!=cap or cap<0 or not 0<delta<1:
            raise ValueError("invalid arm count, cap, or delta")
        eta=np.asarray(etas,dtype=float)
        if eta.ndim!=1 or eta.size==0 or not np.all((eta>.5)&(eta<1)):
            raise ValueError("need fixed positive directional bets")
        self.k,self.cap=int(k),int(cap)
        self.la,self.lb=np.log(2*eta),np.log(2*(1-eta))
        self.cut=np.log(max(1,self.k*(self.k-1))/delta)
        self.n=np.zeros((k,k),np.int64)
        self.s=np.zeros_like(self.n)
        self.peak=np.full((k,k),-np.inf)
        self._design=None
        self.blocks=0

    def start(self, schedule):
        if self._design is not None:
            raise ValueError("previous block not supplied")
        a=np.asarray(schedule)
        if a.ndim!=1 or a.size==0 or not np.issubdtype(a.dtype,np.integer) or np.any((a<0)|(a>=self.k)):
            raise ValueError("bad schedule")
        self._design=a.astype(np.int64,copy=True)
        self._design.flags.writeable=False

    def finish(self, observations):
        if self._design is None:
            raise ValueError("freeze the schedule before observing the block")
        y=np.asarray(observations,dtype=float)
        if y.shape!=self._design.shape:
            raise ValueError("unexpected block size")
        d=self._design
        arms=np.unique(d)
        ys={a:y[d==a] for a in arms}
        for i,j in combinations(arms,2):
            u,v=ys[i],ys[j]
            m=min(u.size,v.size)
            self.n[i,j]+=m
            self.n[j,i]+=m
            self.s[i,j]+=np.count_nonzero(u[:m]>v[:m])
            self.s[j,i]+=np.count_nonzero(v[:m]>u[:m])
        ss=np.maximum(self.s-self.cap,0)[...,None]
        terms=ss*self.la+(self.n[...,None]-ss)*self.lb
        e=np.logaddexp.reduce(terms,axis=-1)-np.log(self.la.size)
        np.fill_diagonal(e,-np.inf)
        self.peak=np.maximum(self.peak,e)
        self._design=None
        self.blocks+=1

    def recommend(self, original):
        if int(original)!=original or not 0<=original<self.k:
            raise ValueError("bad terminal default")
        scores=self.peak[:,original]
        a=int(np.argmax(scores))
        return a if scores[a]>=self.cut else int(original)

    def chain_recommend(self, original):
        """Optional transitive closure of certified directed edges; target may be
        postselected. Select the widest-bottleneck path ending at original.
        """
        if int(original)!=original or not 0<=original<self.k:
            raise ValueError("bad terminal default")
        adj=np.where(self.peak>=self.cut,self.peak,-np.inf).copy()
        for a in range(self.k):
            adj=np.maximum(adj,np.minimum(adj[:,a,None],adj[a,None,:]))
        np.fill_diagonal(adj,-np.inf)
        out=int(np.argmax(adj[:,original]))
        return out if np.isfinite(adj[out,original]) else int(original)
