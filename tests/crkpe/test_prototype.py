"""Numerical unit and property checks; no regret-screen PASS is claimed."""
import itertools as it
import unittest
import numpy as np
from bo_research.crkpe.prototype import CRKPE, certificate, epoch_lambda, factor_kernel, make_design


class Smoke(unittest.TestCase):
    def test_lambda_crossover(self):
        for a, n in ((0., 4096), (.25, 65536)):
            self.assertEqual(epoch_lambda(n, 64, a), 1.)
            self.assertGreater(epoch_lambda(n//2, 64, a), 1.)
            self.assertLessEqual(epoch_lambda(n, n, a), n)
            self.assertEqual(epoch_lambda(n, 0, a), 1.)
            self.assertEqual(epoch_lambda(n, 2*n, a), n)
            self.assertEqual(epoch_lambda(n, 2*n, a, "fixed"), 1.)
        with self.assertRaises(ValueError):
            epoch_lambda(4, 1, -0.1)

    def test_psd_kernels_and_degenerate_contrast(self):
        K = np.array([[1.,1.,0.], [1.,1.,0.],[0.,0.,0.]])
        F = factor_kernel(K)
        np.testing.assert_allclose(F@F.T, K, atol=5e-15)
        P = CRKPE(K, .25, 35, C_cap=3, mode="signed")
        for t in range(1,36):
            x=P.select(t); P.observe(x, 7.)
        for e in P.epochs:
            ids=e["active_prev"]
            if 0 in ids and 1 in ids:
                i=list(ids).index(0); j=list(ids).index(1)
                self.assertAlmostEqual(e["upper"][i,j], 0., delta=1e-14)
                self.assertAlmostEqual(e["lower"][i,j], 0., delta=1e-14)
        with self.assertRaises(ValueError):
            factor_kernel([[1.,1.001],[1.001,1.]])
        P=CRKPE(np.zeros((3,3)),0.,3,C_cap=90,B=0.)
        xs=[P.select(t) for t in ()]
        for t in range(1,4):
            x=P.select(t); xs.append(x); P.observe(x, 0.)
        self.assertEqual(xs,[0,0,0])
        self.assertEqual(P.failures,0)

    def test_fixed_design_logdet(self):
        rng=np.random.default_rng(941)
        for K, n, lam in it.product((2,4,8),(1,7,29),(1.,2.25,13.)):
            F=rng.normal(size=(K,K-1)); F/=np.maximum(1,np.linalg.norm(F,axis=1))[:,None]
            S=make_design(F,np.arange(K),n,lam)
            X=F[S.actions]; V=lam*np.eye(F.shape[1])+X.T@X
            expected_v=np.sum(F*np.linalg.solve(V,F.T).T,axis=1).max()
            expected_logdet=np.linalg.slogdet(np.eye(n)+X@X.T/lam)[1]
            self.assertAlmostEqual(S.qmax**2,expected_v,delta=1e-12)
            self.assertAlmostEqual(S.logdet,expected_logdet,delta=1e-12)
            self.assertLessEqual(n*S.qmax**2,2*S.logdet+1e-12)

    def test_count_compression_vs_dense_and_box_oracle(self):
        rng=np.random.default_rng(4915)
        L=2.75; B=1.5; sigma=.24; q=4.0
        K=5
        F=rng.normal(size=(K,K-1)); F/=np.maximum(1,np.linalg.norm(F,axis=1))[:,None]
        active=np.arange(K)
        for n, cap, lam in it.product((1,3,8),(0,1,2,8,9),(1.,3.5)):
            des=make_design(F,active,n,lam)
            ids=des.actions; X=F[ids]
            y=rng.normal(size=n)*L
            # finite and both infinite extremes get clipped.
            y[0]=np.inf if cap%2 else -np.inf
            z=np.clip(y,-L,L)
            masks=np.asarray(list(it.product((0,1),repeat=n)),bool)
            masks=masks[masks.sum(axis=1)<=cap]
            V=lam*np.eye(F.shape[1])+X.T@X
            Cs,Ct,Ca=[certificate(F,active,ids,y,lam=lam,B=B,sigma=sigma,q=q,L=L,C_cap=cap,mode=mode)
                      for mode in ("signed","contrast","scalar")]
            for i,j in it.permutations(active,2):
                h=F[i]-F[j]; v=np.linalg.solve(V,h); a=X@v
                r=B*lam*np.linalg.norm(v)+sigma*q*np.linalg.norm(a)
                worst=np.max(masks@(L*np.abs(a)-a*z))
                if cap:
                    bad=2*L*np.sort(np.abs(a))[-cap:].sum()
                else:
                    bad=0.
                self.assertAlmostEqual(Cs["upper"][i,j], a@z+r+worst,delta=1e-12)
                self.assertAlmostEqual(Ct["upper"][i,j], a@z+r+bad,delta=1e-12)
                self.assertLessEqual(Cs["upper"][i,j],Ct["upper"][i,j]+1e-12)
                self.assertLessEqual(Ct["upper"][i,j],Ca["upper"][i,j]+1e-12)
            np.testing.assert_allclose(Cs["lower"],-Cs["upper"].T,atol=0.)

    def test_exhaustive_noiseless_replacements_and_ties(self):
        F=np.array([[1.,0.], [0.,1.], [0.,1.]])
        active=np.arange(3)
        B=1.5; L=B; sigma=0.
        theta=np.array([.8,-.1])
        f=F@theta
        for cap in (0,1,2,8):
            for mode in ("scalar","contrast","signed"):
                des=make_design(F,active,5,1.)
                for choices in it.product((-1,0,1),repeat=5):
                    if sum(d!=0 for d in choices)>cap:
                        continue
                    y=np.where(choices,f[des.actions]*0. + 10*np.array(choices),f[des.actions])
                    out=certificate(F,active,des.actions,y,lam=1.,B=B,sigma=sigma,q=4.,L=L,
                                    C_cap=cap,mode=mode)
                    truth=f[:,None]-f[None,:]
                    self.assertTrue(np.all(out["lower"]<=truth+1e-12))
                    self.assertTrue(np.all(out["upper"]>=truth-1e-12))

    def test_epoch_isolation_and_unfinished_block(self):
        P=CRKPE(np.eye(3),.25,14,C_cap=4)
        Q=CRKPE(np.eye(3),.25,14,C_cap=4)
        for t in range(1,4):
            i=P.select(t); j=Q.select(t)
            self.assertEqual(i,j)
            P.observe(i,0.);Q.observe(j,0.)
        # Third block is four queries. Change responses without changing its queries.
        for t in range(4,8):
            i=P.select(t); j=Q.select(t)
            self.assertEqual(i,j)
            P.observe(i,100. if t%2 else -100.)
            Q.observe(j,-10. if t%2 else 1000.)
        self.assertEqual(P.epochs[-1]["design_hash"], Q.epochs[-1]["design_hash"])
        for t in range(8,15):
            i=P.select(t);P.observe(i, 1e12)
        self.assertEqual([e["n"] for e in P.epochs], [1,2,4])
        self.assertIn(P.recommend(),P.active)

    def test_no_silent_logits_or_invalid_empty(self):
        P=CRKPE(np.eye(2),0,3,C_cap=0)
        arm=P.select(1)
        with self.assertRaises(RuntimeError):
            P.select(1)
        with self.assertRaises(ValueError):
            P.observe(1-arm,0.)
        P.observe(arm,float("nan"))
        self.assertEqual(P.failures,1)
        self.assertEqual(P.epochs[0]["commit_status"],"nan_no_elimination")
        np.testing.assert_array_equal(P.active,[0,1])
        self.assertNotIn("upper",P.epochs[0])


if __name__=="__main__":
    unittest.main(verbosity=2)

