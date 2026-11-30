import unittest
import numpy as np
from src.transport.checkpoint18_geometry import PeriodicEdge
from src.transport.checkpoint18_periodic_corrector import reversible_periodic_diffusion
from src.transport.checkpoint18_kmc import cubic_exclusion_network,ExplicitNetwork
from src.transport.checkpoint18_markov_validation import exact_exclusion_diffusion
from src.transport.checkpoint18_tst import KB_EV


def alternating(k1=1.,k2=4.):
    forward=[PeriodicEdge(0,1,(0,0,0)),PeriodicEdge(1,0,(1,0,0))]
    return np.array([[0,0,0],[.5,0,0]]),np.diag([2.,10.,10.]),tuple(forward+[e.reverse() for e in forward]),np.array([k1,k2,k1,k2])


class PeriodicCorrector(unittest.TestCase):
    def test_parallel_bonds_give_harmonic_mean_and_slow_bond_sensitivity(self):
        f,A,e,r=alternating();out=reversible_periodic_diffusion(f,A,e,r,'synthetic alternating bonds')
        self.assertAlmostEqual(out['D_tensor_m2_s'][0,0]/1e-20,1.6,places=12)
        self.assertAlmostEqual(out['uncorrelated_tensor_m2_s'][0,0]/1e-20,2.5,places=12)
        sensitivities=sorted(x['trace_log_rate_elasticity'] for x in out['undirected_pair_sensitivities'])
        np.testing.assert_allclose(sensitivities,[.2,.8],atol=1e-12)
        self.assertAlmostEqual(sum(sensitivities),1.,places=12)

    def test_one_site_quotient_keeps_winding_self_hops(self):
        e=(PeriodicEdge(0,0,(1,0,0)),PeriodicEdge(0,0,(-1,0,0)))
        out=reversible_periodic_diffusion([[0,0,0]],np.diag([3.,8.,9.]),e,[2.,2.],'synthetic one-site quotient')
        self.assertAlmostEqual(out['D_tensor_m2_s'][0,0]/1e-20,18.,places=12)
        self.assertEqual(out['geometric_periodic_dimension'],1)
        with self.assertRaises(ValueError):reversible_periodic_diffusion([[0,0,0]],np.eye(3),e,[2.,3.],'synthetic biased')

    def test_one_vacancy_tensor_equals_exact_exclusion_collective_tensor_times_N(self):
        base=cubic_exclusion_network((3,3,3),(1.,2.,4.));T=400.
        energy=np.zeros(27);energy[0]=.12
        s,t,_=base.arrays();rates=base.rates_s*np.exp(-(energy[t]-energy[s])/(2*KB_EV*T))
        ion=ExplicitNetwork(base.fractional_sites,base.cell_A,base.edges,rates,'synthetic trapped exclusion')
        exact=exact_exclusion_diffusion(ion,26,site_energies_eV=energy,temperature_K=T)
        vacancy_edges=tuple(e.reverse() for e in base.edges)
        out=reversible_periodic_diffusion(base.fractional_sites,base.cell_A,vacancy_edges,rates,'synthetic vacancy current')
        np.testing.assert_allclose(out['D_tensor_m2_s']/26,exact['D_tensor_m2_s'],rtol=1e-11,atol=1e-35)
        self.assertGreater(out['equilibrium_probability'][0],.5)

    def test_pair_derivative_matches_finite_difference_without_ML_fitting(self):
        f,A,edges,rates=alternating(.7,3.)
        out=reversible_periodic_diffusion(f,A,edges,rates,'synthetic derivative check');step=1e-5
        pair=edges[0].canonical_undirected();mask=np.array([e.canonical_undirected()==pair for e in edges])
        plus=reversible_periodic_diffusion(f,A,edges,rates*np.exp(step*mask),'synthetic derivative plus')
        minus=reversible_periodic_diffusion(f,A,edges,rates*np.exp(-step*mask),'synthetic derivative minus')
        derivative=(plus['D_tensor_m2_s']-minus['D_tensor_m2_s'])/(2*step)
        analytic=next(p['dD_dlog_pair_rate_tensor_m2_s'] for p in out['undirected_pair_sensitivities'] if (p['source'],p['target'],p['image'])==(pair.source,pair.target,pair.image))
        np.testing.assert_allclose(analytic,derivative,rtol=1e-8,atol=1e-33)

    def test_rotation_and_global_rate_scale(self):
        f,A,edges,rates=alternating();theta=.51
        rotation=np.array([[np.cos(theta),-np.sin(theta),0],[np.sin(theta),np.cos(theta),0],[0,0,1.]])
        reference=reversible_periodic_diffusion(f,A,edges,rates,'synthetic base')
        rotated=reversible_periodic_diffusion(f,A@rotation.T,edges,17*rates,'synthetic rotation')
        np.testing.assert_allclose(rotated['D_tensor_m2_s'],17*rotation@reference['D_tensor_m2_s']@rotation.T,rtol=1e-12,atol=1e-35)


    def test_bounded_site_reference_offsets_change_raw_jump_variance_but_not_long_time_transport(self):
        f,A,edges,rates=alternating(.7,3.)
        reference=reversible_periodic_diffusion(f,A,edges,rates,'synthetic original site gauge')
        # d_ij -> d_ij + u_j-u_i telescopes along a path. Bounded state-local
        # relaxation offsets cannot alter its asymptotic transport tensor.
        offsets=np.array([[.17,-.03,.04],[-.11,.08,-.02]])
        shifted=reversible_periodic_diffusion(f+offsets@np.linalg.inv(A),A,edges,rates,'synthetic bounded site gauge')
        np.testing.assert_allclose(shifted['D_tensor_m2_s'],reference['D_tensor_m2_s'],rtol=1e-12,atol=1e-34)
        self.assertGreater(float(np.max(abs(shifted['uncorrelated_tensor_m2_s']-reference['uncorrelated_tensor_m2_s']))),1e-22)


if __name__=='__main__':unittest.main()
