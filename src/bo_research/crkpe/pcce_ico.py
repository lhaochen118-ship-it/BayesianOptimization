"""ICO Wave 0: opportunity-aware reallocation using stock signed witnesses."""
import math
import numpy as np
from .pcce import RobustLeader, robust_profile
from .prototype import Design


class OpportunityPCCE(RobustLeader):
    label = "PCCE-ICO"

    def __init__(self,*args,access="all",budget_frac=.01,local_frac=.025,**kwargs):
        super().__init__(*args,**kwargs)
        if access not in ("all","direct","no-cost"):raise ValueError("unknown access")
        if not (0<=budget_frac<=1 and 0<=local_frac<=1):raise ValueError("invalid fractions")
        self.access=access
        self.budget=2*self.B*self.T*budget_frac
        self.local_frac=local_frac
        self.cost_spent=0.
        self.ico=[]

    def _pre_scores(self):
        A=self.F[self.active]
        V=max(self.sigma**2,1e-6)*np.eye(self.F.shape[1])+self.F.T@(self.n_hist[:,None]*self.F)
        U=np.linalg.cholesky(V)
        return A@np.linalg.solve(U.T,np.linalg.solve(U,self.F.T@self.y_hist))

    def _begin(self):
        old=len(self.guards)
        super()._begin()
        if len(self.guards)==old:return
        ref=self._design
        a=self.active
        k,n=len(a),len(ref.actions)
        prev=self.epochs[-1]
        oldindex={int(x):j for j,x in enumerate(prev["active_prev"])}
        now=[oldindex[int(x)] for x in a]
        ub=prev["upper"][np.ix_(now,now)]
        bound=self.guards[-1]["bound"]
        cols=np.triu_indices(k,1)
        counts=np.bincount(ref.actions,minlength=self.K)[a]
        A=self.F[a]
        mu=self._pre_scores()
        incumbent=int(np.argmax(mu))
        target=[int(i) for i in np.argsort(-mu,kind="stable")[:min(4,k)]]
        possible=target if self.access=="direct" else list(range(k))
        def profile(c):
            return robust_profile(A,c,self._lam,self.B,self.sigma,self.q,self.L,min(n,self.C_cap))
        def value(r):
            R=np.zeros((k,k));R[cols]=r;R+=R.T.copy()
            return max(float(mu[j]-mu[incumbent]+R[j,incumbent]) for j in target if j!=incumbent)
        rr,_,_=profile(counts)
        val=value(rr)
        best=None
        n_guard=n_cost=n_both=0
        remain=max(0.,min(self.budget-self.cost_spent,2*self.B*n*self.local_frac))
        donors=[int(i) for i in np.argsort(-counts,kind="stable")[:2]]
        for donor in donors:
            if counts[donor]==0:continue
            levels=sorted(set(min(int(counts[donor]),max(1,math.floor(n*f))) for f in (.025,.06,.12)))
            for added in possible:
                if donor==added:continue
                for m in levels:
                    cost=max(0.,m*min(2*self.B,float(ub[donor,added])))
                    co=cost<=remain+1e-12
                    n_cost+=int(co)
                    c=counts.copy();c[donor]-=m;c[added]+=m
                    r,qmax,logdet=profile(c)
                    ga=bool(np.isfinite(r).all() and r.max()<=bound*(1-1e-12))
                    n_guard+=int(ga)
                    n_both+=int(co and ga)
                    if not ga or (self.access!="no-cost" and not co):continue
                    gain=val-value(r)
                    if gain<=1e-9:continue
                    score=gain/(max(.002*n,1e-10)+cost) if self.access!="no-cost" else gain
                    key=(score,gain,-cost)
                    if best is None or key>best[0]:best=(key,donor,added,m,r,qmax,logdet,cost)
        info=dict(n=n,used=False,donor=None,added=None,m=0,forecast=val,gain=0.,cost=0.,
                  prior_available=remain,n_cost=n_cost,n_guard=n_guard,n_both=n_both,
                  direct=True,reference=ref.digest,bound=bound,selected_r=max(map(float,rr)))
        if best is not None:
            key,donor,added,m,r,qmax,logdet,cost=best
            act=ref.actions.copy()
            idx=np.flatnonzero(act==a[donor])[-m:]
            act[idx]=a[added];act.flags.writeable=False
            self._design=Design(act,qmax,logdet)
            self.cost_spent+=cost
            info.update(used=True,donor=int(a[donor]),added=int(a[added]),m=m,gain=key[1],cost=cost,
                        direct=added in target,selected_r=float(r.max()))
        self.ico.append(info)
