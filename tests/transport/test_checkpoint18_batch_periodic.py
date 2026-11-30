"""The exhaustive audit's image bound is independently checked."""
import unittest
import numpy as np
from src.transport.checkpoint18_geometry import certified_batch_image_search,certified_image_search,minimum_image


class BatchPeriodic(unittest.TestCase):
    def test_skew_cell_batch_matches_scalar_certificate_and_reduced_lattice(self):
        cell=np.array([[3.,0,0],[2.9,.31,0],[2.7,.21,.42]])
        delta=np.random.default_rng(1804).uniform(-3,3,(40,3))
        vectors,images,proof=certified_batch_image_search(cell,delta)
        self.assertGreater(proof['integer_shell'],1)
        reduced=minimum_image(cell,np.zeros((1,3)),delta)[0]
        np.testing.assert_allclose(np.linalg.norm(vectors,axis=1),np.linalg.norm(reduced,axis=1),atol=1e-12,rtol=0)
        for i in range(len(delta)):
            scalar,_=certified_image_search(cell,delta[i])
            self.assertAlmostEqual(np.linalg.norm(vectors[i]),np.linalg.norm(scalar),places=12)
        np.testing.assert_allclose(vectors,(delta+images)@cell,atol=1e-13,rtol=0)

    def test_orthogonal_and_zero_displacement(self):
        values=np.array([[0.,0.,0.],[1.25,-2.49,.51]])
        result,images,proof=certified_batch_image_search(np.diag([2.,3.,4.]),values)
        np.testing.assert_allclose(result[0],0,atol=0,rtol=0)
        np.testing.assert_allclose(result[1],[.5,-1.47,-1.96],atol=1e-14,rtol=0)
        self.assertTrue(proof['certified_complete'])

    def test_invalid_geometry_and_search_bounds_rejected(self):
        with self.assertRaises(ValueError):certified_batch_image_search(np.zeros((3,3)),np.zeros((1,3)))
        with self.assertRaises(ValueError):certified_batch_image_search(np.eye(3),np.zeros((0,3)))
        with self.assertRaises(ValueError):certified_batch_image_search(np.eye(3),np.ones((10,3))*.4,max_image_candidates=1)


if __name__=='__main__':unittest.main()
