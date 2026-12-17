"""Fresh CR1-V2 contract and oracle checks (not an efficacy test)."""
from unittest import TestCase, main
from unittest.mock import patch

import numpy as np

from bo_research.crkpe.gap_policy_v2 import AllPairEnvelope, choose_envelope_design, envelope_scores, _options
from bo_research.crkpe.gap_policy import _cov, radii
from bo_research.crkpe.prototype import CRKPE, certificate, factor_kernel, epoch_lambda
from bo_research.crkpe.signed_envelope import signed_envelope, signed_envelope_grouped


class EnvelopeSmoke(TestCase):
    def test_rank_two_and_count_compression_vs_dense(self):
        rng=np.random.default_rng(2619)
        X=rng.normal(size=(6,3)); X/=np.linalg.norm(X,axis=1)[:,None]
        rows,cols=np.triu_indices(len(X),1);H=(X[rows]-X[cols]).T
        count=np.arange(6)+4
        for shift in (1,3):
            for C in (0,1,4,80):
                opt=dict(lam=1.7,B=1.5,sigma_q=.45,L=2.6,C=C)
                R,_=_cov(X,count,opt["lam"])
                i,j=np.array([0,1,2,3,4,5]),np.array([1,0,3,2,5,4])
                scores,n=_options(X,count,H,R,i,j,shift,**opt)
                for b in range(len(n)):
                    Y=np.repeat(X,n[b],axis=0)
                    a=np.linalg.solve(opt["lam"]*np.eye(3)+Y.T@Y,H)
                    w=Y@a
                    for p in range(H.shape[1]):
                        A=opt["B"]*opt["lam"]*np.linalg.norm(a[:,p])+opt["sigma_q"]*np.linalg.norm(w[:,p])
                        ref=signed_envelope(w[:,p],cap=C,clip=opt["L"],base=A)
                        self.assertAlmostEqual(scores[b,p],ref,delta=1e-12)

    def test_box_envelope_attained_in_actual_signed_certificate(self):
        X=factor_kernel(np.eye(3)+0)
        ids=np.array([0,1,0,2,2,1,0])
        H=X[0]-X[1]
        Y=X[ids]
        lam=1.7; B=1.5; sigma=.25; q=2.; L=3.
        u=np.linalg.solve(lam*np.eye(X.shape[1])+Y.T@Y,H)
        w=Y@u; bias=B*lam*np.linalg.norm(u)+sigma*q*np.linalg.norm(w)
        for C in (0,1,2,7,8):
            order=np.argsort(-abs(w))
            z=np.zeros(len(w))
            z[order[:C]]= np.sign(w[order[:C]])*L
            z[order[C:2*C]]= -np.sign(w[order[C:2*C]])*L
            d=certificate(X,np.arange(3),ids,z,lam=lam,B=B,sigma=sigma,q=q,L=L,C_cap=C,mode="signed")
            half=(d["upper"][0,1]-d["lower"][0,1])/2
            self.assertAlmostEqual(half,signed_envelope(w,cap=C,clip=L,base=bias),delta=1e-12)

    def test_guard_fallback_and_actual_design_gain(self):
        rng=np.random.default_rng(61982)
        x=np.sort(rng.uniform(size=8)); d=abs(x[:,None]-x)/.2
        X=factor_kernel(np.exp(-d*d/2)); a=np.arange(8); n=256; opt=dict(B=1.5,sigma=.25,q=4.,L=3.,C_cap=8)
        z=choose_envelope_design(X,a,n,epoch_lambda(n,8,.25),**opt)
        self.assertEqual(z.selected_name,"gap")
        self.assertFalse(z.selected.actions.flags.writeable)
        self.assertLess(z.score_gap,z.score_mvr)
        self.assertLess(z.worst_all_gap,z.ceiling_ref)
        np.testing.assert_array_equal(z.selected.actions[:128],z.mvr.actions[:128])
        self.assertEqual(len(z.selected.actions),n)
        B=choose_envelope_design(X,a,n,1.,mode="mvr",**opt)
        with patch("bo_research.crkpe.gap_policy_v2._options",side_effect=FloatingPointError):
            v=choose_envelope_design(X,a,n,1.,**opt)
        self.assertEqual(v.reason,"numerical_fallback")
        self.assertEqual(v.selected.digest,B.mvr.digest)
        too_large=choose_envelope_design(np.eye(33),np.arange(33),8,1.,**opt)
        self.assertEqual(too_large.reason,"outside_size_cap")

    def test_fixed_before_y_and_mvr_exact_control(self):
        x=np.linspace(0,1,8); d=abs(x[:,None]-x)/.2
        K=np.exp(-d*d/2); sig=.25; T=255
        policies=[AllPairEnvelope(K,sig,T,C_cap=8,store_shadow_actions=True) for _ in (0,1)]
        ctrl=[AllPairEnvelope(K,sig,T,C_cap=8,design_mode="mvr"), CRKPE(K,sig,T,C_cap=8,mode="signed")]
        for t in range(1,64):
            i,j=(p.select(t) for p in policies)
            self.assertEqual(i,j)
            for p,obs in zip(policies,([0.,0.] if t<32 else [np.inf,-np.inf])):
                p.observe(i,obs)
        self.assertEqual(policies[0].epochs[-1]["design_hash"],policies[1].epochs[-1]["design_hash"])
        for t in range(1,T+1):
            i,j=(p.select(t) for p in ctrl)
            self.assertEqual(i,j)
            for p in ctrl:
                p.observe(i,float(x[i]))
        for a,b in zip(*[p.epochs for p in ctrl]):
            self.assertEqual(a["design_hash"],b["design_hash"])
            np.testing.assert_array_equal(a["upper"],b["upper"])


if __name__=="__main__":
    main(verbosity=2)

