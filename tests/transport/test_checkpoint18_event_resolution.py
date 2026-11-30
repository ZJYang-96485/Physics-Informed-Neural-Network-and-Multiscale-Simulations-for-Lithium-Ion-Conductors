import unittest
import numpy as np
from src.transport.checkpoint18_kmc import cubic_exclusion_network,ExplicitNetwork
from src.transport.checkpoint18_kmc_clock_v2 import simulate as clock_v2
from src.transport.checkpoint18_kmc_numeric_v3 import audit_event_selection_rates,simulate


class EventProbabilityResolution(unittest.TestCase):
    def test_positive_event_can_disappear_without_rate_underflow(self):
        audit=audit_event_selection_rates([1e20,1.,1e20])
        self.assertFalse(audit['representable']);self.assertEqual(audit['collapsed_positive_event_indices'],[1])

    def test_sub_grid_first_event_is_also_rejected(self):
        audit=audit_event_selection_rates([1.,1e20])
        self.assertEqual(audit['collapsed_positive_event_indices'],[])
        self.assertFalse(audit['representable'])

    def test_safe_static_trajectory_exactly_matches_compensated_v2(self):
        net=cubic_exclusion_network((3,3,3),(1.,2.,4.));occ=np.arange(27);occ[0]=-1;occ[1:]=np.arange(26)
        times=np.linspace(0,100,101)
        a=clock_v2(net,occ,times,seed=418);b=simulate(net,occ,times,seed=418)
        self.assertEqual(a['events'],b['events']);np.testing.assert_array_equal(a['unwrapped_m'],b['unwrapped_m'])
        np.testing.assert_array_equal(a['site_residence_fraction'],b['site_residence_fraction'])
        self.assertTrue(b['event_selection_certificate']['representable'])

    def test_unsafe_eligible_state_fails_before_time_or_events_are_returned(self):
        base=cubic_exclusion_network((3,1,1));rates=np.ones(len(base.edges));rates[0]=1e20
        rates[base.edges.index(base.edges[0].reverse())]=1e20
        # Equal forward/reverse rates retain a uniform equilibrium; even this
        # reversible process has an unresolvable slow event alongside a fast one.
        net=ExplicitNetwork(base.fractional_sites,base.cell_A,base.edges,rates,'synthetic adverse probability-resolution test')
        with self.assertRaises(FloatingPointError):simulate(net,np.array([0,-1,-1]),[0,1e-19])

    def test_absorbed_state_is_not_a_numerical_error(self):
        net=cubic_exclusion_network((3,1,1));result=simulate(net,np.arange(3),[0,10])
        self.assertTrue(result['absorbing_state_reached']);self.assertEqual(result['events'],0)
        self.assertTrue(audit_event_selection_rates([0,0])['representable'])

    def test_nonphysical_rate_arrays_rejected(self):
        for values in [[-1,1],[np.nan,1],[np.inf,1],[1+1j,1]]:
            with self.assertRaises(ValueError):audit_event_selection_rates(values)


if __name__=='__main__':unittest.main()
