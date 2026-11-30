import unittest
import numpy as np
from scipy.constants import Boltzmann,elementary_charge
from src.transport.checkpoint18_transport_ontology import (
    ConversionEvidence as E,charge_diffusion_to_mobility,scalarize_full_space,
    chemical_to_charge,tracer_to_charge,ionic_conductivity_to_mobility,
    ideal_lattice_gas_thermodynamic_factor)


class TransportOntology(unittest.TestCase):
    def evidence(self,**kwargs):
        return E(True,True,True,True,True,'synthetic independently specified evidence',**kwargs)

    def test_m2_to_cm2_and_full_space_scalarization(self):
        D=np.diag([1e-12,2e-12,0.]);T=300.
        mu=charge_diffusion_to_mobility(D,T)
        self.assertAlmostEqual(mu[0,0]/(elementary_charge/(Boltzmann*T)*1e-8),1.)
        scalar=scalarize_full_space(mu)
        self.assertAlmostEqual(scalar['mobility_cm2_Vs'],(mu[0,0]+mu[1,1])/3)
        self.assertIsNone(scalarize_full_space(np.zeros((3,3)))['log10_mobility_cm2_Vs'])

    def test_missing_factors_never_become_conversions(self):
        with self.assertRaises(ValueError):chemical_to_charge(1e-12,self.evidence())
        with self.assertRaises(ValueError):tracer_to_charge(1e-12,self.evidence())
        with self.assertRaises(ValueError):chemical_to_charge(1e-12,self.evidence(thermodynamic_factor=2.,thermodynamic_factor_definition='specified'))
        valid=self.evidence(thermodynamic_factor=2.,thermodynamic_factor_definition='c/(kBT) dmu/dc under explicitly verified single-species relation',electronic_ambipolar_conditions_verified=True)
        self.assertEqual(chemical_to_charge(2e-12,valid),1e-12)

    def test_correlated_haven_conversion_not_unity_assumption(self):
        self.assertAlmostEqual(tracer_to_charge(1e-12,self.evidence(haven_ratio=.25))/1e-12,4.)
        # A positive Haven ratio is not arbitrarily clipped to one.
        self.assertAlmostEqual(tracer_to_charge(1e-12,self.evidence(haven_ratio=2.))/1e-12,.5)

    def test_ideal_lattice_gas_chemical_and_charge_are_distinct(self):
        for x in [.1,.5,.9]:
            D_charge=1e-12*(1-x)
            self.assertAlmostEqual(D_charge*ideal_lattice_gas_thermodynamic_factor(x)/1e-12,1.)

    def test_invalid_tensors_are_not_silently_projected(self):
        for D in [np.diag([1e-20,1e-20,-1e-22]),np.array([[1e-20,1e-21,0],[0,1e-20,0],[0,0,0]])]:
            with self.assertRaises(ValueError):charge_diffusion_to_mobility(D,300.)
        with self.assertRaises(ValueError):ionic_conductivity_to_mobility(1e-8,float('nan'),self.evidence())


if __name__=='__main__':unittest.main()
