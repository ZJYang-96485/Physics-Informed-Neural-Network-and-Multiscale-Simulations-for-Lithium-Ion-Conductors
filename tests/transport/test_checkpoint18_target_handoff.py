"""Synthetic unit fixtures only. Nothing is saved as a material target."""
import copy,hashlib,tempfile,unittest
from pathlib import Path
import numpy as np
import pandas as pd
from src.transport.checkpoint18_target_contract import (GATES,EVIDENCE_ROLES,CARRIER_BASIS,IDENTITY_FIELDS,
    validate_physical_target,prepare_numeric_handoff,true_flag)
from src.transport.checkpoint18_transport_ontology import charge_diffusion_to_mobility,scalarize_full_space


class TargetHandoff(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        path=self.root/'UNIT_TEST_ONLY.txt';path.write_text('SYNTHETIC CONTRACT TEST; NOT PHYSICAL EVIDENCE')
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        self.row=dict(observation_id='UNIT_TEST_PHASE_T300',material_id='UNIT_TEST_MATERIAL',
            phase_identity='UNIT_TEST_PHASE',formula='Li3 P O4',mobile_ion='Li',protocol_id='UNIT_TEST_PROTOCOL',
            structural_family='UNIT_TEST_FAMILY',f_temperature_K=300.,f_vacancy_fraction=.25,
            target_physics_model_id='UNIT_TEST_FULL_CLASSICAL_MODEL',target_harmonic_approximation='classical',
            configuration_or_ensemble_id='UNIT_TEST_ONE_VACANCY_CONFIGURATION',
            atom_count=8,f_mobile_atom_fraction=3/8,primary_cathode_population_eligible=True,target_valid=True)
        tensor=np.diag([1e-14,2e-14,0.])
        log_mu=scalarize_full_space(charge_diffusion_to_mobility(tensor,300.))['log10_mobility_cm2_Vs']
        self.record={k:self.row[k] for k in IDENTITY_FIELDS}
        self.record.update({k:True for k in GATES})
        self.record.update(fidelity='DFT',synthetic_only=False,carrier_basis=CARRIER_BASIS,
            charge_number=1,modeled_mobile_ion_count=3,temperature_K=300.,vacancy_fraction=.25,
            D_charge_tensor_m2_s=tensor.tolist(),target_log10_mobility_cm2_Vs=log_mu,
            evidence_artifacts=[dict(relative_path=path.name,sha256=digest,role=role) for role in EVIDENCE_ROLES],
            statistical_uncertainty=dict(log10_lower=log_mu-.1,log10_upper=log_mu+.1,confidence_level=.95,method='UNIT_TEST_ONLY'),
            physical_systematic_limitations='UNIT_TEST_ONLY fixture, not an accepted material calculation')
        self.row['target_log10_mobility_cm2_Vs']=log_mu
        self.registry=pd.DataFrame([dict(feature_name='f_temperature_K',leakage_class='pre_target_structural_or_condition',
            target_NEB_path_or_transition_state_required=False,target_KMC_required=False)])

    def tearDown(self):self.temp.cleanup()

    def test_consistent_tensor_handoff_retains_blocked_direction(self):
        result=validate_physical_target(self.record,self.row,self.root)
        self.assertTrue(result['target_valid']);self.assertEqual(result['target_mu_tensor_cm2_Vs'][2][2],0.)
        self.assertAlmostEqual(result['target_log10_mobility_cm2_Vs'],self.row['target_log10_mobility_cm2_Vs'])

    def test_every_physical_gate_rejects_string_false_or_missing(self):
        for name in GATES:
            for value in [False,'False','True',1,np.nan,None]:
                record=copy.deepcopy(self.record);record[name]=value
                with self.subTest(name=name,value=value),self.assertRaises(ValueError):validate_physical_target(record,self.row,self.root)
        self.assertFalse(true_flag('True'));self.assertTrue(true_flag(np.bool_(True)))

    def test_synthetic_results_and_fidelity_mixing_rejected(self):
        for key,value in [('synthetic_only',True),('synthetic_only','False'),('fidelity','UMA'),('carrier_basis','vacancy current')]:
            record=copy.deepcopy(self.record);record[key]=value
            with self.subTest(key=key,value=value),self.assertRaises(ValueError):validate_physical_target(record,self.row,self.root)

    def test_temperature_soc_and_carrier_count_must_match(self):
        for key,value in [('temperature_K',400.),('vacancy_fraction',.125),('modeled_mobile_ion_count',4)]:
            record=copy.deepcopy(self.record);record[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):validate_physical_target(record,self.row,self.root)

    def test_artifact_missing_changed_or_incomplete_rejected(self):
        record=copy.deepcopy(self.record);record['evidence_artifacts']=record['evidence_artifacts'][:-1]
        with self.assertRaises(ValueError):validate_physical_target(record,self.row,self.root)
        (self.root/'UNIT_TEST_ONLY.txt').write_text('CHANGED')
        with self.assertRaises(ValueError):validate_physical_target(self.record,self.row,self.root)

    def test_wrong_units_negative_tensor_and_zero_log_rejected(self):
        for tensor in [np.eye(3)*1e-10,np.diag([-1e-14,1e-14,1e-14]),np.zeros((3,3))]:
            record=copy.deepcopy(self.record);record['D_charge_tensor_m2_s']=tensor.tolist()
            with self.assertRaises(ValueError):validate_physical_target(record,self.row,self.root)

    def test_uncertainty_is_not_inferred_from_barrier_or_clock(self):
        for uncertainty in [{},dict(log10_lower=-5,log10_upper=-6,confidence_level=.95,method='x')]:
            record=copy.deepcopy(self.record);record['statistical_uncertainty']=uncertainty
            with self.assertRaises(ValueError):validate_physical_target(record,self.row,self.root)

    def test_actual_missing_target_table_stays_blocked(self):
        root=Path(__file__).resolve().parents[2]
        frame=pd.read_csv(root/'results/ml/checkpoint18_dft_mobility_feature_dataset.csv')
        registry=pd.read_csv(root/'results/ml/checkpoint18_mobility_feature_registry.csv')
        with self.assertRaisesRegex(ValueError,'Non-cathode|missing|invalid'):
            prepare_numeric_handoff(frame,['f_temperature_K'],registry,{},root)
        primary=frame[frame.primary_cathode_population_eligible]
        self.assertEqual(len(primary),3)
        with self.assertRaisesRegex(ValueError,'missing|invalid'):
            prepare_numeric_handoff(primary,['f_temperature_K'],registry,{},root)

    def test_conditions_do_not_increase_independent_family_count(self):
        rows=[];records={}
        for i in range(12):
            row=copy.deepcopy(self.row);row['observation_id']='UNIT_TEST_'+str(i)
            record=copy.deepcopy(self.record);record['observation_id']=row['observation_id']
            rows.append(row);records[row['observation_id']]=record
        with self.assertRaisesRegex(ValueError,'fewer_than_10'):
            prepare_numeric_handoff(pd.DataFrame(rows),['f_temperature_K'],self.registry,records,self.root)
        for i,row in enumerate(rows):
            row['structural_family']='UNIT_TEST_FAMILY_'+str(i)
            records[row['observation_id']]['structural_family']=row['structural_family']
        result=prepare_numeric_handoff(pd.DataFrame(rows),['f_temperature_K'],self.registry,records,self.root)
        self.assertEqual(result['X'].shape,(12,1));self.assertEqual(result['models_fitted'],0)
        self.assertEqual(result['gate'],'exploratory_fixed_configuration_only')
        self.assertEqual(result['target_harmonic_approximation'],'classical')

    def test_harmonic_target_models_are_not_silently_mixed(self):
        for field,value in [('target_physics_model_id','UNSELECTED'),('target_harmonic_approximation','arbitrary_effective_prefactor'),
                            ('configuration_or_ensemble_id','PLANNED_ONE_VACANCY')]:
            row=copy.deepcopy(self.row);record=copy.deepcopy(self.record);row[field]=value;record[field]=value
            with self.assertRaises(ValueError):validate_physical_target(record,row,self.root)
        rows=[copy.deepcopy(self.row),copy.deepcopy(self.row)]
        rows[1]['observation_id']='UNIT_TEST_QUANTUM'
        rows[1]['target_harmonic_approximation']='quantum_harmonic'
        with self.assertRaisesRegex(ValueError,'target physics cohort'):
            prepare_numeric_handoff(pd.DataFrame(rows),['f_temperature_K'],self.registry,{},self.root)


if __name__=='__main__':unittest.main()
