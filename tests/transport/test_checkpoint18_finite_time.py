import unittest
import numpy as np
from scipy.linalg import expm
from src.transport.checkpoint18_finite_time import single_vacancy_finite_time


class FiniteTimeMoments(unittest.TestCase):
    def test_three_site_ring_matches_closed_form_and_independent_moment_ODE(self):
        times=np.array([.01,.2,1.,10.,100.]);result=single_vacancy_finite_time((3,1,1),(1.,1.,1.),times)
        analytic=(.25+(-np.expm1(-4*times))/(16*times))*1e-20
        np.testing.assert_allclose(result['D_tracer_finite_time_tensors_m2_s'][:,0,0],analytic,rtol=1e-12)
        # Independent backward-moment block exponential, in lattice-length units.
        Q=np.array([[-2.,2.],[2.,-2.]]);B=np.array([[0.,1.],[-1.,0.]])
        matrix=np.zeros((5,5));matrix[:2,:2]=Q;matrix[:2,2:4]=2*B;matrix[:2,4]=1
        matrix[2:4,2:4]=Q;matrix[2:4,4]=[1.,-1.]
        for i,t in enumerate(times):
            moments=expm(matrix*t)@np.array([0,0,0,0,1.])
            expected=moments[:2].mean()/(2*t)*1e-20
            self.assertAlmostEqual(expected/analytic[i],1.,places=10)

    def test_finite_time_bias_is_positive_and_decreases_to_Poisson_limit(self):
        out=single_vacancy_finite_time((4,4,4),(1.,2.,4.),[.001,1.,50.,1000.,1e8])
        values=out['D_tracer_finite_time_tensors_m2_s'];limit=out['D_tracer_asymptotic_tensor_m2_s']
        for a,b in zip(values[:-1],values[1:]):self.assertGreaterEqual(np.linalg.eigvalsh(a-b).min(),-1e-32)
        np.testing.assert_allclose(values[-1],limit,rtol=1e-7,atol=1e-32)
        np.testing.assert_allclose(values[0],out['D_tracer_uncorrelated_tensor_m2_s'],rtol=.01,atol=1e-32)


if __name__=='__main__':unittest.main()
