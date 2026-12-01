"""Independent small-array checks for metric weighting and leakage guards."""
import unittest,json
from pathlib import Path
import numpy as np
import pandas as pd
from src.models.checkpoint19_training import metrics,retained_features,split_groups,SelectionEngine


class SelectionTests(unittest.TestCase):
    def test_group_balanced_metric_does_not_equal_pooled_metric(self):
        score=metrics(np.zeros(11),np.r_[np.ones(10),0.],np.array(['large']*10+['small']))
        self.assertAlmostEqual(score['mae_eV'],10/11)
        self.assertAlmostEqual(score['group_balanced_mae_eV'],.5)

    def test_singleton_r2_is_unavailable(self):
        self.assertTrue(np.isnan(metrics([.2],[.3],['one'])['r2']))

    def test_compact_filter_uses_training_values_only(self):
        train=pd.DataFrame({'x':[1.,2.,3.],'twice':[2.,4.,6.],'constant':[0.,0.,0.]})
        features,excluded=retained_features(train,list(train),compact=True)
        self.assertEqual(features,['x'])
        self.assertIn('training',excluded['twice'])
        self.assertIn('constant',excluded['constant'])
        held_out=pd.DataFrame({'x':[10.],'twice':[-99.],'constant':[2.]})
        self.assertEqual(list(held_out[features]),['x'])

    def test_nonfinite_features_are_rejected(self):
        with self.assertRaises(ValueError):retained_features(pd.DataFrame({'x':[1.,np.nan]}),['x'])

    def test_actual_frozen_splits_keep_groups_intact(self):
        r=Path(__file__).resolve().parents[2]/'results/ml'
        x=pd.read_csv(r/'checkpoint19_modeling_dataset.csv')
        ids=pd.read_csv(r/'checkpoint16_population_fold_manifest.csv')
        x=x[x.canonical_path_id.isin(ids.loc[ids.population=='B','canonical_path_id'])]
        seen=[]
        for label,train,test in split_groups(x,'threefold'):
            self.assertFalse(set(train.connected_group)&set(test.connected_group))
            seen.extend(test.canonical_path_id)
        self.assertEqual(len(seen),61);self.assertEqual(len(set(seen)),61)

    def test_held_out_groups_cannot_enter_selector(self):
        data=pd.DataFrame({'connected_group':['a','b','c'],'canonical_path_id':['1','2','3']})
        engine=SelectionEngine({}, {})
        with self.assertRaises(ValueError):engine.select(data,'test',forbidden_groups=['b'])
        self.assertEqual(engine.fit_count,0)


if __name__=='__main__':unittest.main()
