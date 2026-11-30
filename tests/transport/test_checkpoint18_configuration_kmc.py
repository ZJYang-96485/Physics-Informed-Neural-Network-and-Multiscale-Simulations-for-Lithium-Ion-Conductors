"""Interacting synthetic equilibrium and collective transport checks."""
import unittest
import numpy as np
from src.transport.checkpoint18_configuration_kmc import SyntheticPairKRA
from src.transport.checkpoint18_kmc import cubic_exclusion_network, simulate, block_displacements
from src.transport.checkpoint18_markov_validation import exact_exclusion_diffusion
from src.transport.checkpoint18_tst import KB_EV


def interacting_ring(M=6):
    network = cubic_exclusion_network((M, 1, 1))
    pair = np.zeros((M, M))
    for i in range(M):
        pair[i, (i+1)%M] = pair[(i+1)%M, i] = .012
    model = SyntheticPairKRA(network, np.arange(M)%3*.009, pair, .08, 20., 350.)
    return network, model


class ConfigurationRates(unittest.TestCase):
    def test_energy_difference_and_detailed_balance_for_every_configuration(self):
        network, model = interacting_ring()
        lookup = {edge:i for i, edge in enumerate(network.edges)}
        states, weights = model.canonical_states(3)
        for occupancy in states:
            rates = model.rates(occupancy, network)
            for index in np.flatnonzero(rates):
                edge = network.edges[index]
                after = occupancy.copy(); after[edge.target], after[edge.source] = after[edge.source], -1
                delta = model.energy_eV(after)-model.energy_eV(occupancy)
                self.assertAlmostEqual(delta, model.delta_energy_eV(occupancy, index), places=14)
                reverse = model.rates(after, network)[lookup[edge.reverse()]]
                self.assertAlmostEqual(np.log(rates[index]/reverse), -delta/(KB_EV*model.temperature_K), places=13)
        result = exact_exclusion_diffusion(network, 3, configuration_model=model)
        self.assertLess(result['detailed_balance_residual_s'], 1e-14)
        self.assertLess(result['corrector_residual_m_s'], 1e-23)
        self.assertGreater(result['D_tensor_m2_s'][0,0], 0.)
        self.assertEqual(result['configuration_states'], 20)

    def test_uniform_model_recovers_static_process(self):
        net = cubic_exclusion_network((4,1,1))
        T = 300.; KRA = .06; prefactor = 3.
        net.rates_s[:] = prefactor*np.exp(-KRA/(KB_EV*T))
        model = SyntheticPairKRA(net, np.zeros(4), np.zeros((4,4)), KRA, prefactor, T)
        occupancy = np.array([0,1,2,-1]); times = np.linspace(0,100,101)
        first = simulate(net, occupancy, times, seed=404)
        second = simulate(net, occupancy, times, seed=404, configuration_model=model)
        np.testing.assert_allclose(first['unwrapped_m'], second['unwrapped_m'], atol=1e-25, rtol=0)
        np.testing.assert_allclose(first['site_residence_fraction'], second['site_residence_fraction'], atol=1e-14, rtol=0)
        expected = exact_exclusion_diffusion(net,3)['D_tensor_m2_s']
        observed = exact_exclusion_diffusion(net,3,configuration_model=model)['D_tensor_m2_s']
        np.testing.assert_allclose(observed,expected,atol=1e-35,rtol=1e-13)

    def test_state_dependent_time_weighted_occupancy_and_diffusion(self):
        net, model = interacting_ring()
        states, weights = model.canonical_states(3)
        expected_occupation = weights@(states >= 0)
        exact = exact_exclusion_diffusion(net,3,configuration_model=model)['D_tensor_m2_s'][0,0]
        residence, tensors = [], []
        for seed in range(12):
            occupancy = model.equilibrium_occupancy(3,np.random.default_rng(8000+seed))
            run = simulate(net,occupancy,np.linspace(0,2000,201),seed=9000+seed,configuration_model=model)
            residence.append(run['site_residence_fraction'])
            tensors.append(block_displacements(run,20)['D_charge_tensor_m2_s'][0,0])
            self.assertEqual(sum(run['final_occupancy'] >= 0),3)
        # These are finite-run Monte Carlo checks with conservative bounds, in
        # addition to the exact, deterministic detailed-balance checks above.
        np.testing.assert_allclose(np.mean(residence,axis=0),expected_occupation,atol=.018,rtol=0)
        self.assertLess(abs(np.mean(tensors)/exact-1),.25)

    def test_invalid_saddle_and_unphysical_rate_provider_rejected(self):
        net, model = interacting_ring()
        model.edge_KRA_eV[:] = 0
        with self.assertRaisesRegex(ValueError,'below an endpoint'):
            model.rates(np.array([0,1,2,-1,-1,-1]),net)
        net = cubic_exclusion_network((4,1,1)); net.provenance='Li2MnSiO4 assumed rates'
        with self.assertRaisesRegex(ValueError,'synthetic'):
            SyntheticPairKRA(net,np.zeros(4),np.zeros((4,4)),.1,1.,300.)
        net = cubic_exclusion_network((4,1,1))
        class Invalid:
            provenance='synthetic invalid provider'
            def rates(self,occupancy,network):return np.ones(len(network.edges))
        with self.assertRaisesRegex(ValueError,'ineligible'):
            simulate(net,np.array([0,1,2,-1]),[0,1],configuration_model=Invalid())


if __name__=='__main__':unittest.main()
