import unittest
import numpy as np
from pymatgen.core import Structure,Lattice
from src.transport.checkpoint18_descriptors import periodic_voronoi_volumes,configuration_descriptors


class DescriptorIntegrity(unittest.TestCase):
    def test_simple_cubic_periodic_volume_and_coordination(self):
        s=Structure(Lattice.cubic(3.),['Li'],[[0,0,0]])
        volumes,proof=periodic_voronoi_volumes(s)
        np.testing.assert_allclose(volumes,[27.],atol=1e-10,rtol=0)
        self.assertTrue(proof['certified_complete'])
        f,status=configuration_descriptors(Structure(Lattice.cubic(4.),['Li','O'],[[0,0,0],[.5,.5,.5]]))
        self.assertAlmostEqual(f['f_nearest_anion_distance_mean_A'],np.sqrt(12.))
        # Eight periodic oxygen images, not one atom counted once by MIC.
        self.assertEqual(f['f_anion_CN_3p5A_mean'],8.)

    def test_bcc_equal_point_volumes(self):
        s=Structure(Lattice.cubic(4.),['Li','O'],[[0,0,0],[.5,.5,.5]])
        volumes,proof=periodic_voronoi_volumes(s)
        np.testing.assert_allclose(volumes,[32.,32.],atol=1e-9,rtol=0)
        self.assertLess(proof['volume_partition_relative_error'],1e-10)

    def test_sheared_unimodular_cell_gives_same_volumes(self):
        s=Structure([[3,0,0],[12,3,0],[0,0,3]],['Li'],[[0,0,0]])
        volumes,proof=periodic_voronoi_volumes(s)
        np.testing.assert_allclose(volumes,[27.],atol=1e-9,rtol=0)
        self.assertTrue(proof['certified_complete'])

    def test_no_anion_is_missing_rather_than_zero(self):
        s=Structure(Lattice.cubic(4.),['Li','Al'],[[0,0,0],[.5,.5,.5]])
        f,status=configuration_descriptors(s)
        self.assertTrue(np.isnan(f['f_nearest_anion_distance_mean_A']))
        self.assertTrue(np.isnan(f['f_anion_CN_3A_mean']))


if __name__=='__main__':unittest.main()
