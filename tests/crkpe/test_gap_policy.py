"""Exact-calculation, guard, endpoint and replay checks for CR1 gap design."""
import itertools
from unittest import TestCase, main

import numpy as np

from bo_research.crkpe.gap_policy import GapDirected, choose_gap_design, radii
from bo_research.crkpe.prototype import certificate, epoch_lambda, factor_kernel, make_design


class GapSmoke(TestCase):
    def test_exact_radius_matches_dense_expansion(self):
        rng = np.random.default_rng(67943)
        X = factor_kernel(np.eye(4) * .8 + np.ones((4,4)) * .2)
        H = (X[1:] - X[0]).T
        counts = rng.integers(0,6,size=(12,4))
        for lam, cap in itertools.product((1.,2.75),(0,1,3,64)):
            vc = [np.linalg.solve(lam*np.eye(X.shape[1])+X.T@(c[:, None]*X), H) for c in counts]
            out = radii(X, H, np.asarray(vc), counts, lam=lam, B=1.5, sigma_q=.75,L=2.75,C=cap)
            for i, c in enumerate(counts):
                seq = np.repeat(X, c, axis=0)
                a = seq @ vc[i]
                base = 1.5*lam*np.linalg.norm(vc[i],axis=0)+.75*np.linalg.norm(a,axis=0)
                if cap:
                    base += 5.5*np.sort(abs(a),axis=0)[-cap:].sum(axis=0)
                np.testing.assert_allclose(out[i],base,atol=1e-12)

    def test_guard_radius_and_nonvacuity(self):
        for k,n,cap in itertools.product((3,4,8),(4,17,128),(0,8)):
            F=np.eye(k)
            C=choose_gap_design(F,np.arange(k),0,n,1.,B=1.5,sigma=.25,q=4.,L=3.,C_cap=cap)
            self.assertEqual(len(C.selected.actions), n)
            g=C.gap
            if g is not None:
                m=(n+1)//2
                np.testing.assert_array_equal(g.actions[:m],C.mvr.actions[:m])
                self.assertLessEqual(m*g.qmax*g.qmax,2*g.logdet+1e-10)
                if C.selected_name=="gap":
                    self.assertLess(C.score_gap,C.score_mvr)
                    self.assertLessEqual(C.worst_all_gap,C.ceiling_ref)
                else:
                    self.assertEqual(C.mvr.digest, C.selected.digest)
        C=choose_gap_design(np.eye(4),np.arange(4),0,128,1.,B=1.5,sigma=.25,q=4.,L=3.,C_cap=64)
        self.assertEqual(C.selected_name,"gap")
        self.assertLess(C.score_gap,C.score_mvr)
        self.assertFalse(C.gap.actions.flags.writeable)

    def test_size_fallback_and_arm_mismatch(self):
        k=33; F=np.eye(k); n=8
        D=choose_gap_design(F,np.arange(k),0,n,1.,B=1.5,sigma=.25,q=4.,L=3.,C_cap=8)
        B=make_design(F,np.arange(k),n,1.)
        self.assertEqual(D.reason,"outside_size_cap")
        self.assertEqual(D.selected.digest,B.digest)
        with self.assertRaises(ValueError):
            choose_gap_design(F,np.arange(k),k,n,1.,B=1.5,sigma=.25,q=4.,L=3.,C_cap=8)

    def test_copy_of_frozen_block_pre_y(self):
        inst=(np.eye(4),.25,255)
        p=GapDirected(*inst,C_cap=8,store_shadow_actions=True)
        r=GapDirected(*inst,C_cap=8,store_shadow_actions=True)
        # Same initial rounds, then entirely different rewards in a frozen design.
        for t in range(1,16):
            i,j=p.select(t),r.select(t)
            self.assertEqual(i,j)
            p.observe(i,0.);r.observe(j,0.)
        for t in range(16,32):
            i,j=p.select(t),r.select(t)
            self.assertEqual(i,j)
            p.observe(i,np.inf);r.observe(j,-np.inf)
        e,f=p.epochs[-1],r.epochs[-1]
        self.assertEqual(e["design_hash"],f["design_hash"])
        self.assertEqual(e["anchor"],f["anchor"])
        self.assertEqual(e["score_gap"],f["score_gap"])
        np.testing.assert_array_equal(e["nominal_gap_actions"],f["nominal_gap_actions"])
        self.assertIn(p.recommend(),p.active)

    def test_signed_coverage_and_deterministic_replay(self):
        f=np.array([1.,.4,-.25,-.7])
        T=511
        tape=np.random.default_rng(7722).normal(0.,.25,T)
        for mode in ("gap","mvr"):
            P=GapDirected(np.eye(4),.25,T,C_cap=8,design_mode=mode)
            Q=GapDirected(np.eye(4),.25,T,C_cap=8,design_mode=mode)
            consumed=0
            for t in range(1,T+1):
                a=P.select(t)
                self.assertEqual(a,Q.select(t))
                r=f[a]+tape[t-1]
                if a==0 and consumed<8 and tape[t-1]>0:
                    r=-np.inf;consumed+=1
                P.observe(a,r);Q.observe(a,r)
            self.assertEqual(P.failures,0)
            self.assertEqual(consumed,8)
            for e,h in zip(P.epochs,Q.epochs):
                self.assertEqual(e["design_hash"],h["design_hash"])
                u=f[e["active_prev"]]
                d=u[:,None]-u[None,:]
                self.assertTrue(np.all(e["upper"]+1e-12>=d))
                self.assertTrue(np.all(e["lower"]-1e-12<=d))
                np.testing.assert_array_equal(e["lower"],h["lower"])
                self.assertIn(0,e["active_next"])


if __name__=="__main__":
    main(verbosity=2)

