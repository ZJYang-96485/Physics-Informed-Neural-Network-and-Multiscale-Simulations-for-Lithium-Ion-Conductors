import unittest,numpy as np
from src.transport.detailed_balance import *
from src.transport.transition_state_theory import rate,KB_EV
class TestBalance(unittest.TestCase):
    def test_kra(self): self.assertAlmostEqual(kra_from_energies(0,.2,.5),.4)
    def test_balance(self):
        a,b=barriers_from_kra(.4,.2); assert_detailed_balance(rate(a,300,1e12),rate(b,300,1e12),.2,300)
    def test_equilibrium_two_site(self):
        a,b=barriers_from_kra(.1,.01); k1,k2=rate(a,300,1e12),rate(b,300,1e12)
        p1=k2/(k1+k2); p2=k1/(k1+k2)
        self.assertAlmostEqual(p2/p1,np.exp(-.01/(KB_EV*300)))
        self.assertAlmostEqual(p1*k1,p2*k2,places=5)
