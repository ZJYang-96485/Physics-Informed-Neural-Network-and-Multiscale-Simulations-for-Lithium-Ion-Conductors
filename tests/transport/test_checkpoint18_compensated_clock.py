import math,unittest
from unittest.mock import patch
import numpy as np
from src.transport.checkpoint18_kmc import simulate as original_simulate,cubic_exclusion_network,canonical_occupancy
from src.transport.checkpoint18_kmc_clock_v2 import simulate,compensated_clock_add,compare_clock_to_float


class AlternatingRNG:
    def __init__(self):self.calls=0
    def random(self):
        self.calls+=1
        return math.exp(-1) if self.calls%2 else .1


class FirstRareEvent:
    provenance='synthetic clock stress provider; not a physical material'
    def __init__(self):self.calls=0
    def rates(self,occupancy,network):
        self.calls+=1;s,t,_=network.arrays();allowed=np.flatnonzero((occupancy[s]>=0)&(occupancy[t]==-1))
        result=np.zeros(len(s));result[allowed[0]]=1e-20 if self.calls==1 else 1.
        return result


class CompensatedPhysicalClock(unittest.TestCase):
    def test_sub_ULP_positive_time_is_retained(self):
        high,low=compensated_clock_add(1e16,0.,1.)
        self.assertEqual(high,1e16);self.assertEqual(low,1.)
        self.assertEqual(compare_clock_to_float(high,low,1e16),1)
        high,low=compensated_clock_add(high,low,1.)
        self.assertEqual(high,1e16+2);self.assertEqual(low,0.)

    def test_clock_stress_fails_explicitly_in_v1_and_completes_without_dropping_events_in_v2(self):
        network=cubic_exclusion_network((3,1,1));occupancy=np.array([0,1,-1]);horizon=np.nextafter(1e20,np.inf)
        with patch('numpy.random.default_rng',return_value=AlternatingRNG()):
            with self.assertRaises(FloatingPointError):original_simulate(network,occupancy,[0,horizon],configuration_model=FirstRareEvent())
        with patch('numpy.random.default_rng',return_value=AlternatingRNG()):
            result=simulate(network,occupancy,[0,horizon],configuration_model=FirstRareEvent(),max_events=30000)
        self.assertGreater(result['events'],10000)
        self.assertGreater(result['sub_binary64_ULP_waits_preserved'],10000)
        self.assertEqual(result['terminal_clock_high_s'],horizon)
        self.assertEqual(result['terminal_clock_low_s'],0.)
        self.assertEqual(sorted(result['final_occupancy']),[-1,0,1])

    def test_safe_range_has_identical_random_events_and_displacements(self):
        for shape,N,T in [((8,1,1),7,1000.),((3,3,3),15,100.)]:
            network=cubic_exclusion_network(shape,(1.,2.,4.));occupancy=canonical_occupancy(len(network.fractional_sites),N,np.random.default_rng(88))
            grid=np.linspace(0,T,101)
            old=original_simulate(network,occupancy,grid,seed=99);new=simulate(network,occupancy,grid,seed=99)
            self.assertEqual(old['events'],new['events'])
            np.testing.assert_array_equal(old['unwrapped_m'],new['unwrapped_m'])
            np.testing.assert_array_equal(old['final_occupancy'],new['final_occupancy'])
            np.testing.assert_allclose(old['site_residence_fraction'],new['site_residence_fraction'],atol=1e-12,rtol=1e-12)


if __name__=='__main__':unittest.main()
