"""Analytic periodic segment distances independently checked against geometry."""
import unittest
import numpy as np
from pymatgen.core import Structure
from src.transport.checkpoint18_geometry import PeriodicEdge,exact_segment_clearance,line_clearance


class SegmentGeometry(unittest.TestCase):
    def test_interior_projection_and_reverse_invariance(self):
        structure=Structure(np.eye(3)*10,['Li','Li','O'],[[.1,.1,.1],[.7,.1,.1],[.353,.2,.1]])
        edge=PeriodicEdge(0,1,(0,0,0))
        value=exact_segment_clearance(structure,[0,1],edge)
        self.assertAlmostEqual(value['clearance_A'],1.,places=12)
        self.assertAlmostEqual(value['segment_fraction'],.253/.6,places=12)
        reverse=exact_segment_clearance(structure,[0,1],edge.reverse())
        self.assertAlmostEqual(value['clearance_A'],reverse['clearance_A'],places=12)
        self.assertAlmostEqual(value['segment_fraction']+reverse['segment_fraction'],1.,places=12)

    def test_cross_boundary_and_skew_cell_images(self):
        cell=np.array([[4.,0,0],[3.7,1.,0],[1.3,.4,3.]])
        structure=Structure(cell,['Li','Li','O','S'],[[.9,.2,.1],[.1,.2,.1],[.03,.5,.2],[.4,.9,.8]])
        edge=PeriodicEdge(0,1,(1,0,0))
        exact=exact_segment_clearance(structure,[0,1],edge)
        sampled=line_clearance(structure,[0,1],edge,samples=2001)
        length=np.linalg.norm((structure[1].frac_coords+edge.image-structure[0].frac_coords)@cell)
        self.assertGreaterEqual(sampled+1e-12,exact['clearance_A'])
        self.assertLessEqual(sampled-exact['clearance_A'],length/4000+1e-12)
        self.assertTrue(exact['certified_complete'])
        # A common arbitrary fractional translation leaves every distance intact.
        shifted=structure.copy();shifted.translate_sites(range(len(structure)),[.713,-.41,.27],frac_coords=True,to_unit_cell=False)
        translated=exact_segment_clearance(shifted,[0,1],edge)
        self.assertAlmostEqual(exact['clearance_A'],translated['clearance_A'],places=12)

    def test_endpoint_minimum_and_empty_host(self):
        structure=Structure(np.eye(3)*10,['Li','Li','O'],[[.2,.2,.2],[.4,.2,.2],[.1,.2,.2]])
        result=exact_segment_clearance(structure,[0,1],PeriodicEdge(0,1,(0,0,0)))
        self.assertAlmostEqual(result['clearance_A'],1.,places=12)
        self.assertEqual(result['segment_fraction'],0.)
        self.assertFalse(exact_segment_clearance(structure,[0,1],PeriodicEdge(0,1,(0,0,0)),host_indices=[])['certified_complete'])


if __name__=='__main__':unittest.main()
