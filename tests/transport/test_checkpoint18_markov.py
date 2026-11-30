"""Independent analytical/configuration-space tests of collective correlations."""
import unittest
import numpy as np
from src.transport.checkpoint18_kmc import cubic_exclusion_network, exact_canonical_charge_diagonal
from src.transport.checkpoint18_markov_validation import exact_exclusion_diffusion
from src.transport.checkpoint18_tst import KB_EV


class ExactTransport(unittest.TestCase):
    def test_canonical_charge_correction_at_finite_density(self):
        for shape, N in [((4,1,1),1),((4,1,1),2),((4,1,1),3),((3,3,1),4)]:
            with self.subTest(shape=shape,N=N):
                net=cubic_exclusion_network(shape,(1.,2.,3.))
                result=exact_exclusion_diffusion(net,N)
                np.testing.assert_allclose(result['D_tensor_m2_s'],np.diag(exact_canonical_charge_diagonal(shape,N,(1.,2.,3.))),atol=1e-34,rtol=1e-12)
                self.assertLess(result['corrector_residual_m_s'],1e-23)

    def test_one_vacancy_ring_haven_is_not_one(self):
        for M in [3,4,5,8,12]:
            with self.subTest(M=M):
                net=cubic_exclusion_network((M,1,1));N=M-1
                charge=exact_exclusion_diffusion(net,N)['D_tensor_m2_s'][0,0]
                tracer=exact_exclusion_diffusion(net,N,tagged=True)['D_tensor_m2_s'][0,0]
                self.assertAlmostEqual(tracer/charge,1/N,places=12)
                self.assertAlmostEqual(charge/(1e-20/N),1.,places=12)

    def test_tensor_transforms_under_rigid_rotation(self):
        net=cubic_exclusion_network((3,3,1),(1.,4.,1.));angle=.61
        rotation=np.array([[np.cos(angle),-np.sin(angle),0],[np.sin(angle),np.cos(angle),0],[0,0,1]])
        net.cell_A=net.cell_A@rotation
        tensor=exact_exclusion_diffusion(net,2)['D_tensor_m2_s']
        diagonal=np.diag(exact_canonical_charge_diagonal((3,3,1),2,(1.,4.,1.)))
        np.testing.assert_allclose(tensor,rotation.T@diagonal@rotation,atol=1e-34,rtol=1e-12)

    def test_inhomogeneous_ring_matches_series_conductance(self):
        net=cubic_exclusion_network((4,1,1));energy=np.array([0.,.01,.03,.01]);T=300.
        for k,e in enumerate(net.edges):
            saddle=(energy[e.source]+energy[e.target])/2+.1
            net.rates_s[k]=np.exp(-(saddle-energy[e.source])/(KB_EV*T))
        p=np.exp(-energy/(KB_EV*T));p/=p.sum()
        bonds=[k for k,e in enumerate(net.edges) if (e.target-e.source)%4 == 1]
        resistance=sum(1/(p[net.edges[k].source]*net.rates_s[k]) for k in bonds)
        exact=16e-20/resistance
        result=exact_exclusion_diffusion(net,1,energy,T)
        self.assertAlmostEqual(result['D_tensor_m2_s'][0,0]/exact,1.,places=12)
        # One tagged particle is exactly the one-particle charge process.
        tagged=exact_exclusion_diffusion(net,1,energy,T,tagged=True)
        np.testing.assert_allclose(result['D_tensor_m2_s'],tagged['D_tensor_m2_s'],atol=1e-35,rtol=1e-13)

    def test_wrong_equilibrium_and_non_synthetic_input_rejected(self):
        net=cubic_exclusion_network((4,1,1));net.rates_s[0]=4.
        with self.assertRaisesRegex(ValueError,'equilibrium'):exact_exclusion_diffusion(net,2)
        net=cubic_exclusion_network((4,1,1));net.provenance='hypothetical Li2MnSiO4'
        with self.assertRaisesRegex(ValueError,'synthetic'):exact_exclusion_diffusion(net,1)
        net=cubic_exclusion_network((4,4,4))
        with self.assertRaisesRegex(ValueError,'safety'):exact_exclusion_diffusion(net,32)


if __name__=='__main__':unittest.main()
