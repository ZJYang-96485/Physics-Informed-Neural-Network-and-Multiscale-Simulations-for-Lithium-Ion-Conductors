"""Scientific-output/provenance gates for the completed bounded22B study."""
import sys,json,unittest,io
sys.dont_write_bytecode=True
import numpy as np,pandas as pd
from preflight import OUT,ROOT,A,verify,sha,log

class Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=pd.read_csv(OUT/'pore_transport_results.csv');cls.protocol=json.loads((OUT/'physics_protocol_v1.json').read_text())
    def test_prior_checkpoints_unchanged(self):self.assertEqual(verify()['CP22A_manifest_rows_verified'],108)
    def test_all_scenarios_stay_in_one_condition(self):
        self.assertEqual(set(self.d.volume),{'binary_combined','three_phase_w001','three_phase_w099'});self.assertTrue(self.d.source_file.str.contains('1-uncal').all())
    def test_physical_normalization_bounds(self):
        d=self.d[self.d.accepted];self.assertTrue((d.factor>=0).all());self.assertTrue((d.factor<=d.coefficient_volume_mean+2e-5).all());self.assertTrue((d.tau_factor>=1-2e-5).all())
    def test_flux_energy_and_residual_gates(self):
        d=self.d[self.d.accepted];self.assertTrue((d.flux_balance_relative<=2e-5).all());self.assertTrue((d.energy_flux_relative<=2e-5).all());self.assertTrue((d.concentration_min>=-1e-7).all());self.assertTrue((d.concentration_max<=1+1e-7).all())
    def test_rejected_tolerance_diagnostics_remain_visible(self):
        bad=self.d[~self.d.accepted];self.assertEqual(len(bad),3);self.assertTrue(bad.purpose.eq('solver_tolerance').all());self.assertTrue(bad.rtol.eq(1e-5).all());self.assertTrue((bad.flux_balance_relative>2e-5).all())
    def test_primary_results_accepted(self):
        p=pd.read_csv(OUT/'primary_directional_factors.csv');self.assertEqual(len(p),6);self.assertTrue(p.accepted.all());self.assertTrue(p.native_ROI_vox.eq(96).all())
    def test_source_files_and_ROI_hash_provenance(self):
        for name,d in self.d.groupby('source_file'):
            self.assertEqual(d.source_sha256.nunique(),1);self.assertEqual(sha(ROOT/name),d.source_sha256.iloc[0])
        self.assertTrue(self.d.mask_sha256.str.len().eq(64).all())
    def test_RVE_failure_is_not_hidden(self):
        s=json.loads((OUT/'pore_pilot_summary.json').read_text());g=pd.read_csv(OUT/'pore_convergence_gates.csv');self.assertFalse(s['RVE_all_tests_pass']);self.assertFalse(g[g.gate.str.startswith('RVE')].passed.all());self.assertFalse(s['full_native_volumes_solved'])
    def test_local_grid_gate_scope_and_size(self):
        g=self.d[self.d.purpose=='numerical_grid_refinement'];self.assertEqual(set(g.native_ROI_vox),{32});self.assertEqual(set(g.numerical_refinement),{1,2,3});np.testing.assert_allclose(g.physical_ROI_um,32*.398)
    def test_numerical_resource_bounds(self):
        s=json.loads((OUT/'pore_pilot_summary.json').read_text());self.assertLess(s['solver_seconds'],self.protocol['bounds']['max_solver_seconds_total']);self.assertLessEqual(self.d.unknowns.max(),self.protocol['bounds']['max_linear_unknowns']);self.assertLessEqual(self.d.seconds.max(),90)
    def test_reconstruction_registration_and_unrelated_crop_separation(self):
        r=json.loads((OUT/'reconstruction_registration_audit.json').read_text());self.assertTrue(r['active_material_mask_identical']);self.assertEqual(r['active_material_mismatched_voxels'],0);self.assertFalse(r['existing_binary_vs_three_phase_registered'])
    def test_atomic_gate_has_no_mobility_substitute(self):
        s=json.loads((OUT/'atomic_feasibility_summary.json').read_text());self.assertFalse(s['physical_kinetic_gates_pass']);self.assertIsNone(s['material_mobility_target']);self.assertFalse(s['real_material_KMC_executed']);self.assertEqual(s['accepted_rates'],0)
    def test_actual_source_atom_and_carrier_counts(self):
        a=pd.read_csv(OUT/'atomic_source_path_audit.csv');self.assertTrue(a.atom_count.eq(127).all());self.assertTrue(a.Li_count.eq(31).all());np.testing.assert_allclose(a.original_DFT_range_eV,a.recomputed_profile_range_eV,rtol=0,atol=1e-8)
    def test_atomic_exact_reference_not_symmetry_rate(self):
        d=pd.read_csv(OUT/'atomic_network_completeness.csv');self.assertTrue(d.accepted_rates.eq(0).all());self.assertTrue(d.exact_reference_winding_dimension.eq(0).all());self.assertTrue(d.accepted_node_G.eq(0).all());self.assertTrue((d.exact_archived_directed_references<d.candidate_directed_events).all())
    def test_no_IPF_inversion_or_false_orientation(self):
        s=json.loads((OUT/'orientation_feasibility.json').read_text());self.assertFalse(s['indexing_attempted']);self.assertFalse(s['rendered_IPF_inversion_performed']);self.assertFalse(s['full_EBSD_archive_downloaded']);self.assertFalse(s['new_indexing_dependencies_installed'])
    def test_PFM_and_particle_material_parameters_missing(self):
        p=json.loads((OUT/'particle_transport_spec_v1.json').read_text());self.assertIsNone(p['material_tensor']);self.assertIsNone(p['grain_orientation_field']);self.assertIsNone(p['grain_boundary_parameters']);self.assertFalse(json.loads((OUT/'PFM_interface_v1.json').read_text())['solver_built'])
    def test_molar_flux_dimensional_consistency(self):
        # Exponent order:mol,J,m,s. M times grad(mu) must be mol/(m2*s).
        M=np.array([2,-1,-1,-1]);grad_mu=np.array([-1,1,-1,0]);np.testing.assert_array_equal(M+grad_mu,[1,0,-2,-1]);np.testing.assert_array_equal(M+grad_mu+[0,0,-1,0],[1,0,-3,-1])
    def test_PFM_coefficient_dimensions(self):
        np.testing.assert_array_equal(np.array([0,-1,3,-1])+[0,1,-3,0],[0,0,0,-1]);np.testing.assert_array_equal(np.array([-2,1,5,0])+2*np.array([1,0,-4,0]),[0,1,-3,0])
    def test_contract_quantities_and_interfaces_not_pooled(self):
        q=pd.read_csv(OUT/'quantity_contract_v1.csv');self.assertTrue(q.quantity.is_unique);self.assertIn('chemical_diffusion',set(q.quantity));self.assertIn('pore_effective_factor',set(q.quantity));self.assertEqual(len(pd.read_csv(OUT/'scale_coupling_contract_v1.csv')),8);self.assertEqual(json.loads((OUT/'scientific_assessment_summary.json').read_text())['new_ML_training_rows'],0)
    def test_independent_linear_reference_agrees(self):
        d=pd.read_csv(OUT/'independent_linear_solver_check.csv');self.assertTrue(d.both_numerically_accepted.all());self.assertLess(d.absolute_difference.max(),1e-8)
    def test_whole_volume_phase_counts_and_clearance_censoring(self):
        g=pd.read_csv(OUT/'geometry_phase_connectivity.csv')
        for name,d in g.groupby('volume'):
            pure=d[d.phase.isin(['AM','segmented_pore','reconstructed_CBD','combined_pore_CBD'])];self.assertAlmostEqual(pure.accessible_fraction.sum(),1,places=10)
        d=pd.read_csv(OUT/'geometry_distance_summary.csv');self.assertTrue(d.boundary_uncensored_fraction.eq(1).all())
    def test_required_reports_figures_and_contracts_exist(self):
        self.assertEqual(len(list(OUT.glob('Checkpoint22B_*.md'))),8);self.assertEqual(len(list((OUT/'figures').glob('*.png'))),4);self.assertEqual(len(list((OUT/'figures').glob('*.svg'))),4)

def run():
    stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Integration));(OUT/'integration_test_log.txt').write_text(stream.getvalue());s=dict(tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),successful=r.wasSuccessful());(OUT/'integration_test_results.json').write_text(json.dumps(s,indent=2)+'\n');log('integration_tests',**s);print(json.dumps(s));return r.wasSuccessful()
if __name__=='__main__':sys.exit(0 if run() else 1)
