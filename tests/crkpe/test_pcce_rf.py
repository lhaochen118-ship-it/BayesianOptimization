"""Exhaustive support and boundary tests for forced-support certificates."""
from unittest import TestCase
import itertools
import numpy as np
from bo_research.crkpe.recycle import forced_box, RecycledLeader
from bo_research.crkpe.pcce import RobustLeader


class TestForcedSupport(TestCase):
    def test_exhaustive_support(self):
        rng=np.random.default_rng(731)
        tested=0
        for n in range(1,9):
            for cap in range(n+2):
                for d in range(min(cap,n)+1):
                    A=rng.normal(size=(4,3))
                    A=A/np.linalg.norm(A,axis=1)[:,None]
                    ids=rng.integers(4,size=n)
                    raw=rng.uniform(-.9,.9,n)
                    raw[:d]=rng.choice([-1.,1.],d)
                    kw=dict(lam=1.5,B=.5,sigma=.1,q=3.,L=1.,C_cap=cap+2,prev=2)
                    fresh=forced_box(A,np.arange(4),ids,raw,**kw)
                    X=A[ids]
                    V=1.5*np.eye(3)+X.T@X
                    for i,j in itertools.permutations(range(4),2):
                        v=np.linalg.solve(V,A[i]-A[j]); w=X@v
                        center=w@raw; base=.5*1.5*np.linalg.norm(v)+.1*3*np.linalg.norm(w)
                        dp=np.abs(w)-w*raw
                        best=max(dp[:d].sum()+dp[list(S)].sum() for k in range(min(n,cap)-d+1)
                                 for S in itertools.combinations(range(d,n),k))
                        self.assertLess(abs(fresh['upper'][i,j]-center-base-best),1e-10)
                        tested+=1
        self.assertEqual(tested,2496)

    def test_breach(self):
        p=RecycledLeader(np.eye(4),.25,15,C_cap=1)
        for t in range(1,8): p.observe(p.select(t),p.L if t in (2,3) else 0.)
        self.assertTrue(p.failures)
        self.assertEqual(p.epochs[-1]['commit_status'],'budget_breach_no_elimination')
        self.assertNotIn("upper",p.epochs[-1])
        self.assertEqual(len(p.active),4)

    def test_entry_not_last_observation_count(self):
        p=RecycledLeader(np.eye(4),.25,15,C_cap=3)
        for t in range(1,8): p.observe(p.select(t),-np.inf if t in (2,3,4) else 0.)
        self.assertEqual(p.failures,0)
        self.assertEqual([e['previous'] for e in p.width_diag],[0,0,2])
        self.assertEqual([e['known'] for e in p.width_diag],[0,2,3])

    def test_noiseless_boundary(self):
        p=RecycledLeader(np.eye(4),0,15,C_cap=0)
        for t in range(1,8): p.observe(p.select(t),p.L)
        self.assertEqual(p.known,0)
        self.assertEqual(p.failures,0)

    def test_interior_identity(self):
        p,q=[cls(np.eye(4),.25,127,C_cap=8) for cls in (RecycledLeader,RobustLeader)]
        for t in range(1,128):
            a,b=p.select(t),q.select(t)
            self.assertEqual(a,b)
            p.observe(a,-.5)
            q.observe(b,-.5)
        self.assertEqual(p.known,0)
        for a,b in zip(p.epochs,q.epochs):
            np.testing.assert_equal(a['upper'],b['upper'])
