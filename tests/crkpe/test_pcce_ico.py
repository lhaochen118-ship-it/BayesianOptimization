"""Opportunity guard, stock reference, and equal-budget mechanism checks."""
import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"experiments"/"crkpe"))
from run_pcce_ico_schedule import run
from bo_research.crkpe.pcce_ico import OpportunityPCCE
from bo_research.crkpe.pcce import RobustLeader

class TestICO(unittest.TestCase):
    def test_select_frozen_against_current_block_tape(self):
        a=OpportunityPCCE(np.eye(4),.25,31,C_cap=2)
        b=OpportunityPCCE(np.eye(4),.25,31,C_cap=2)
        for t in range(1,8):
            ai=a.select(t);bi=b.select(t);self.assertEqual(ai,bi)
            a.observe(ai,.20);b.observe(bi,.20)
        for t in range(8,16):
            ai=a.select(t);bi=b.select(t);self.assertEqual(ai,bi)
            self.assertEqual(a._design.digest,b._design.digest)
            self.assertEqual(a.ico[-1],b.ico[-1])
            a.observe(ai,100.);b.observe(bi,-100.)

    def test_public_singleton_fallback(self):
        p=OpportunityPCCE(np.ones((1,1)),.25,7,C_cap=1)
        for t in range(1,8):
            self.assertEqual(p.select(t),0)
            p.observe(0,.1)
        self.assertFalse(p.ico);self.assertEqual(p.cost_spent,0.)

    def test_reference_actions_when_opportunity_blocked(self):
        p=OpportunityPCCE(np.eye(4),.25,31,C_cap=2,budget_frac=0,local_frac=0)
        q=RobustLeader(np.eye(4),.25,31,C_cap=2)
        for t in range(1,32):
            a,b=p.select(t),q.select(t);self.assertEqual(a,b);p.observe(a,.1);q.observe(b,.1)
        self.assertFalse(any(x["used"] for x in p.ico))
        self.assertTrue(p.ico)

    def test_fresh_budget_and_guard(self):
        for job in [(77840,"rkhs",4,"clean"),(77841,"near-tie-correlated",16,"va")]:
            r=run(job)["results"]
            self.assertEqual(set(r),set("stock ico direct no-cost".split()))
            for name,d in r.items():
                self.assertFalse(any(d[k] for k in "guard_violations budget_violations cost_violations certificate_failure policy_failure".split()))
                self.assertLessEqual(d["used"],job[2])
                if name=="direct":self.assertEqual(d["indirect"],0)
                if name=="ico":self.assertLessEqual(d["certified_cost"],.01*3*1023+1e-9)

if __name__=="__main__":unittest.main()
