"""Guard, no leakage, saturation separation, and deterministic replay checks."""
from unittest import TestCase
import numpy as np
from bo_research.crkpe.pcce import PCCE, RobustLeader, robust_profile
from bo_research.crkpe.prototype import certificate, CRKPE


class TestPCCE(TestCase):
    def test_guard_matches_independent_certificate(self):
        rng = np.random.default_rng(54321)
        for d in (0, 2, 7):
            A = rng.normal(size=(5, d))
            A /= np.maximum(1., np.linalg.norm(A, axis=1, keepdims=True))
            counts = np.array([0, 3, 1, 0, 5])
            ids = np.repeat(np.arange(5), counts)
            for cap in (0, 3, 9, 99):
                kw = dict(lam=1.2, B=1.5, sigma=.25, q=4., L=2.)
                r, sd, ld = robust_profile(A, counts, cap=cap, **kw)
                ref = certificate(A, np.arange(5), ids, np.zeros(len(ids)), C_cap=cap, mode="contrast", **kw)
                np.testing.assert_allclose(r, ref["upper"][np.triu_indices(5, 1)], atol=1e-11)
                V = np.eye(d)*1.2+A[ids].T@A[ids]
                self.assertAlmostEqual(sd**2, np.diag(A@np.linalg.solve(V,A.T)).max())
                self.assertAlmostEqual(ld, np.linalg.slogdet(np.eye(len(ids))+A[ids]@A[ids].T/1.2)[1])

    def test_fixed_before_y(self):
        for cls in (PCCE, RobustLeader):
            p,q = [cls(np.eye(4), .25, 31, C_cap=4) for _ in range(2)]
            for t in range(1,16):
                a,b=p.select(t),q.select(t)
                self.assertEqual(a,b)
                self.assertEqual(p._design.digest,q._design.digest)
                self.assertFalse(p._design.actions.flags.writeable)
                p.observe(a, .2 if t<8 else -float("inf"))
                q.observe(b, .2 if t<8 else float("inf"))
            self.assertTrue(p.guards)
            self.assertTrue(all(g["r_max"] <= g["bound"]+1e-11 for g in p.guards))

    def test_saturation_is_not_deleted_from_certificate(self):
        p=RobustLeader(np.eye(4),.25,15,C_cap=1)
        q=CRKPE(np.eye(4),.25,15,C_cap=1,mode="signed")
        for policy in (p,q):
            a=policy.select(1)
            policy.observe(a,-policy.L)
        self.assertEqual(p.n_hist.sum(),0)
        self.assertGreater(np.linalg.norm(p.epochs[0]["mu"]),0.)
        np.testing.assert_equal(p.epochs[0]["upper"],q.epochs[0]["upper"])

    def test_explicit_fallback_identical(self):
        p=RobustLeader(np.eye(4),.25,63,C_cap=2,shares=())
        q=CRKPE(np.eye(4),.25,63,C_cap=2,mode="signed")
        for t in range(1,64):
            a,b=p.select(t),q.select(t)
            self.assertEqual(a,b)
            p.observe(a,.25*a)
            q.observe(b,.25*b)
        self.assertTrue(all(g["portion"]==0 for g in p.guards))
        self.assertEqual([e["design_hash"] for e in p.epochs],[e["design_hash"] for e in q.epochs])

    def test_validation(self):
        for kwargs in (dict(bonus=np.nan), dict(shares=(.1,.9)), dict(shares=(2.,))):
            with self.assertRaises(ValueError):
                RobustLeader(np.eye(2),.25,7,**kwargs)
