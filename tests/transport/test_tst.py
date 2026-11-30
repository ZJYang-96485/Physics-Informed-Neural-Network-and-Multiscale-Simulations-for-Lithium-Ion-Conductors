import unittest
from src.transport.transition_state_theory import rate,free_energy_rate,KB_EV
import numpy as np
class TestTST(unittest.TestCase):
    def test_rate(self): self.assertAlmostEqual(rate(.1,300,1e12),1e12*np.exp(-.1/(KB_EV*300)),places=3)
    def test_temperature(self): self.assertGreater(rate(.4,600,1e12),rate(.4,300,1e12))
    def test_invalid(self):
        with self.assertRaises(ValueError): rate(-1,300,1e12)
    def test_free_energy(self): self.assertGreater(free_energy_rate(.3,300),0)
