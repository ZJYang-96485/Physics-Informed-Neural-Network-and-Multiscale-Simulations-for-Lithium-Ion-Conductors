import unittest
import numpy as np
from results.ml.checkpoint18_feature_preparation import condition_features,feature_block


class ThermalConditions(unittest.TestCase):
    def test_prescribed_condition_transforms_do_not_need_targets(self):
        out=condition_features(300.)
        self.assertAlmostEqual(out['f_inverse_temperature_Kinv'],1/300.)
        self.assertAlmostEqual(out['f_log10_temperature_K'],np.log10(300.))
        self.assertEqual(set(feature_block(name) for name in out),{'operating_conditions'})
        for invalid in [0,-1,np.nan,np.inf]:
            with self.assertRaises(ValueError):condition_features(invalid)


if __name__=='__main__':unittest.main()
