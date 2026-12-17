import itertools,unittest
from math import sqrt
import numpy as np
from bo_research.crkpe.pcce_residual_rank import PairPlan,central_rank,plan,certify,row_intervals

def control(gap=.4):
    F=np.array([[1,0,0],[0,1,0],[.99,0,.14],[0,.99,-.14]])
    theta=np.array([gap/2,-gap/2,-.6])
    f=F@theta
    a=np.repeat(np.arange(4),[4,4,64,64])
    exact=f[:,None]-f[None,:]
    pp=[plan(F,a,0,1,exact-.01,exact+.01,1.5,pool=q,history=h)
        for q,h in [(False,False),(True,False),(True,True)]]
    return f,a,pp

class TestRank(unittest.TestCase):
    def test_disjoint_and_same_geometry(self):
        f,a,ps=control()
        self.assertEqual([len(p.rows_i) for p in ps],[4,68,68])
        for p in ps:self.assertFalse(np.intersect1d(p.rows_i,p.rows_j).size)
        np.testing.assert_array_equal(ps[1].rows_i,ps[2].rows_i)
        np.testing.assert_array_equal(ps[1].rows_j,ps[2].rows_j)
    def test_deletion_allocation(self):
        a=np.linspace(-.5,.5,32);b=np.linspace(-.4,1.,32)
        ids=np.arange(64);z=np.r_[a,b];q=np.zeros(len(ids))
        p=PairPlan(0,1,ids[:32],ids[32:],q,q,3.)
        for c in (0,3,20):
            i,j=(row_intervals(xs,xs,c,.025,"rank",.25) for xs in [a,b])
            oracle=min(i[0][e]-j[1][f] for e in range(c+1) for f in range(c+1-e))
            self.assertAlmostEqual(certify(p,z,c,.025)[0],max(-3.,oracle))
    def test_bound_for_all_corrupt_data_fixed_control(self):
        f,a,p=control()
        noise=np.tile(np.array([-.16,-.08,0,.08]),len(a)//4)
        good=f[a]+noise
        for tt in itertools.combinations([0,4,8,60,80,130],2):
            y=good.copy();y[list(tt)]=[999.,-999.]
            for estimate in p:
                L,U=certify(estimate,y,2,.025)
                self.assertLessEqual(L,.4+1e-12)
                self.assertGreaterEqual(U,.4-1e-12)
        self.assertGreater(certify(p[2],good,2,.025)[0],0.)
        self.assertLess(certify(p[1],good,2,.025)[0],0.)
    def test_ks_no_data_and_infinite_replace(self):
        f,a,pp=control()
        self.assertEqual(central_rank(4,.01),0)
        lo,hi=certify(pp[0],f[a],16,.01,mode="ks")
        self.assertEqual((lo,hi),(-pp[0].radius,pp[0].radius))
        obs=f[a];obs[:8]=np.inf
        for mode in ["rank","ks"]:
            lo,hi=certify(pp[0],obs,8,.01,mode=mode)
            self.assertEqual((lo,hi),(-pp[0].radius,pp[0].radius))

if __name__=="__main__":unittest.main()
