import unittest
from dataclasses import replace
import numpy as np
from src.transport.checkpoint18_geometry import PeriodicEdge
from src.transport.checkpoint18_tst import HarmonicSpectrum
from src.transport.checkpoint18_harmonic_network import (
    HarmonicNode,CommonSaddle,harmonic_configuration_rates,one_vacancy_ion_exchange_network)
from src.transport.checkpoint18_periodic_corrector import reversible_periodic_diffusion
from src.transport.checkpoint18_markov_validation import exact_exclusion_diffusion


class HarmonicNetworkAssembly(unittest.TestCase):
    def records(self):
        exclusions=((0,'translation_x'),(1,'translation_y'),(2,'translation_z'))
        def modes(a):return HarmonicSpectrum(tuple([0,0,0]+a),'THz','same synthetic two-atom mode space',True,exclusions)
        forward=[PeriodicEdge(0,1,(0,0,0)),PeriodicEdge(1,2,(0,0,0)),PeriodicEdge(2,0,(1,0,0))]
        edges=tuple(forward+[e.reverse() for e in forward])
        nodes={i:HarmonicNode(E,modes(f),'synthetic-one-cohort','synthetic state'+str(i))
               for i,(E,f) in enumerate([(0.,[2,3,4]),(.02,[1,2.5,4.5]),(-.01,[3,3.5,5])])}
        saddles={e.canonical_undirected():CommonSaddle(.2+.03*i,modes([-1,2.5+i,3.5]),
            'synthetic-one-cohort','synthetic saddle'+str(i)) for i,e in enumerate(forward)}
        return edges,nodes,saddles

    def test_classical_and_quantum_cycles_use_one_consistent_state_free_energy(self):
        edges,nodes,saddles=self.records()
        for approximation in ['classical','quantum_harmonic']:
            result=harmonic_configuration_rates(3,edges,nodes,saddles,300.,approximation,'synthetic ring')
            self.assertTrue(result['global_balance_audit']['matches_provided_node_free_energies'])
            self.assertLess(result['global_balance_audit']['maximum_cycle_log_affinity'],1e-10)
            self.assertFalse(result['material_acceptance_established_by_assembly'])
            self.assertFalse(result['extra_orbit_multiplicity_applied'])

    def test_vacancy_to_ion_direction_and_normalization_agree_with_independent_configuration_solver(self):
        edges,nodes,saddles=self.records();f=np.array([[0,0,0],[1/3,0,0],[2/3,0,0]]);A=np.diag([3.,9.,8.])
        result=harmonic_configuration_rates(3,edges,nodes,saddles,400.,provenance='synthetic unequal harmonic states')
        ion=one_vacancy_ion_exchange_network(f,A,result,modeled_ion_count=2,full_physical_site_quotient_verified=True)
        vacancy=reversible_periodic_diffusion(f,A,edges,result['rates_s'],'synthetic vacancy')
        exact=exact_exclusion_diffusion(ion,2,site_energies_eV=-result['node_G_relative_eV'],temperature_K=400.)
        np.testing.assert_allclose(vacancy['D_tensor_m2_s']/2,exact['D_tensor_m2_s'],rtol=1e-10,atol=1e-25)

    def test_energy_reference_shift_leaves_rates_and_state_free_energy_differences_invariant(self):
        edges,nodes,saddles=self.records()
        a=harmonic_configuration_rates(3,edges,nodes,saddles,400.,provenance='synthetic original')
        shift=-843.
        b=harmonic_configuration_rates(3,edges,{i:replace(n,electronic_energy_eV=n.electronic_energy_eV+shift) for i,n in nodes.items()},
            {e:replace(s,electronic_energy_eV=s.electronic_energy_eV+shift) for e,s in saddles.items()},400.,provenance='synthetic shifted')
        np.testing.assert_allclose(a['log_rates_s'],b['log_rates_s'],rtol=0,atol=3e-12)
        np.testing.assert_allclose(a['node_G_relative_eV'],b['node_G_relative_eV'],rtol=0,atol=1e-13)

    def test_missing_saddle_reverse_protocol_or_mode_space_never_filled(self):
        edges,nodes,saddles=self.records()
        bad_saddles=dict(saddles);bad_saddles.pop(next(iter(bad_saddles)))
        bad_nodes=dict(nodes);bad_nodes[1]=replace(nodes[1],protocol_id='different protocol')
        bad_mode=dict(nodes);bad_mode[1]=replace(nodes[1],spectrum=replace(nodes[1].spectrum,mode_space_id='different atoms'))
        for e,n,s in [(edges,nodes,bad_saddles),(edges[:-1],nodes,saddles),(edges,bad_nodes,saddles),(edges,bad_mode,saddles)]:
            with self.assertRaises(ValueError):harmonic_configuration_rates(3,e,n,s,300.,provenance='synthetic invalid input')

    def test_common_saddle_below_endpoint_and_reduced_occupancy_mapping_rejected(self):
        edges,nodes,saddles=self.records();invalid=dict(saddles);key=next(iter(invalid));invalid[key]=replace(invalid[key],electronic_energy_eV=-.1)
        with self.assertRaises(ValueError):harmonic_configuration_rates(3,edges,nodes,invalid,300.,provenance='synthetic invalid saddle')
        result=harmonic_configuration_rates(3,edges,nodes,saddles,300.,provenance='synthetic valid')
        for flag,count in [(False,2),('True',2),(True,1),(True,31)]:
            with self.assertRaises(ValueError):one_vacancy_ion_exchange_network(np.zeros((3,3)),np.eye(3),result,
                modeled_ion_count=count,full_physical_site_quotient_verified=flag)


if __name__=='__main__':unittest.main()
