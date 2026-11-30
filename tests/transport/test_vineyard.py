import unittest,numpy as np
from src.transport.transition_state_theory import vineyard_prefactor,frequency_hz
class TestVineyard(unittest.TestCase):
    def test_hz(self): self.assertAlmostEqual(vineyard_prefactor([2,3],[-1,4],'Hz'),1.5)
    def test_angular(self): self.assertAlmostEqual(vineyard_prefactor(np.array([2,3])*2*np.pi,np.array([-1,4])*2*np.pi,'rad/s'),1.5)
    def test_units(self): self.assertEqual(frequency_hz([1],'THz')[0],1e12)
    def test_imaginary(self):
        with self.assertRaises(ValueError): vineyard_prefactor([2,3],[1,4])
    def test_zero_modes(self): self.assertAlmostEqual(vineyard_prefactor([0,2,3],[0,-1,4],'Hz'),1.5)
