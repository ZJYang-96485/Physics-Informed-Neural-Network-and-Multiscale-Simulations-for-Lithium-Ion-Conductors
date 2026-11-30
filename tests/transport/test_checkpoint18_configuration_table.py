import unittest
import numpy as np
from src.transport.checkpoint18_kmc import cubic_exclusion_network
from src.transport.checkpoint18_configuration_kmc import SyntheticPairKRA
from src.transport.checkpoint18_configuration_table import EnumeratedSyntheticRates
from src.transport.checkpoint18_tst import KB_EV
from src.transport.checkpoint18_markov_validation import exact_exclusion_diffusion
from src.transport.checkpoint18_reversible_moments import reversible_finite_time


class CanonicalLookup(unittest.TestCase):
    def setUp(self):
        self.network=cubic_exclusion_network((8,1,1));M=8
        pair=np.zeros((M,M))
        for edge in self.network.edges:pair[edge.source,edge.target]=KB_EV*400
        self.model=SyntheticPairKRA(self.network,np.linspace(-.2,.2,M)*KB_EV*400,pair,
            4*KB_EV*400,np.exp(4.),400.)
        self.table=EnumeratedSyntheticRates(self.model,4)

    def test_every_state_exactly_reproduces_underlying_rates(self):
        for state in self.table.states:
            np.testing.assert_array_equal(self.table.rates(state,self.network),self.model.rates(state,self.network))
        wrong=np.full(8,-1);wrong[:3]=np.arange(3)
        with self.assertRaises(ValueError):self.table.rates(wrong,self.network)

    def test_configuration_winding_and_normalization_match_independent_solver(self):
        graph=self.table.configuration_graph()
        finite=reversible_finite_time(graph,self.table.probability,[100.],normalization_count=4)
        exact=exact_exclusion_diffusion(self.network,4,configuration_model=self.model)
        np.testing.assert_allclose(finite['asymptotic_D_tensor_m2_s'],exact['D_tensor_m2_s'],rtol=1e-9,atol=1e-32)

    def test_lookup_is_immutable_and_label_independent(self):
        state=self.table.states[0].copy();expected=self.table.rates(state,self.network)
        state[state>=0]=state[state>=0][::-1]
        np.testing.assert_array_equal(self.table.rates(state,self.network),expected)
        with self.assertRaises(ValueError):expected[0]=1.


if __name__=='__main__':unittest.main()
