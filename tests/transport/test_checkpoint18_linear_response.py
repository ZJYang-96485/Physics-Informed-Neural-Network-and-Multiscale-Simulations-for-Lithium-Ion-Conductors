import unittest
import numpy as np
from src.transport.checkpoint18_geometry import PeriodicEdge
from src.transport.checkpoint18_linear_response import synthetic_response_diffusion,synthetic_stationary_drift
from src.transport.checkpoint18_periodic_corrector import reversible_periodic_diffusion
from src.transport.checkpoint18_kmc import cubic_exclusion_network


class EinsteinResponse(unittest.TestCase):
    def test_one_site_quotient_matches_drift_derivative(self):
        edges=tuple(PeriodicEdge(0,0,tuple(sign if q==axis else 0 for q in range(3))) for axis in range(3) for sign in [-1,1])
        rates=np.array([1.,1.,2.,2.,4.,4.]);A=np.diag([2.,3.,4.]);f=[[0,0,0]]
        response=synthetic_response_diffusion(f,A,edges,rates,epsilon=1e-5)
        expected=np.diag([4.,18.,64.])*1e-20
        np.testing.assert_allclose(response,expected,rtol=1e-9,atol=1e-32)

    def test_inhomogeneous_multisite_tensor_and_rotation(self):
        base=cubic_exclusion_network((3,3,3),(1.,2.,4.));s,t,_=base.arrays();E=np.zeros(27);E[0]=-5.
        rates=base.rates_s*np.exp(-(E[t]-E[s])/2)
        theta=.43;U=np.array([[np.cos(theta),-np.sin(theta),0],[np.sin(theta),np.cos(theta),0],[0,0,1.]])
        A=base.cell_A@U.T
        expected=reversible_periodic_diffusion(base.fractional_sites,A,base.edges,rates,'synthetic equilibrium')['D_tensor_m2_s']
        response=synthetic_response_diffusion(base.fractional_sites,A,base.edges,rates,epsilon=1e-4)
        np.testing.assert_allclose(response,expected,rtol=1e-7,atol=1e-29)

    def test_unequal_forward_reverse_field_is_expected_driving(self):
        edges=(PeriodicEdge(0,0,(1,0,0)),PeriodicEdge(0,0,(-1,0,0)))
        out=synthetic_stationary_drift([[0,0,0]],np.eye(3),edges,[1.,1.],[1e9,0,0],'synthetic field')
        self.assertGreater(out['drift_m_s'][0],0)
        self.assertAlmostEqual(out['drift_m_s'][0]/(2e-10*np.sinh(.05)),1.,places=12)
        with self.assertRaises(ValueError):synthetic_stationary_drift([[0,0,0]],np.eye(3),edges,[1.,1.],[0,0,0],'real candidate')


if __name__=='__main__':unittest.main()
