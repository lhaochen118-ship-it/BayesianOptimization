import unittest
import numpy as np
from scipy.special import ndtr
from scipy.stats import binom
from ico_diff_rank_wave import ATEST,CUTS,KTH,LOOKS,get_evidence,slot_match

class TestFixedLooks(unittest.TestCase):
    def test_predeclared_exact_threshold(self):
        for c in CUTS:
            for n,k in zip(LOOKS,KTH[c]):
                self.assertLessEqual(binom.sf(k-1,n,ndtr(-c)),ATEST)
                self.assertGreater(binom.sf(k-2,n,ndtr(-c)),ATEST)
    def test_capped_debit_boundary_and_strong_control(self):
        cap=32
        for c in CUTS:
            n=int(LOOKS[0]);k=int(KTH[c][0])+cap
            d=np.r_[np.ones(k),-np.ones(n-k)]
            self.assertEqual(get_evidence(d,c,cap),n)
            d[0]=-1
            self.assertEqual(get_evidence(d,c,cap),0)
            self.assertEqual(get_evidence(np.ones(127),c,cap),0)
    def test_chronological_matching_no_reuse(self):
        ids=np.array([0,0,2,1,1,2,2,0,1,2])
        a,b=slot_match(0,1,ids)
        np.testing.assert_array_equal(a,[0,1,7]);np.testing.assert_array_equal(b,[3,4,8])
        self.assertEqual(np.unique(np.r_[a,b]).size,6)
    def test_offset_is_strict(self):
        self.assertEqual(get_evidence(np.full(128,.2),.2,0),0)
        self.assertEqual(get_evidence(np.full(128,.20001),.2,0),128)

