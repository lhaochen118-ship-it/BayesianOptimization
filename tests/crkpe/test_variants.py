"""Unit and integrated trace checks for experimental signed variants."""
from unittest import TestCase, main
from unittest.mock import patch

import numpy as np
from bo_research.crkpe.prototype import epoch_lambda
from bo_research.crkpe.variants import ArchiveSigned, SoftLambdaSigned, gap_closure


class SmokeVariants(TestCase):
    def test_gap_closure_and_negative_cycle(self):
        U=np.array([[0.,-.05,.7],[.9,0.,-.2],[.4,.5,0.]])
        close=gap_closure(U)
        self.assertTrue(np.all(close<=U))
        self.assertAlmostEqual(close[0,2],-.25)
        U[2,0]=.2
        self.assertIsNone(gap_closure(U))

    def test_fail_closed_no_reinstatement(self):
        P=ArchiveSigned(np.eye(2),.25,3)
        old=P.archive_upper.copy()
        fake={"upper":np.array([[0.,-1.],[-1.,0.]])}
        with patch("bo_research.crkpe.variants.certificate",return_value=fake):
            a=P.select(1);P.observe(a,0.)
        self.assertEqual(P.epochs[0]["commit_status"],"archive_infeasible_no_elimination")
        self.assertEqual(P.failures,1)
        np.testing.assert_array_equal(P.active,[0,1])
        np.testing.assert_array_equal(old,P.archive_upper)
        self.assertIn(P.recommend(),P.active)

    def test_fixed_tape_nested_monotone_archive_and_soft_lambda(self):
        T=4095; K=3; cap=8; B=1.5; sigma=.25
        true=np.array([1.,.45,-.35])
        rng=np.random.default_rng(9773)
        tape=rng.normal(0.,sigma,T)
        for typ in (ArchiveSigned,SoftLambdaSigned):
            P=typ(np.eye(K), sigma, T, B=B,C_cap=cap,exponent=.25)
            replay=typ(np.eye(K),sigma,T,B=B,C_cap=cap,exponent=.25)
            edits=0
            seen=set(P.active.tolist()); dropped=set()
            events=[]
            for t in range(1, T+1):
                a=P.select(t)
                y=true[a]+tape[t-1]
                if a==0 and tape[t-1]>0 and edits<cap:
                    y=-np.inf
                    edits+=1
                P.observe(a,y)
                events.append((a,y))
                now=set(P.active.tolist())
                self.assertTrue(now<=seen)
                dropped.update(seen-now)
                self.assertFalse(dropped & now)
                self.assertIn(P.recommend(), now)
                seen=now
            self.assertEqual(edits,cap)
            self.assertEqual(P.failures,0)
            self.assertEqual(P.recommend(),0)
            for t,(a,y) in enumerate(events,1):
                self.assertEqual(replay.select(t),a)
                replay.observe(a,y)
            self.assertEqual(replay.recommend(),P.recommend())
            asym_before=None
            for old,new in zip(P.epochs,replay.epochs):
                self.assertEqual(old["design_hash"],new["design_hash"])
                self.assertEqual(old["commit_status"],"completed")
                np.testing.assert_array_equal(old["upper"],new["upper"])
                prev=old["active_prev"]
                truth=true[prev,None]-true[prev]
                self.assertTrue(np.isfinite(old["upper"]).all())
                self.assertTrue(np.all(truth<=old["upper"]+1e-12))
                if typ is ArchiveSigned:
                    full=np.full((K,K),np.inf)
                    full[np.ix_(prev,prev)]=old["upper"]
                    if asym_before is not None:
                        self.assertTrue(np.all(full[np.ix_(prev,prev)]<=asym_before[np.ix_(prev,prev)]+1e-12))
                    asym_before=full
                else:
                    q=epoch_lambda(old["n"],cap,.25)
                    self.assertAlmostEqual(old["lambda"],np.sqrt(q))


if __name__=="__main__":
    main(verbosity=2)

