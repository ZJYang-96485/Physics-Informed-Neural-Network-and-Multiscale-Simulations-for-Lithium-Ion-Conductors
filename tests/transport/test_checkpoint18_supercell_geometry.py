import unittest
import numpy as np
from ase.geometry import minkowski_reduce
from src.transport.checkpoint18_supercell_geometry import row_HNF_supercells,shortest_periodic_translation


class SupercellGeometry(unittest.TestCase):
    def test_expected_Hermite_counts_determinants_and_distinct_parity_sublattices(self):
        for n,count in [(1,1),(2,7),(4,35),(8,155)]:
            matrices=row_HNF_supercells(n);self.assertEqual(len(matrices),count)
            self.assertTrue(all(round(np.linalg.det(H))==n for H in matrices))
        # Every index2 sublattice has a distinct nonzero parity normal inF2^3.
        normals=[]
        candidates=[np.array(n) for n in np.ndindex(2,2,2) if any(n)]
        for H in row_HNF_supercells(2):
            normal=[tuple(n) for n in candidates if np.all((H@n)%2==0)]
            self.assertEqual(len(normal),1);normals.append(normal[0])
        self.assertEqual(len(set(normals)),7)

    def test_skew_lattice_search_finds_vector_beyond_rounding_or_unit_images(self):
        A=np.array([[1.,0,0],[4.9,.2,0],[0,0,3.]])
        result=shortest_periodic_translation(A)
        self.assertTrue(result['certified_complete'])
        self.assertGreater(max(abs(v) for v in result['integer_image']),1)
        reduced,_=minkowski_reduce(A)
        self.assertAlmostEqual(result['shortest_translation_A'],float(np.linalg.norm(reduced,axis=1).min()),places=12)

    def test_rotation_and_unimodular_basis_leave_shortest_distance_invariant(self):
        A=np.array([[4.,0,0],[.3,5.,0],[.2,.4,6.]])
        B=np.array([[1,2,0],[0,1,1],[0,0,1]])
        angle=.4;Q=np.array([[np.cos(angle),-np.sin(angle),0],[np.sin(angle),np.cos(angle),0],[0,0,1]])
        value=shortest_periodic_translation(A)['shortest_translation_A']
        for cell in [B@A,A@Q.T,-A]:
            self.assertAlmostEqual(shortest_periodic_translation(cell)['shortest_translation_A'],value,places=12)

    def test_cubic_index2_parity_cell_improves_self_images_at_same_volume(self):
        A=np.eye(3)*10.;matrices=row_HNF_supercells(2)
        distances=[shortest_periodic_translation(H@A)['shortest_translation_A'] for H in matrices]
        self.assertAlmostEqual(max(distances),np.sqrt(2)*10,places=12)
        self.assertAlmostEqual(shortest_periodic_translation(np.diag([2,1,1])@A)['shortest_translation_A'],10.)
        self.assertTrue(all(round(np.linalg.det(H@A))==2000 for H in matrices))

    def test_singular_invalid_index_and_explicit_search_work_limit_rejected(self):
        for n in [True,0,2.0,33]:
            with self.assertRaises(ValueError):row_HNF_supercells(n)
        with self.assertRaises(ValueError):shortest_periodic_translation(np.zeros((3,3)))
        with self.assertRaises(ValueError):shortest_periodic_translation([[1,0,0],[100,.01,0],[0,0,1]],max_images=100)


if __name__=='__main__':unittest.main()
