import unittest
import numpy as np
from results.ml.checkpoint18_energy_reference_audit import energy_curve_metrics,header_number


class EnergyConvention(unittest.TestCase):
    def test_constant_reference_offset_cancels_but_path_dependent_offset_does_not(self):
        original=energy_curve_metrics([0.,1.,.2]);constant=energy_curve_metrics([-.3,.7,-.1]);free=energy_curve_metrics([-.3,.8,-.4])
        for name in ['forward','reverse','KRA','range']:self.assertAlmostEqual(original[name],constant[name],places=12)
        self.assertAlmostEqual(free['forward'],1.1);self.assertAlmostEqual(free['reverse'],1.2)
        self.assertAlmostEqual(free['range']-original['range'],.2)

    def test_named_fields_do_not_alias(self):
        header='Lattice="1 0 0" energy=-8.1 free_energy=-8.4 pbc="T T T"'
        self.assertEqual(header_number(header,'energy'),-8.1);self.assertEqual(header_number(header,'free_energy'),-8.4)
        self.assertTrue(np.isnan(header_number(header,'missing')))


if __name__=='__main__':main()
