import unittest
import numpy as np
import pandas as pd
from src.transport.checkpoint18_future_modeling import paired_family_error_difference,summarize_paired_predictions


def examples():
    rows=[]
    for model,pred in [('median',[1.,1.,1.,4.]),('hypothetical_candidate',[0.,0.,0.,2.])]:
        for obs,group,y in zip(['a1','a2','a3','b1'],['A','A','A','B'],pred):
            rows.append(dict(method='hypothetical_saved_OOF',model=model,observation_id=obs,
                structural_family=group,actual_log10_mobility=0.,predicted_log10_mobility=y))
    return pd.DataFrame(rows)


class PairedMetrics(unittest.TestCase):
    def test_equal_family_pairing_keeps_temperature_replication_from_changing_weights(self):
        out=paired_family_error_difference([0,0,0,0],[0,0,0,2],[1,1,1,4],['A','A','A','B'])
        self.assertEqual(out['equal_family_MAE_difference_log10'],-1.5)
        self.assertEqual(out['paired_bootstrap_lower95_log10'],-2.)
        self.assertEqual(out['paired_bootstrap_upper95_log10'],-1.)
        self.assertEqual(out['families'],2)

    def test_identical_predictions_have_exact_zero_paired_difference(self):
        out=paired_family_error_difference([0,1,2],[.2,1.4,3],[.2,1.4,3],['A','B','C'])
        for key in ['equal_family_MAE_difference_log10','paired_bootstrap_lower95_log10','paired_bootstrap_upper95_log10']:
            self.assertEqual(out[key],0.)

    def test_saved_table_alignment_is_order_invariant_without_any_estimator(self):
        table=examples();a=summarize_paired_predictions(table)
        b=summarize_paired_predictions(table.sample(frac=1,random_state=404))
        pd.testing.assert_frame_equal(a,b)
        self.assertEqual(a.iloc[0].equal_family_MAE_difference_log10,-1.5)

    def test_missing_duplicate_or_conflicting_predictions_are_not_dropped(self):
        table=examples()
        for change in ['missing','duplicate','actual','family','baseline']:
            changed=table.copy()
            if change=='missing':changed=changed.drop(changed.index[-1])
            elif change=='duplicate':changed=pd.concat([changed,changed.tail(1)],ignore_index=True)
            elif change=='actual':changed.loc[changed.index[-1],'actual_log10_mobility']=.1
            elif change=='family':changed.loc[changed.index[-1],'structural_family']='C'
            else:changed=changed[changed.model.ne('median')]
            with self.assertRaises(ValueError):summarize_paired_predictions(changed)
        with self.assertRaises(ValueError):paired_family_error_difference([0,0],[1,2],[2,3],['A','A'])
        with self.assertRaises(ValueError):paired_family_error_difference([0,0],[1,2],[2,3],['A',None])
        with self.assertRaises(ValueError):paired_family_error_difference([0,0],[1,np.nan],[2,3],['A','B'])


if __name__=='__main__':unittest.main()
