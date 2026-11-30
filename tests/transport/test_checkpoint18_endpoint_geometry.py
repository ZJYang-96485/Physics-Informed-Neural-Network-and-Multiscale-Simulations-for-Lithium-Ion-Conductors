import unittest
import numpy as np
from pymatgen.core import Structure
from src.transport.checkpoint18_endpoint_geometry import endpoint_site_reference,conditional_graph_descriptors


class ConditionalEndpointGeometry(unittest.TestCase):
    def structures(self):
        A=np.array([[7.,0,0],[2.,6.,0],[1.,1.,8.]])
        species=['Li','Li','O','P','O','O']
        a=Structure(A,species,[[.05,.1,.1],[.65,.1,.1],[.2,.4,.5],[.5,.5,.5],[.8,.4,.5],[.2,.8,.6]])
        b=a.copy();b[0]=('Li',[.35,.1,.1])
        return a,b

    def test_reference_preserves_occupancy_and_translation_invariance(self):
        a,b=self.structures();g,proof=endpoint_site_reference(a,b)
        shift=np.array([.87,-1.2,2.8]);b.translate_sites(range(len(b)),shift,frac_coords=True,to_unit_cell=True)
        translated,other=endpoint_site_reference(a,b)
        np.testing.assert_allclose(g.distance_matrix,translated.distance_matrix,atol=1e-12)
        self.assertEqual(proof['occupied_sites'],2);self.assertEqual(proof['empty_reference_sites'],1)
        self.assertEqual(proof['site_atom_indices'],[0,1,-1])
        self.assertLess(other['host_alignment_residual_rms_A'],1e-12)

    def test_periodic_graph_retains_self_image_edges(self):
        reference=Structure(np.diag([2.,20.,20.]),['Li'],[[0,0,0]])
        result=conditional_graph_descriptors(reference,2.01)
        self.assertEqual(result['directed_edges'],2)
        self.assertEqual(result['maximum_component_winding_dimension'],1)
        self.assertAlmostEqual(result['unit_edge_orientation_moment_eigenvalue_max'],1.)

    def test_no_fake_site_if_endpoints_are_same_basin(self):
        a,b=self.structures()
        with self.assertRaises(ValueError):endpoint_site_reference(a,a)
        b.replace(1,'Na')
        with self.assertRaises(ValueError):endpoint_site_reference(a,b)


if __name__=='__main__':unittest.main()
