import unittest,pandas as pd
from src.transport.feature_engineering import assert_features_safe
from src.transport.dft_provenance import validate_protocol_cohort,target_gate
class TestLeakage(unittest.TestCase):
    def test_reject_energy(self):
        for f in ['neb_barrier','prefactor','kmc_rate','source_id','D_charge']:
            with self.assertRaises(ValueError): assert_features_safe([f])
    def test_protocol_consistency(self):
        with self.assertRaises(ValueError): validate_protocol_cohort(pd.DataFrame({'protocol_id':['PBE','PBE+U'],'fidelity':['DFT','DFT']}))
    def test_empty_gate(self): self.assertFalse(target_gate(pd.DataFrame())[0])
