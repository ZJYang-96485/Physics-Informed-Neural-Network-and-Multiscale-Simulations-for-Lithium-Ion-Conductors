import unittest,numpy as np
from src.transport.kmc import select_event,initialize_occupancy,simulate,block_diffusion
from src.transport.migration_network import Network,Edge
from test_migration_network import ring
class TestKMC(unittest.TestCase):
    def test_event_selection_and_time(self):
        rng=np.random.default_rng(12); samples=[select_event([1,3],rng) for _ in range(12000)]
        self.assertLess(abs(np.mean([x[0] for x in samples])-.75),.02)
        self.assertLess(abs(np.mean([x[1] for x in samples])-.25),.01)
    def test_occupancy_vacancy(self):
        a=initialize_occupancy(4,3,4); t=simulate(ring().supercell((2,1,1)),a,events=500,equilibration_events=50)
        self.assertEqual(sum(t['final_occupancy']<0),1); self.assertEqual(sorted(t['final_occupancy'][t['final_occupancy']>=0]),[0,1,2])
    def test_two_site_analytical_bounded(self):
        n=ring(); n.edges=n.edges[:2]
        t=simulate(n,[0,-1],events=2000,equilibration_events=0)
        self.assertLessEqual(abs(t['unwrapped_m'][:,0,0]).max(),1.00001e-10)
    def test_two_site_equilibrium_time_occupancy(self):
        n=Network([[0,0,0],[.5,0,0]],np.eye(3)*2,
                  [Edge(0,1,(0,0,0),1.,'analytic'),Edge(1,0,(0,0,0),2.,'analytic')],'synthetic_two_site')
        tr=simulate(n,[0,-1],events=12000,equilibration_events=0,seed=19)
        # State before each waiting time; equilibrium p(final)=k_f/(k_f+k_r).
        in_final=tr['unwrapped_m'][:-1,0,0]>5e-11
        measured=np.sum(np.diff(tr['times_s'])*in_final)/tr['times_s'][-1]
        self.assertLess(abs(measured-1/3),.02)
    def test_isotropic_anisotropic_random_walk_and_convergence(self):
        for rates in [(1,1,1),(1,2,4)]:
            estimates=[]
            for repeats in [(3,3,3),(4,4,4)]:
                edges=[Edge(0,0,tuple(sign*np.eye(3,dtype=int)[d]),rates[d],'analytic') for d in range(3) for sign in [-1,1]]
                n=Network([[0,0,0]],np.eye(3),edges,'synthetic',True,'synthetic').supercell(repeats)
                values=[]
                for seed in range(12):
                    t=simulate(n,initialize_occupancy(len(n.fractional_sites),1,seed),events=6000,equilibration_events=50,seed=seed)
                    values.append(np.diag(block_diffusion(t,blocks=30)['D_charge_tensor_m2_s']))
                estimate=np.mean(values,axis=0); estimates.append(estimate)
                np.testing.assert_allclose(estimate,np.array(rates)*1e-20,rtol=.25,atol=0)
            np.testing.assert_allclose(estimates[0],estimates[1],rtol=.3,atol=0)
