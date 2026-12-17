"""Tiny proof and budget controls for the independent terminal verifier."""
import itertools,sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"experiments"/"crkpe"))
from pcce_terminal_pilot import rank,bounds,test_pair as pair_lower_bound,decisions,run
class TerminalPilotTest(unittest.TestCase):
    def test_binomial_ranks(self):
        self.assertEqual(rank(4,2,.1),0);self.assertEqual(rank(10,2,.1),2);self.assertEqual(rank(10,2,.001),0)
    def test_shared_vs_enumerated(self):
        x=np.arange(32.);y=1.5*np.arange(32)
        for c in [0,2,4,12,40]:
            allvals=[bounds(x,rank(32,2,.1),i)[0]-bounds(y,rank(32,2,.1),j)[1] for i in range(c+1) for j in range(c+1-i)]
            self.assertEqual(pair_lower_bound(x,y,c,2),min(allvals))
    def test_contaminated_order_cover(self):
        clean=np.array([-2.,-1.,0,1,2]);r=2
        for key in itertools.product((-5.,0.,5.),repeat=2):
            for inds in itertools.combinations(range(5),2):
                z=clean.copy();z[list(inds)]=key;lo,hi=bounds(np.sort(z),r,len(inds))
                self.assertLessEqual(lo,clean[r-1]);self.assertGreaterEqual(hi,clean[-r])
    def test_nonvacuous_shift(self):
        self.assertEqual(decisions([[0]*64,[1]*64],[7,2],4),(2,2,True))
        self.assertEqual(decisions([[0]*64,[1]*64],[7,2],64),(2,7,False))
    def test_tie_incumbent(self):
        self.assertEqual(decisions([[0]*32,[0]*32],[3,8],4),(3,3,False))
    def test_nondegenerate_rank_shift(self):
        cl=np.linspace(-1,1,32)
        for m in [0,1,3]:
            for changed in itertools.combinations(range(8),m):
                z=cl.copy();z[list(changed)]=100
                lo,hi=bounds(np.sort(z),rank(len(cl),2,.1),m)
                self.assertLessEqual(lo,0);self.assertGreaterEqual(hi,0)
    def test_equal_suffix_and_switch_budget(self):
        row=run((912,639,4,"lateVA"));methods=row["methods"]
        self.assertEqual(set(methods),set("M2 M4 R2 R4 PCCE CW".split()))
        for k in (2,4):
            a,b=methods[f"M{k}"],methods[f"R{k}"]
            self.assertEqual(a["cumulative"],b["cumulative"]);self.assertEqual(a["used"],b["used"])
            self.assertLessEqual(a["used"],4);self.assertEqual(len(set(a["shortlist"])),len(a["shortlist"]))
        self.assertEqual(row["epoch_failures"]+row["policy_failures"],0)
if __name__=="__main__":unittest.main()
