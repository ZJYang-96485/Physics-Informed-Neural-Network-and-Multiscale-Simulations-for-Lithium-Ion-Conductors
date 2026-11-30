"""Physical invariants, analytical limits and invalid-input tests for CP18."""
import unittest
import numpy as np
from scipy.constants import elementary_charge, atomic_mass
from src.transport.checkpoint18_tst import (
    HarmonicSpectrum as S, vineyard_prefactor, log_vineyard_prefactor,
    log_rate, rate_from_log, KB_EV, barriers_from_kra, detailed_balance_residual,
    classical_vibrational_delta_G, check_lumped_multiplicities,
    mass_weighted_modes, translation_subspace_overlap, mode_convergence_review)
from src.transport.checkpoint18_kmc import (
    ExplicitNetwork, cubic_exclusion_network, canonical_occupancy, select_event,
    simulate, block_displacements, independent_replica_summary, exact_canonical_charge_diagonal)
from src.transport.checkpoint18_geometry import PeriodicEdge as E


class TSTIntegrity(unittest.TestCase):
    def minimum(self, frequencies=(2., 3., 4.), unit='THz', **kwargs):
        return S(frequencies, unit, 'same_atoms_masses_constraints', True, **kwargs)

    def test_hz_angular_and_wavenumber_conventions(self):
        initial, saddle = self.minimum(), self.minimum((-1., 2., 3.))
        self.assertAlmostEqual(vineyard_prefactor(initial, saddle)/1e12, 4.)
        angular_i = self.minimum(tuple(np.array([2., 3., 4.])*2*np.pi*1e12), 'rad/s')
        angular_s = self.minimum(tuple(np.array([-1., 2., 3.])*2*np.pi*1e12), 'rad/s')
        self.assertAlmostEqual(vineyard_prefactor(angular_i, angular_s)/1e12, 4.)
        # If identical numeric values are interpreted as angular instead of
        # cyclic, the prefactor must be smaller by exactly 2*pi.
        self.assertAlmostEqual(vineyard_prefactor(self.minimum((2.,3.,4.), 'rad/s'),
            self.minimum((-1.,2.,3.), 'rad/s'))*2*np.pi, 4.)

    def test_explicit_translation_modes_and_soft_modes(self):
        exclusions = ((0,'Tx'), (1,'Ty'), (2,'Tz'))
        i = self.minimum((0., 0., 0., 2., 3., 4.), excluded_modes=exclusions)
        s = self.minimum((0., 0., 0., -1., 2., 3.), excluded_modes=exclusions)
        self.assertAlmostEqual(vineyard_prefactor(i, s)/1e12, 4.)
        with self.assertRaises(ValueError):
            vineyard_prefactor(self.minimum((0.,2.,3.)), self.minimum((-1.,2.,3.)))
        with self.assertRaises(ValueError):
            vineyard_prefactor(self.minimum((1e-8,2.,3.)), self.minimum((-1.,2.,3.)), min_positive_hz=1e6)
        self.assertFalse(mode_convergence_review(i, s)['supercell_and_frequency_convergence_accepted'])

    def test_hessian_mass_weighting_and_isotopes(self):
        H = np.diag([2., 3., 4.]); f, V = mass_weighted_modes(H, [7.])
        expected = np.sqrt(np.array([2.,3.,4.])*elementary_charge/(1e-20*7*atomic_mass))/(2*np.pi)
        np.testing.assert_allclose(f, expected, rtol=1e-12)
        f_heavy, _ = mass_weighted_modes(H, [28.])
        np.testing.assert_allclose(f_heavy, f/2, rtol=1e-12)
        with self.assertRaises(ValueError):
            mass_weighted_modes([[1,2,0],[0,1,0],[0,0,1]], [7.])

    def test_acoustic_translation_subspace_identification(self):
        H = np.kron([[1.,-1.],[-1.,1.]], np.eye(3))
        f, V = mass_weighted_modes(H, [7.,16.])
        overlap = translation_subspace_overlap(V, [7.,16.])
        np.testing.assert_allclose(overlap[:3], np.ones(3), atol=1e-12)
        np.testing.assert_allclose(overlap[3:], np.zeros(3), atol=1e-12)
        self.assertLess(np.max(abs(f[:3]))/np.max(abs(f)), 2e-8)

    def test_harmonic_free_energy_balance_with_unequal_prefactors(self):
        i, j, ts = self.minimum(), self.minimum((1.5,2.5,3.5)), self.minimum((-2.,2.,3.))
        dE, T, kra = .08, 400., .4
        forward, reverse = barriers_from_kra(kra, dE)
        kf = log_rate(forward, T, log_vineyard_prefactor(i, ts))
        kr = log_rate(reverse, T, log_vineyard_prefactor(j, ts))
        dG = dE+classical_vibrational_delta_G(i,j,T)
        self.assertAlmostEqual(detailed_balance_residual(kf,kr,dG,T), 0., places=12)
        self.assertGreater(abs(detailed_balance_residual(kf,kr,dE,T)), .1)

    def test_class_degeneracy_and_edge_multiplicity(self):
        check_lumped_multiplicities(1, 2, 2, 1)
        self.assertAlmostEqual(detailed_balance_residual(np.log(2), 0., 0., 300., 1, 2), 0.)
        with self.assertRaises(ValueError):
            check_lumped_multiplicities(1,2,1,1)

    def test_invalid_spectra_and_nan(self):
        bad = [(2.,3.,float('nan')), (2.,3.,float('inf')), (-2.,3.,4.), (0.,3.,4.)]
        for values in bad:
            with self.subTest(values=values), self.assertRaises(ValueError):
                vineyard_prefactor(self.minimum(values),self.minimum((-1.,2.,3.)))
        for values in [(1.,2.,3.),(-1.,-2.,3.),(-1.,0.,3.)]:
            with self.subTest(saddle=values), self.assertRaises(ValueError):
                vineyard_prefactor(self.minimum(),self.minimum(values))
        for T in [0.,-1.,float('nan'),float('inf')]:
            with self.assertRaises(ValueError): log_rate(.5,T,np.log(1e12))
        with self.assertRaises(ValueError): barriers_from_kra(.1, .4)
        with self.assertRaises(ValueError): rate_from_log(-1000.)


class KMCIntegrity(unittest.TestCase):
    def test_categorical_events_and_exponential_physical_time(self):
        rng = np.random.default_rng(401)
        draws = np.array([select_event([0.,1.,3.],rng) for _ in range(15000)])
        self.assertFalse(np.any(draws[:,0] == 0))
        self.assertLess(abs(np.mean(draws[:,0] == 2)-.75), .015)
        self.assertLess(abs(draws[:,1].mean()-.25), .008)
        self.assertLess(abs(draws[:,1].std()/.25-1), .04)

    def test_fixed_horizon_censoring_and_absorption(self):
        network = cubic_exclusion_network((4,1,1))
        tr = simulate(network, [0,-1,-1,-1], np.linspace(0,1e-15,11), seed=4)
        self.assertEqual(tr['events'],0)
        self.assertEqual(tr['physical_horizon_s'],1e-15)
        self.assertTrue(np.all(tr['unwrapped_m'] == 0))
        full = simulate(network, [0,1,2,3], [0,1.,2.], seed=4)
        self.assertTrue(full['absorbing_state_reached'])
        self.assertTrue(np.all(full['site_residence_fraction'] == 1))

    def test_two_state_time_occupancy_and_bounded_motion(self):
        network = ExplicitNetwork(np.array([[0,0,0],[.5,0,0]]),np.eye(3)*2,
            (E(0,1,(0,0,0)),E(1,0,(0,0,0))),np.array([1.,2.]),'synthetic two-state model')
        tr = simulate(network,[0,-1],np.linspace(0,20000,101),seed=414)
        self.assertLess(abs(tr['site_residence_fraction'][1]-1/3),.012)
        self.assertLessEqual(abs(tr['unwrapped_m']).max(),1.00001e-10)
        self.assertEqual(tr['vacancy_count'],1)

    def test_periodic_unwrapping_and_ion_conservation(self):
        net = cubic_exclusion_network((5,1,1))
        tr = simulate(net,[0,1,2,3,-1],np.linspace(0,3000,301),seed=18)
        self.assertEqual(sorted(tr['final_occupancy'][tr['final_occupancy'] >= 0]),[0,1,2,3])
        self.assertEqual(sum(tr['final_occupancy'] == -1),1)
        self.assertGreater(abs(tr['unwrapped_m']).max(),5e-10)
        self.assertAlmostEqual(tr['site_residence_fraction'].sum(),4.,places=9)

    def test_single_particle_anisotropic_analytical_diffusion(self):
        rates = (1.,2.,4.); net = cubic_exclusion_network((3,3,3),rates)
        tensors=[]
        for seed in range(16):
            occ=canonical_occupancy(27,1,np.random.default_rng(seed+100))
            tr=simulate(net,occ,np.linspace(0,500,201),seed=seed)
            result=block_displacements(tr,100)
            np.testing.assert_allclose(result['D_charge_tensor_m2_s'],result['D_tracer_tensor_m2_s'],atol=0,rtol=0)
            tensors.append(result['D_charge_tensor_m2_s'])
        estimate=independent_replica_summary(tensors)
        expected=np.diag(exact_canonical_charge_diagonal((3,3,3),1,rates))
        np.testing.assert_allclose(np.diag(estimate['mean_tensor_m2_s']),np.diag(expected),rtol=.15,atol=0)

    def test_finite_density_collective_diffusion(self):
        net=cubic_exclusion_network((4,1,1)); tensors=[]
        for seed in range(20):
            occ=canonical_occupancy(4,3,np.random.default_rng(seed+200))
            tr=simulate(net,occ,np.linspace(0,4000,201),seed=seed+120)
            tensors.append(block_displacements(tr,200)['D_charge_tensor_m2_s'])
        summary=independent_replica_summary(tensors)
        exact=exact_canonical_charge_diagonal((4,1,1),3)[0]
        self.assertLess(abs(summary['mean_tensor_m2_s'][0,0]/exact-1),.1)

    def test_no_duplicate_events_or_fractional_labels(self):
        net=cubic_exclusion_network((3,1,1))
        with self.assertRaises(ValueError): simulate(net,[0.,-1.,-1.],[0,1])
        net.edges=net.edges+(net.edges[0],); net.rates_s=np.append(net.rates_s,1.)
        with self.assertRaisesRegex(ValueError,'Duplicate'): net.validate()


if __name__=='__main__':
    unittest.main()
