"""Independent analytic and representation checks; no material/model labels."""
import unittest
import numpy as np
from pymatgen.core import Structure
from src.models.checkpoint19_geometry import site_descriptors,shortest_image_audit


def cage(corners=False):
    if corners:
        from itertools import product
        vertices=np.array(list(product([-1.,1.],repeat=3)))
    else:
        vertices=np.vstack([np.eye(3),-np.eye(3)])
    return Structure(np.eye(3)*10,['Li']+['O']*len(vertices),
                     np.vstack([np.zeros(3),vertices]),coords_are_cartesian=True)


class GeometryTests(unittest.TestCase):
    def test_octahedral_analytic_invariants_and_voronoi(self):
        values,audit=site_descriptors(cage(),0)
        self.assertEqual(audit['selected_neighbors'],6)
        self.assertAlmostEqual(values['cp19_initial_radial_distortion'],0.,places=12)
        self.assertAlmostEqual(values['cp19_initial_anion_q4'],np.sqrt(7/12),places=12)
        self.assertAlmostEqual(values['cp19_initial_point_voronoi_A3'],1.,places=7)

    def test_all_eight_tied_neighbors_and_analytic_values(self):
        values,audit=site_descriptors(cage(True),0)
        self.assertEqual(audit['selected_neighbors'],8)
        self.assertAlmostEqual(values['cp19_initial_anion_q4'],np.sqrt(7/27),places=12)
        self.assertAlmostEqual(values['cp19_initial_point_voronoi_A3'],4.5,places=7)

    def test_spherical_harmonic_addition_theorem(self):
        from scipy.special import sph_harm_y
        s=cage(True)
        values,_=site_descriptors(s,0)
        vectors=s.cart_coords[1:];u=vectors/np.linalg.norm(vectors,axis=1)[:,None]
        theta=np.arccos(u[:,2]);phi=np.arctan2(u[:,1],u[:,0])
        q=sum(abs(np.mean(sph_harm_y(4,m,theta,phi)))**2 for m in range(-4,5))
        self.assertAlmostEqual(values['cp19_initial_anion_q4'],np.sqrt(4*np.pi*q/9),places=12)

    def test_rotation_translation_permutation_and_skew_basis(self):
        s=cage(True);base,_=site_descriptors(s,0)
        rng=np.random.default_rng(404)
        q,_=np.linalg.qr(rng.normal(size=(3,3)))
        rotated=Structure(s.lattice.matrix@q,s.species,s.frac_coords)
        rotated.translate_sites(list(range(len(s))),[.31,-.41,.29],frac_coords=True,to_unit_cell=True)
        order=np.array([6,2,0,4,1,8,3,5,7]);mover=int(np.where(order==0)[0][0])
        permuted=Structure(rotated.lattice,[rotated.species[i] for i in order],rotated.frac_coords[order])
        U=np.array([[1,3,0],[0,1,2],[0,0,1]])
        skew=Structure(U@permuted.lattice.matrix,permuted.species,permuted.frac_coords@np.linalg.inv(U))
        got,_=site_descriptors(skew,mover)
        for key in base:self.assertAlmostEqual(got[key],base[key],places=7)

    def test_ambiguous_images_and_variable_cell_are_explicit(self):
        a=cage();b=a.copy();b.translate_sites([0],[.5,0,0],frac_coords=True)
        audit=shortest_image_audit(a,b,0)
        self.assertEqual(audit['shortest_image_count'],2)
        self.assertFalse(audit['path_geometry_primary_eligible'])
        b=Structure(a.lattice.matrix*1.05,a.species,a.frac_coords)
        self.assertFalse(shortest_image_audit(a,b,0)['same_endpoint_cell'])

    def test_invalid_site_and_missing_anions_are_rejected(self):
        with self.assertRaises(ValueError):site_descriptors(cage(),True)
        with self.assertRaises(ValueError):site_descriptors(cage(),1)
        with self.assertRaises(ValueError):site_descriptors(Structure(np.eye(3)*4,['Li'],[[0,0,0]]),0)


if __name__=='__main__':unittest.main()
