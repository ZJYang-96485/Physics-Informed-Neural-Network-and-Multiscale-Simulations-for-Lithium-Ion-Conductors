import unittest
import numpy as np
from scipy.linalg import expm
from src.transport.checkpoint18_kmc import cubic_exclusion_network,ExplicitNetwork
from src.transport.checkpoint18_reversible_moments import reversible_finite_time
from src.transport.checkpoint18_periodic_corrector import reversible_periodic_diffusion


class ReversibleMoments(unittest.TestCase):
    def network(self):
        base=cubic_exclusion_network((3,1,1));source,target,_=base.arrays()
        energy=np.array([-2.,0.,0.]);rates=base.rates_s*np.exp(-(energy[target]-energy[source])/2)
        pi=np.exp(-energy);pi/=pi.sum()
        network=ExplicitNetwork(base.fractional_sites,base.cell_A,base.edges,rates,'UNIT_TEST_ONLY').validate()
        return network,pi

    def test_nonuniform_stationary_moment_matches_independent_ODE_exponential(self):
        network,pi=self.network();source,target,d=network.arrays();M=len(pi)
        Q=np.zeros((M,M));J=np.zeros((M,M));c=np.zeros(M)
        for i,j,k,jump in zip(source,target,network.rates_s,d[:,0]):
            Q[i,j]+=k;Q[i,i]-=k;J[i,j]+=k*jump;c[i]+=k*jump**2
        b=J@np.ones(M);A=np.zeros((2*M+1,2*M+1))
        A[:M,:M]=Q;A[:M,M:2*M]=2*J;A[:M,-1]=c
        A[M:2*M,M:2*M]=Q;A[M:2*M,-1]=b
        times=[.01,.1,1.,10.,100.];actual=reversible_finite_time(network,pi,times)
        for t,D in zip(times,actual['finite_time_D_tensors_m2_s']):
            expected=pi@(expm(A*t)[:M,-1])/(2*t)
            self.assertAlmostEqual(D[0,0]/expected,1.,places=9)

    def test_asymptote_matches_independent_periodic_corrector(self):
        network,pi=self.network();result=reversible_finite_time(network,pi,[1e-9,1e9])
        exact=reversible_periodic_diffusion(network.fractional_sites,network.cell_A,network.edges,network.rates_s,'UNIT_TEST_ONLY')
        np.testing.assert_allclose(result['asymptotic_D_tensor_m2_s'],exact['D_tensor_m2_s'],rtol=1e-10,atol=1e-32)
        np.testing.assert_allclose(result['finite_time_D_tensors_m2_s'][0],result['uncorrelated_jump_D_tensor_m2_s'],rtol=1e-8,atol=1e-32)
        np.testing.assert_allclose(result['finite_time_D_tensors_m2_s'][-1],result['asymptotic_D_tensor_m2_s'],rtol=1e-8,atol=1e-32)

    def test_all_ion_normalization_is_explicit(self):
        network,pi=self.network();one=reversible_finite_time(network,pi,[1.,10.])
        normalized=reversible_finite_time(network,pi,[1.,10.],normalization_count=2)
        np.testing.assert_allclose(normalized['finite_time_D_tensors_m2_s'],one['finite_time_D_tensors_m2_s']/2,rtol=1e-12,atol=0)

    def test_wrong_equilibrium_distribution_rejected(self):
        network,pi=self.network()
        with self.assertRaises(ValueError):reversible_finite_time(network,np.ones(3)/3,[1.])


if __name__=='__main__':unittest.main()
