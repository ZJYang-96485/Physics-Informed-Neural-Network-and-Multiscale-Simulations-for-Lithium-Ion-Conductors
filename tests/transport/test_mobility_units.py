import unittest,numpy as np
from scipy.constants import elementary_charge,Boltzmann
from src.transport.mobility_physics import mobility_tensor_cm2_Vs,conductivity_S_cm
from src.transport.literature_validation import conductivity_to_mobility
class TestUnits(unittest.TestCase):
    def test_einstein(self): self.assertAlmostEqual(mobility_tensor_cm2_Vs(np.eye(3)*1e-12,300)[0,0],3.8681727e-7,places=13)
    def test_conductivity(self):
        mu=2e-5; n=1e22; self.assertAlmostEqual(conductivity_to_mobility(conductivity_S_cm(mu,n),n),mu)
    def test_carvalho_table1_scale(self):
        # Carvalho2022 Table 1: alpha-AgI, 450 K, calculated 6.34e-4 cm2/Vs.
        # Unit round-trip benchmark, NOT a new independent DFT prediction.
        mu=6.34e-4; D=mu*1e-4*Boltzmann*450/elementary_charge
        self.assertAlmostEqual(mobility_tensor_cm2_Vs(np.eye(3)*D,450)[0,0],mu)
