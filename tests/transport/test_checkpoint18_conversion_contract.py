import unittest
from dataclasses import replace
import numpy as np
from src.transport.checkpoint18_transport_ontology import (
    ConversionEvidence,tracer_to_charge,chemical_to_charge,
    ionic_conductivity_to_mobility,rebase_equivalent_carrier_mobility,
    nonnegative_tensor)


class ConversionApprovalContract(unittest.TestCase):
    def evidence(self):
        return ConversionEvidence(True,True,True,True,True,'explicit synthetic convention evidence',
            thermodynamic_factor=2.,thermodynamic_factor_definition='synthetic Dchemical=2Dcharge',
            haven_ratio=.5,electronic_ambipolar_conditions_verified=True)

    def test_nonboolean_common_flags_never_approve_quantity_conversions(self):
        for field in ['phase_and_composition_match','SOC_match','temperature_match',
                      'quantity_definition_verified','carrier_basis_match']:
            for invalid in ['False','True',1,0,np.nan,None]:
                evidence=replace(self.evidence(),**{field:invalid})
                with self.subTest(field=field,value=invalid):
                    self.assertFalse(evidence.common())
                    for convert in [lambda:tracer_to_charge(1e-12,evidence),
                                    lambda:chemical_to_charge(1e-12,evidence),
                                    lambda:ionic_conductivity_to_mobility(1e-8,1e20,evidence)]:
                        with self.assertRaises(ValueError):convert()

    def test_ambipolar_and_shared_current_approval_must_be_boolean(self):
        for invalid in ['False','True',1,np.nan,None]:
            with self.assertRaises(ValueError):
                chemical_to_charge(1e-12,replace(self.evidence(),electronic_ambipolar_conditions_verified=invalid))
            for args in [(invalid,True),(True,invalid)]:
                with self.assertRaises(ValueError):rebase_equivalent_carrier_mobility(1e-8,1e20,2e20,*args)
        e=replace(self.evidence(),SOC_match=np.bool_(True))
        self.assertTrue(e.common());self.assertEqual(tracer_to_charge(1e-12,e),2e-12)

    def test_missing_reference_or_complex_tensor_rejected(self):
        for invalid in ['', '  ',1,None]:
            self.assertFalse(replace(self.evidence(),source_reference=invalid).common())
        for tensor in [np.eye(3,dtype=complex)*1e-12,np.eye(3)*(1e-12+1e-6j)]:
            with self.assertRaises(ValueError):nonnegative_tensor(tensor)


if __name__=='__main__':unittest.main()
