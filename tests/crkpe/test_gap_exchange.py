"""Deterministic arithmetic and block-predictability checks for CR1-R V3."""
from unittest import TestCase

import numpy as np

from bo_research.crkpe.gap_exchange import (
    GapExchange, _apportion, _priority, _radius_and_sensitivity, choose_exchange_design,
)
from bo_research.crkpe.prototype import CRKPE, certificate, factor_kernel, make_design


class TestExchange(TestCase):
    def test_candidate_arithmetic_signed_parity(self):
        rng=np.random.default_rng(641)
        for dim in (0,2,5):
            X=rng.normal(size=(5,dim))
            X/=np.maximum(1.,np.linalg.norm(X,axis=1,keepdims=True))
            i,j=np.triu_indices(len(X),1)
            H=(X[i]-X[j]).T
            counts=np.array([1,0,3,2,4],dtype=np.int64)
            a=np.repeat(np.arange(len(X)),counts)
            cfg=dict(lam=1.5,B=1.5,L=2.7)
            for cap in (0,1,5,len(a),30):
                r,g,_,_=_radius_and_sensitivity(X,H,counts,sigma_q=1.,cap=cap,**cfg)
                y=rng.uniform(-4,4,len(a))
                k=dict(sigma=.25,q=4.,C_cap=cap,**cfg)
                sy=certificate(X,np.arange(len(X)),a,y, mode="contrast",**k)
                si=certificate(X,np.arange(len(X)),a,y, mode="signed",**k)
                np.testing.assert_allclose((sy["upper"]-sy["lower"])[i,j]/2,r,atol=1e-11)
                self.assertTrue(np.all((si["upper"]-si["lower"])[i,j]/2 <= r+1e-11))
                self.assertTrue(np.all(g>=0))

    def test_hand_fixture_selects(self):
        rng=np.random.default_rng(2)
        F=rng.normal(size=(6,4))
        F/=np.linalg.norm(F,axis=1,keepdims=True)
        active=np.arange(6)
        opts=dict(B=1.5,sigma=.25,q=5.,L=2.7,C_cap=8,previous_mu=[.65,.64,-.4,-.45,-.5,-.55])
        c=choose_exchange_design(F,active,128,1.,**opts)
        self.assertEqual(c.design.selected_name,"gap")
        self.assertLess(c.ambiguity_gap,c.ambiguity_mvr)
        self.assertLessEqual(c.selected_worst_all,c.design.ceiling_ref)
        self.assertNotEqual(c.design.mvr.digest,c.design.selected.digest)
        self.assertEqual(len(c.design.selected.actions),128)
        self.assertEqual(c.design.selected.digest,choose_exchange_design(F,active,128,1.,**opts).design.selected.digest)
        self.assertFalse(c.design.selected.actions.flags.writeable)
        self.assertTrue(np.all(np.isin(c.design.selected.actions,active)))

    def test_flat_gram_fallback(self):
        F=factor_kernel(np.ones((6,6)))
        a=np.arange(6)
        x=choose_exchange_design(F,a,32,1.,B=1.5,sigma=.25,q=4.,L=2.7,C_cap=6)
        self.assertEqual(x.design.selected_name,"mvr")
        self.assertEqual(x.design.selected.digest,make_design(F,a,32,1.).digest)

    def test_pre_y_same_schedule_then_shadow(self):
        F=np.array([[1.,0.,0.],[.98,.03,0.],[0.,.4,0.],[0.,0.,.6]])
        p,q=[GapExchange(F@F.T,.25,511,C_cap=8,store_shadow_actions=True) for _ in range(2)]
        for t in range(1,256):
            a,b=p.select(t),q.select(t)
            self.assertEqual(a,b)
            if p._design is not None:
                self.assertEqual(p._design.digest,q._design.digest)
                self.assertFalse(p._design.actions.flags.writeable)
            p.observe(a,.2 if t<128 else -np.inf)
            q.observe(b,.2 if t<128 else np.inf)
        self.assertEqual(len(p.epochs),8)
        self.assertEqual(p.epochs[-1]["mvr_design_hash"],q.epochs[-1]["mvr_design_hash"])
        for e in p.epochs:
            active=e["active_prev"]
            self.assertTrue(np.all(np.isin(e["nominal_mvr_actions"],active)))
            if "upper" in e:
                self.assertLessEqual(np.max((e["upper"]-e["lower"])/2),e["selected_worst_all"]+1e-10)
                self.assertLessEqual(e["selected_worst_all"],e["ceiling_ref"]+1e-10)

    def test_mvr_mode_exact_parity(self):
        K=np.exp(-np.abs(np.arange(8)[:,None]-np.arange(8)[None,:])*.35)
        p=GapExchange(K,.25,127,C_cap=4,design_mode="mvr")
        q=CRKPE(K,.25,127,C_cap=4,mode="signed")
        for t in range(1,128):
            a=p.select(t)
            self.assertEqual(a,q.select(t))
            for x in (p,q):
                x.observe(a,.3-.15*a)
        for e,o in zip(p.epochs,q.epochs):
            self.assertEqual(e["design_hash"],o["design_hash"])
            np.testing.assert_array_equal(e["upper"],o["upper"])

    def test_priority_and_rounding(self):
        i,j=np.triu_indices(4,1)
        H=(np.eye(4)[i]-np.eye(4)[j]).T
        r=np.ones(len(i))
        p=_priority(H,i,j,r,np.array([0.,-.05,-3.,-4.]))
        self.assertAlmostEqual(p.sum(),1)
        self.assertEqual(p.argmax(),0)
        self.assertGreater(p[0],p[-1])
        for n in (1,7,128):
            c=_apportion(np.array([.51,.27,.13,.09]),n)
            self.assertEqual(c.sum(),n)
            self.assertGreaterEqual(c.min(),0)
