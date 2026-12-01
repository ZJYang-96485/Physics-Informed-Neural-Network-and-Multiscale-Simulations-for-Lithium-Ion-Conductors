"""Interface behavior on real, compatible records; invalid inputs never predict.

Modified payloads test rejection/applicability only and are not material data.
"""
import copy,json,unittest
from pathlib import Path
import numpy as np
import pandas as pd
from src.models.migration_barrier_predictor import predict_migration_barrier,feature_contract,_load


class PredictorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=Path(__file__).resolve().parents[2]
        cls.root=root;cls.contract=feature_contract()
        cls.row=pd.read_csv(root/'results/ml/checkpoint19_prediction_domain_reference.csv').iloc[0]
        cls.payload=dict(features={name:float(cls.row[name]) for name in cls.contract['feature_names']},
            units=cls.contract['units'],feature_schema_version=cls.contract['feature_schema_version'],
            structural_family=cls.row.connected_group,
            family_evidence='Exact frozen training source record '+cls.row.source_record_id+'; demonstration only, not validation performance.')

    def test_real_complete_record_predicts_finite_barrier(self):
        result=predict_migration_barrier(copy.deepcopy(self.payload))
        self.assertEqual(result['status'],'in_domain')
        self.assertTrue(np.isfinite(result['predicted_migration_barrier_eV']))
        self.assertEqual(result['nearest_feature_distance'],0.)
        self.assertIsNone(result['predictive_uncertainty_eV'])

    def test_missing_feature_is_not_imputed(self):
        p=copy.deepcopy(self.payload);p['features'].pop(self.contract['feature_names'][0])
        result=predict_migration_barrier(p)
        self.assertEqual(result['status'],'incomplete');self.assertIsNone(result['predicted_migration_barrier_eV'])

    def test_unit_mismatch_is_rejected(self):
        p=copy.deepcopy(self.payload);p['units'][self.contract['feature_names'][0]]='incompatible_unit'
        self.assertEqual(predict_migration_barrier(p)['status'],'incompatible')

    def test_version_and_unknown_feature_are_rejected(self):
        p=copy.deepcopy(self.payload);p['feature_schema_version']='other_target_or_representation'
        self.assertEqual(predict_migration_barrier(p)['status'],'incompatible')
        p=copy.deepcopy(self.payload);p['features']['migration_barrier_eV']=.2
        self.assertEqual(predict_migration_barrier(p)['status'],'incompatible')

    def test_nan_boolean_string_and_complex_are_rejected(self):
        for invalid in [np.nan,np.inf,True,'1.0',1+2j]:
            p=copy.deepcopy(self.payload);p['features'][self.contract['feature_names'][0]]=invalid
            self.assertEqual(predict_migration_barrier(p)['status'],'incompatible')

    def test_formula_only_is_rejected(self):
        self.assertEqual(predict_migration_barrier({'formula':'LiFePO4'})['status'],'incompatible')

    def test_nonstring_keys_and_unsupported_magnitude_are_rejected(self):
        self.assertEqual(predict_migration_barrier({3:'x'})['status'],'incompatible')
        p=copy.deepcopy(self.payload);p['features'][3]=.2
        self.assertEqual(predict_migration_barrier(p)['status'],'incompatible')
        p=copy.deepcopy(self.payload)
        name=next(name for name in self.contract['feature_names'] if 'voronoi' in name)
        p['features'][name]=1e100
        self.assertEqual(predict_migration_barrier(p)['status'],'incompatible')

    def test_unknown_family_is_an_extrapolation_warning(self):
        p=copy.deepcopy(self.payload);p.pop('structural_family');p.pop('family_evidence')
        result=predict_migration_barrier(p)
        self.assertEqual(result['status'],'extrapolative')
        self.assertIsNotNone(result['predicted_migration_barrier_eV'])
        self.assertFalse(result['family_metadata_compatible'])

    def test_range_extrapolation_is_flagged_without_imputation(self):
        # Deliberate applicability-test payload, never a material record.
        p=copy.deepcopy(self.payload)
        name='cp19_initial_point_voronoi_A3'
        schema,_,_=_load()
        p['features'][name]=schema['training_ranges'][name]['max']*2
        result=predict_migration_barrier(p)
        self.assertEqual(result['status'],'extrapolative')
        self.assertIn(name,result['outside_training_range_features'])

    def test_all_training_records_roundtrip_through_interface(self):
        reference=pd.read_csv(self.root/'results/ml/checkpoint19_prediction_domain_reference.csv')
        schema,model,_=_load()
        from xgboost import DMatrix
        expected=model.predict(DMatrix(reference[self.contract['feature_names']]))
        for (_,row),value in zip(reference.iterrows(),expected,strict=True):
            payload=copy.deepcopy(self.payload)
            payload['features']={name:float(row[name]) for name in self.contract['feature_names']}
            payload['structural_family']=row.connected_group
            payload['family_evidence']='Exact frozen training source record '+row.source_record_id+'; functional demonstration only.'
            result=predict_migration_barrier(payload)
            self.assertAlmostEqual(result['predicted_migration_barrier_eV'],float(value),places=12)
            self.assertEqual(result['status'],'in_domain')


if __name__=='__main__':unittest.main()
