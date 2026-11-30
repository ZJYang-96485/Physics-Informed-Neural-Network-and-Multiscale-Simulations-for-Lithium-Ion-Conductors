import unittest
import pandas as pd
from results.ml.checkpoint18_training_design import split_indices,readiness_level,check_feature_names


class PreparationContract(unittest.TestCase):
    def test_family_grouping_includes_all_conditions(self):
        groups=[f'family_{i}' for i in range(12) for T in [300,400,500] for SOC in [.1,.2]]
        assignments=pd.DataFrame(split_indices(groups))
        for (method,fold),frame in assignments.groupby(['method','fold']):
            self.assertFalse(set(frame[frame.role=='train'].family)&set(frame[frame.role=='test'].family))
        self.assertEqual(split_indices([]),[])
        self.assertEqual(split_indices(['only_one']*6),[])

    def test_training_gates_are_explicit(self):
        self.assertTrue(readiness_level(9).startswith('BLOCKED'))
        self.assertEqual(readiness_level(10),'exploratory_fixed_configuration_only')
        self.assertEqual(readiness_level(20),'exploratory_grouped_model_selection')
        self.assertEqual(readiness_level(30),'preferred_initial_grouped_modeling_gate')

    def test_target_side_information_rejected(self):
        registry=pd.DataFrame([dict(feature_name='f_density',leakage_class='pre_target_structural_or_condition',
            target_NEB_path_or_transition_state_required=False,target_KMC_required=False)])
        self.assertTrue(check_feature_names(['f_density'],registry))
        for name in ['f_barrier','f_KMC_rate','material_id','f_target_log10']:
            with self.assertRaises(ValueError):check_feature_names([name],registry)


if __name__=='__main__':unittest.main()
