import unittest,itertools
import numpy as np
from bo_research.crkpe.pcce_safe_switch import PassiveSignSwitch

class TestSafeSwitch(unittest.TestCase):
    def test_control(self):
        t=PassiveSignSwitch(2,1)
        self.assertEqual(t.recommend(1),1)
        t.start([0,1]*40); t.finish([0,1]*40)
        self.assertEqual(t.recommend(0),1);self.assertEqual(t.recommend(1),1)

    def test_cap_aggregate(self):
        t=PassiveSignSwitch(2,2,etas=[.8])
        for _ in range(3):
            t.start([0,1]*3);t.finish([0,1]*3)
        self.assertEqual(t.n[1,0],9);self.assertEqual(t.s[1,0],9)
        self.assertAlmostEqual(t.peak[1,0],7*np.log(1.6)+2*np.log(.4))
    
    def test_copy_roles_and_ties(self):
        seq=np.array([0,0,0,1,1]);t=PassiveSignSwitch(2,0)
        t.start(seq);seq[:]=1;t.finish([2,1,-5,1,1])
        self.assertEqual(t.n[0,1],2);self.assertEqual(t.s[0,1],1);self.assertEqual(t.s[1,0],0)

    def test_reject_incomplete(self):
        t=PassiveSignSwitch(2,0);t.start([0,1])
        with self.assertRaises(ValueError):t.start([1,0])
        with self.assertRaises(ValueError):t.finish([9])
        self.assertEqual(t.recommend(1),1)
        t.finish([0,1])
        with self.assertRaises(ValueError):t.finish([2,1])

    def test_pathwise_edits(self):
        d=[0,1,0,1,1,0];clean=np.array([1,2,-1,2,0,1],float)
        for C in (0,1,2):
            for slots in itertools.combinations(range(6),C):
                for repl in itertools.product([-4.,4.], repeat=C):
                    z=clean.copy();z[list(slots)]=repl
                    t=PassiveSignSwitch(2,C,etas=[.71])
                    a=PassiveSignSwitch(2,0,etas=[.71])
                    for p,x in ((t,z),(a,clean)):p.start(d);p.finish(x)
                    for i,j in ((0,1),(1,0)):
                        self.assertLessEqual(t.peak[i,j],a.peak[i,j]+1e-12)
                    

    def test_closure_path_only(self):
        t=PassiveSignSwitch(3,0)
        t.start([1,2]*50);t.finish([2,3]*50)
        t.start([0,1]*30);t.finish([1,2]*30)
        self.assertEqual(t.recommend(0),1)
        self.assertGreaterEqual(t.chain_recommend(0),1)
        # A stronger second edge cannot increase the weakest edge.
        self.assertEqual(t.recommend(2),2)
        self.assertEqual(t.chain_recommend(2),2)

    def test_path_beats_weak_direct(self):
        t=PassiveSignSwitch(4,0)
        # 1->2 (60 pairs), 2->0 (60), 3->0 (25). Tie-break on
        # compound/standalone equal bottlenecks prefers smallest index.
        for sg,n in [((1,2),60),((2,0),60),((3,0),25)]:
            t.start(list(sg)*n);t.finish([1.,0.]*n)
        self.assertEqual(t.recommend(0),2)
        self.assertEqual(t.chain_recommend(0),1)
        
if __name__=="__main__":unittest.main()
