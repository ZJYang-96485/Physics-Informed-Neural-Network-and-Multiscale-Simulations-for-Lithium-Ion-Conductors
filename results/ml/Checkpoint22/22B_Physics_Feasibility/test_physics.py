"""Small synthetic analytic/conservation checks;none are material predictions."""
import sys,unittest,json,io,time
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from pore_fvm import solve,assemble,rotate_tensor,connectivity
from preflight import OUT,ROOT,verify,log
sys.path.insert(0,str(ROOT))
from src.transport.checkpoint18_tst import HarmonicSpectrum,log_vineyard_prefactor,log_rate,barriers_from_kra,classical_vibrational_delta_G,detailed_balance_residual
from src.transport.checkpoint18_transport_ontology import charge_diffusion_to_mobility,scalarize_full_space,ConversionEvidence,chemical_to_charge

class ContinuumPhysics(unittest.TestCase):
    def test_homogeneous_all_axes_and_BCs(self):
        for axis in range(3):
            for bc in ['insulating','periodic']:
                r=solve(np.ones((7,8,9)),axis,bc);self.assertTrue(r['accepted']);self.assertAlmostEqual(r['factor'],1,places=10);self.assertAlmostEqual(r['tau_factor'],1,places=10)
    def test_straight_channel_has_porosity_factor_and_unit_tortuosity(self):
        k=np.zeros((12,9,8));k[:,2:5,3:5]=1;r=solve(k,0);self.assertTrue(r['accepted']);self.assertAlmostEqual(r['factor'],k.mean(),places=10);self.assertAlmostEqual(r['tau_factor'],1,places=10)
    def test_series_layers_harmonic_and_parallel_arithmetic(self):
        k=np.ones((8,9,10));k[:,:,5:]=.2
        self.assertAlmostEqual(solve(k,2,rtol=1e-11)['factor'],1/(.5+.5/.2),places=9)
        self.assertAlmostEqual(solve(k,0)['factor'],float(k.mean()),places=10)
    def test_solid_plane_blocks_exactly(self):
        k=np.ones((8,9,10));k[:,:,5]=0;r=solve(k,2);self.assertEqual(r['factor'],0);self.assertEqual(r['status'],'disconnected_exact_zero');self.assertIsNone(r['tau_factor'])
    def test_empty_phase_is_not_failed_cg(self):
        r=solve(np.zeros((3,4,5)),1);self.assertEqual(r['factor'],0);self.assertTrue(r['accepted'])
    def test_disconnected_reservoir_pockets_carry_no_current(self):
        k=np.zeros((12,9,8));k[:,2:5,3:5]=1;k[:2,7,1]=1;k[-2:,7,1]=1
        r=solve(k,0);self.assertAlmostEqual(r['factor'],6/72,places=10);self.assertGreater(r['total_accessible_fraction'],r['spanning_fraction'])
    def test_periodic_seam_connectivity_is_handled(self):
        k=np.zeros((4,3,2));k[:2,0,:]=1;k[1:,2,:]=1
        self.assertEqual(solve(k,0,'insulating')['factor'],0);self.assertGreater(solve(k,0,'periodic')['factor'],0)
    def test_matrix_is_symmetric_and_positive(self):
        rng=np.random.default_rng(22);k=(rng.random((7,8,9))>.25).astype(float);s,_=assemble(k,2);self.assertLess(abs(s['A']-s['A'].T).max(),1e-14);self.assertGreater(np.linalg.eigvalsh(s['A'].toarray()).min(),0)
    def test_independent_direct_linear_solver(self):
        rng=np.random.default_rng(44);k=(rng.random((8,9,10))>.3).astype(float)
        a=solve(k,2,rtol=1e-11);b=solve(k,2,direct=True);self.assertTrue(a['accepted'] and b['accepted']);self.assertAlmostEqual(a['factor']/b['factor'],1,places=8)
    def test_conservation_energy_and_maximum_principle(self):
        rng=np.random.default_rng(33);r=solve((rng.random((9,10,11))>.3).astype(float),1,rtol=1e-10)
        self.assertTrue(r['accepted']);self.assertLess(r['flux_balance_relative'],1e-7);self.assertLess(r['energy_flux_relative'],1e-7);self.assertGreaterEqual(r['concentration_min'],-1e-8);self.assertLessEqual(r['concentration_max'],1+1e-8)
    def test_conductance_scaling(self):
        k=np.ones((5,6,7));k[1:3,1:4,2:5]=0
        a=solve(k,0,rtol=1e-11);b=solve(7*k,0,rtol=1e-11);self.assertAlmostEqual(b['factor']/a['factor'],7,places=8)
    def test_solid_added_cannot_increase_conductance(self):
        k=np.ones((6,7,8));a=solve(k,0);k[2:4,:4,:4]=0;b=solve(k,0);self.assertLess(b['factor'],a['factor'])
    def test_unknown_budget_and_invalid_coefficients(self):
        for bad in [np.full((2,3,4),np.nan),-np.ones((2,3,4)),np.ones((3,4))]:
            with self.assertRaises(ValueError):solve(bad,0)
        with self.assertRaises(ValueError):solve(np.ones((4,5,6)),0,max_unknowns=10)
    def test_nonconverged_solution_is_not_accepted(self):
        rng=np.random.default_rng(5);r=solve((rng.random((10,11,12))>.3).astype(float),2,maxiter=1,rtol=1e-14);self.assertFalse(r['accepted']);self.assertEqual(r['status'],'not_accepted_numerically')
    def test_thin_cell_half_boundary_resistance(self):
        self.assertAlmostEqual(solve(np.ones((1,7,8)),0)['factor'],1,places=12)

class ParticleAndAtomicContracts(unittest.TestCase):
    def test_anisotropic_tensor_rotation_and_eigenvalues(self):
        D=np.diag([1e-12,3e-12,0.]);angle=.73;R=np.array([[np.cos(angle),-np.sin(angle),0],[np.sin(angle),np.cos(angle),0],[0,0,1]])
        out=rotate_tensor(D,R);np.testing.assert_allclose(np.linalg.eigvalsh(out),np.linalg.eigvalsh(D),atol=1e-27);self.assertAlmostEqual(out.trace()/D.trace(),1,places=14)
    def test_rotation_rejects_reflection_and_nonPSD(self):
        with self.assertRaises(ValueError):rotate_tensor(np.eye(3),np.diag([-1,1,1]))
        with self.assertRaises(ValueError):rotate_tensor(np.diag([1e-20,-1e-22,0]),np.eye(3))
    def test_Haven_and_chemical_diffusion_not_assumed(self):
        e=ConversionEvidence(True,True,True,True,True,'synthetic matched test')
        with self.assertRaises(ValueError):chemical_to_charge(1e-12,e)
    def test_mobility_units_and_blocked_direction(self):
        D=np.diag([1e-12,2e-12,0]);mu=charge_diffusion_to_mobility(D,300);self.assertEqual(mu[2,2],0);self.assertAlmostEqual(scalarize_full_space(mu)['mobility_cm2_Vs'],np.trace(mu)/3)
    def test_existing_TST_detailed_balance_identity(self):
        i=HarmonicSpectrum([2.,3.,4.],'THz','synthetic same atoms',True);j=HarmonicSpectrum([1.5,2.5,3.5],'THz','synthetic same atoms',True);ts=HarmonicSpectrum([-1.,2.,3.],'THz','synthetic same atoms',True);T=400;dE=.08;f,b=barriers_from_kra(.4,dE)
        forward=log_rate(f,T,log_vineyard_prefactor(i,ts));reverse=log_rate(b,T,log_vineyard_prefactor(j,ts));dG=dE+classical_vibrational_delta_G(i,j,T);self.assertLess(abs(detailed_balance_residual(forward,reverse,dG,T)),1e-12)

def run():
    verify();stream=io.StringIO();start=time.monotonic();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]));(OUT/'new_physics_test_log.txt').write_text(stream.getvalue());result=dict(tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),successful=r.wasSuccessful(),seconds=time.monotonic()-start,synthetic_only=True);(OUT/'new_physics_tests.json').write_text(json.dumps(result,indent=2)+'\n');log('new_numerical_tests',**result);print(json.dumps(result));return r.wasSuccessful()
if __name__=='__main__':sys.exit(0 if run() else 1)
