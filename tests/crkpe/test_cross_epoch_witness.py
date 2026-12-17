import itertools, math, unittest
import numpy as np
from bo_research.crkpe.cross_epoch_witness import CrossEpochWitness, mixture_boundary

class TestCrossEpoch(unittest.TestCase):
    def new(self,C=1,sigma=0.,h=(1.,-1.)):
       return CrossEpochWitness(h,B=1.,sigma=sigma,L=1.5,cap=C,delta=.05,rho=.25)

    def test_commit_is_copied_and_reject_recommit(self):
       p=self.new(); w=np.array([1.,-1.]);x=np.eye(2)
       p.commit(x,w,1.);w[:]=0.;x[:]=0.
       with self.assertRaises(ValueError):p.commit(x,w,1)
       q=p.close([1,0])
       self.assertEqual(q.signal,1.);self.assertEqual(q.bias,0.)
       with self.assertRaises(ValueError):p.close([0,0])

    def test_global_budget_not_charged_per_block(self):
       p=self.new()
       for k in range(3):
          p.commit(np.eye(2),[1,-1],1);z=p.close([1,0])
       self.assertEqual(z.edits,2.5);self.assertEqual(z.mass,3);self.assertEqual(z.rows,6)
       self.assertAlmostEqual(z.lower,1/6)

    def test_every_edit_mask_and_extreme_sign(self):
       x=np.tile(np.eye(2),(3,1));w=np.array([1,-1,.5,-.5,2,-2]);f=np.array([.6,-.12]);z=x@f
       for k in range(3):
          for s in itertools.combinations(range(6),k):
             for alt in itertools.product([-100,100],repeat=k):
                v=z.copy();v[list(s)]=alt
                p=self.new(2);p.commit(x[:2],w[:2],1.)
                p.close(v[:2]);p.commit(x[2:],w[2:],2.5);q=p.close(v[2:])
                self.assertLessEqual(q.lower,f[0]-f[1]+1e-12)

    def test_aggregate_bias_cancellation(self):
       p=self.new(0);p.commit([[1,0]],[1],.5);p.close([.6])
       p.commit([[0,1]],[-1],.5);q=p.close([-.12])
       self.assertAlmostEqual(q.lower,.72);self.assertEqual(q.bias,0.)

    def test_boundary_and_no_evidence(self):
       q=self.new(sigma=.2).bound()
       self.assertEqual(q.lower,-math.inf)
       self.assertAlmostEqual(mixture_boundary(2.,1.,.1)**2,3*math.log(300.))
       
if __name__=="__main__":unittest.main()
