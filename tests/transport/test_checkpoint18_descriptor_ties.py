import itertools,unittest
import numpy as np
from pymatgen.core import Structure,Lattice
from src.transport.checkpoint18_descriptors_v2 import tied_four_neighbor_angular_variance,configuration_descriptors


class InvariantShape(unittest.TestCase):
    def test_octrahedral_tie_matches_all_subsets(self):
        v=2*np.vstack([np.eye(3),-np.eye(3)])
        actual,meta=tied_four_neighbor_angular_variance(v)
        reference=np.mean([tied_four_neighbor_angular_variance(v[list(c)])[0] for c in itertools.combinations(range(6),4)])
        self.assertAlmostEqual(actual,reference,places=9)
        self.assertEqual(meta['equivalent_four_neighbor_subsets'],15)
        for order in [np.arange(5,-1,-1),[0,3,1,4,2,5]]:
            self.assertAlmostEqual(actual,tied_four_neighbor_angular_variance(v[order])[0],places=9)

    def test_regular_tetrahedron_and_rotation(self):
        v=np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])
        self.assertLess(tied_four_neighbor_angular_variance(v)[0],1e-20)
        q,_=np.linalg.qr(np.array([[1.,2,3],[-3,1,2],[2,-3,1]]))
        self.assertAlmostEqual(tied_four_neighbor_angular_variance(v@q)[0],0.,places=15)

    def test_mandatory_plus_tied_boundary_matches_combinations(self):
        v=np.vstack([[.9,0,0],2*np.array([[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]])])
        actual,_=tied_four_neighbor_angular_variance(v)
        reference=np.mean([tied_four_neighbor_angular_variance(v[[0]+list(c)])[0] for c in itertools.combinations(range(1,5),3)])
        self.assertAlmostEqual(actual,reference,places=9)

    def test_permutation_and_replication_preserve_shape(self):
        s=Structure(Lattice.cubic(4),['Li','O','O','O'],[[0,0,0],[.5,0,0],[0,.5,0],[0,0,.5]])
        reverse=Structure(s.lattice,list(reversed(s.species)),list(reversed(s.frac_coords)))
        repeated=s.copy();repeated.make_supercell([2,1,1])
        key='f_four_nearest_anion_tie_averaged_angle_variance_deg2_mean'
        reference=configuration_descriptors(s)[0][key]
        for candidate in [reverse,repeated]:self.assertAlmostEqual(configuration_descriptors(candidate)[0][key],reference,places=9)


if __name__=='__main__':unittest.main()
