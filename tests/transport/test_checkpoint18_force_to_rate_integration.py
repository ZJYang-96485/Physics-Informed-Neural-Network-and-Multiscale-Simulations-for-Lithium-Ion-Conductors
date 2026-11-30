"""Complete numerical toy chain; no material force/phonon/rate record is saved."""
import unittest
import numpy as np
from src.transport.checkpoint18_force_constants import central_cartesian_hessian
from src.transport.checkpoint18_tst import HarmonicSpectrum,mass_weighted_modes,translation_subspace_overlap
from src.transport.checkpoint18_harmonic_network import HarmonicNode,CommonSaddle,harmonic_configuration_rates,one_vacancy_ion_exchange_network
from src.transport.checkpoint18_geometry import PeriodicEdge
from src.transport.checkpoint18_periodic_corrector import reversible_periodic_diffusion
from src.transport.checkpoint18_markov_validation import exact_exclusion_diffusion
from tests.transport.test_checkpoint18_force_constants import synthetic_records


class ForceToRateIntegration(unittest.TestCase):
    def test_full_synthetic_force_to_modes_to_rates_to_collective_diffusion_chain(self):
        def spectrum(curvature):
            K=np.diag(curvature);H=np.block([[K,-K],[-K,K]])
            force=central_cartesian_hessian(2,synthetic_records(H),.01,
                force_noise_and_antisymmetry_review_accepted=True)
            frequency,vectors=mass_weighted_modes(force['symmetric_Hessian_eV_A2'],[7.,7.])
            translations=np.flatnonzero(translation_subspace_overlap(vectors,[7.,7.])>.99)
            self.assertEqual(len(translations),3)
            excluded=tuple((int(index),'verified translation subspace vector'+str(i)) for i,index in enumerate(translations))
            return HarmonicSpectrum(tuple(frequency),'Hz','synthetic same twoLi7 full cell and no constraints',True,excluded)
        node_spectra=[spectrum(k) for k in [[2.,3.,5.],[1.8,3.5,4.5],[2.2,2.8,5.2]]]
        saddle_spectrum=spectrum([-2.,3.3,5.1])
        nodes={i:HarmonicNode(.01*i,s,'synthetic coherent local quadratics','analytic synthetic force records') for i,s in enumerate(node_spectra)}
        forward=[PeriodicEdge(0,1,(0,0,0)),PeriodicEdge(1,2,(0,0,0)),PeriodicEdge(2,0,(1,0,0))]
        edges=tuple(forward+[e.reverse() for e in forward])
        saddles={e.canonical_undirected():CommonSaddle(.2+.01*i,saddle_spectrum,
            'synthetic coherent local quadratics','hypothetical common saddle local expansion') for i,e in enumerate(forward)}
        f=np.array([[0,0,0],[1/3,0,0],[2/3,0,0]]);cell=np.diag([3.,8.,9.])
        for approximation in ['classical','quantum_harmonic']:
            assembled=harmonic_configuration_rates(3,edges,nodes,saddles,300.,approximation,'synthetic full numerical chain')
            self.assertTrue(assembled['global_balance_audit']['matches_provided_node_free_energies'])
            ion=one_vacancy_ion_exchange_network(f,cell,assembled,modeled_ion_count=2,full_physical_site_quotient_verified=True)
            vacancy=reversible_periodic_diffusion(f,cell,edges,assembled['rates_s'],'synthetic vacancy current')
            configuration=exact_exclusion_diffusion(ion,2,site_energies_eV=-assembled['node_G_relative_eV'],temperature_K=300.)
            np.testing.assert_allclose(vacancy['D_tensor_m2_s']/2,configuration['D_tensor_m2_s'],rtol=1e-10,atol=1e-25)
            self.assertFalse(assembled['material_acceptance_established_by_assembly'])


if __name__=='__main__':unittest.main()
