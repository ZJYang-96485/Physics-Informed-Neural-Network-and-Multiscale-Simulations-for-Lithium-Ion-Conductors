import unittest,numpy as np
from src.transport.migration_network import Network,Edge
def ring():
    return Network(np.array([[0,0,0],[.5,0,0]]),np.eye(3)*2,
      [Edge(0,1,(0,0,0),1,'analytic'),Edge(1,0,(0,0,0),1,'analytic'),
       Edge(1,0,(1,0,0),1,'analytic'),Edge(0,1,(-1,0,0),1,'analytic')],'synthetic_ring',True,'synthetic')
class TestNetwork(unittest.TestCase):
    def test_periodic_vector(self): np.testing.assert_allclose(ring().displacement_A(ring().edges[2]),[1,0,0])
    def test_winding_rank(self): self.assertEqual(ring().topology()['percolating_dimensionality'],1)
    def test_supercell(self):
        n=ring().supercell((3,1,1)); self.assertEqual(len(n.fractional_sites),6)
        for e in n.edges: self.assertAlmostEqual(np.linalg.norm(n.displacement_A(e)),1)
