"""Independent data-contract, geometry, leakage and preservation checks for CP22K."""
import ast,io,re,unittest,importlib.util
import numpy as np,pandas as pd
from pymatgen.core import Structure,Composition
from common import *
from run_study import verify_stages
environment()
SELECTED={'LMSO','LFP','LCO','NFP_O','NVP'}
def csv(name):return pd.read_csv(OUT/name)
def decode(d):
    if 'lattice' in d:return Structure.from_dict(d)
    return Structure(d['lattice_mat'],d['elements'],d['coords'],coords_are_cartesian=d.get('cartesian',False),to_unit_cell=False)

class StudyChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths=csv('DFT_LiNa_path_inventory.csv')
        cls.raw={f'Devi2025:{r["jid"]}':r for r in js(R/'Checkpoint20A/XGBoost/sources/devi2025_original_619.json')}

    def test_source_populations_and_units(self):
        p=self.paths
        self.assertEqual(len(p),2119);self.assertTrue(p.source_record_id.is_unique)
        self.assertEqual(p.source.value_counts().to_dict(),{'LiTraj_DFT':1681,'Devi2025_literature':284,'FPDeErr_quarantined':154})
        self.assertEqual(p[p.source=='Devi2025_literature'].mobile_ion.value_counts().to_dict(),{'Li':175,'Na':109})
        self.assertEqual(p[p.source=='FPDeErr_quarantined'].mobile_ion.value_counts().to_dict(),{'Li':109,'Na':45})
        self.assertFalse(p.rigorously_converged_transition_state_verified.any())
        self.assertFalse(p.cross_source_phase_or_path_match_verified.any())
        self.assertTrue(p.original_target_unchanged.all())
        counts=csv('authoritative_population_counts.csv');self.assertFalse(counts.sum_across_populations_valid.any())
        self.assertEqual(len(csv('complete_LiNa_cathode_candidate_inventory.csv')),16223)
        self.assertFalse(csv('complete_LiNa_cathode_candidate_inventory.csv').new_training_admission.any())
        self.assertFalse(csv('nominal_material_system_inventory.csv').experimentally_certified_independence.any())

    def test_unchanged_labels_against_separate_original_sources(self):
        p=self.paths.set_index('source_record_id')
        for sid in p.index[p.source=='Devi2025_literature']:
            self.assertAlmostEqual(float(p.loc[sid,'target_eV']),float(self.raw[sid]['target']),places=12)
        m=pd.read_csv(C21/'Data/LiTraj_Path_Manifest.csv').set_index('source_record_id')
        np.testing.assert_allclose(p.loc[m.index,'target_eV'],m.em_dft,atol=1e-12,rtol=0)
        fp=pd.read_csv(E/'DFT_target_reconstruction.csv').set_index('source_record_id')
        np.testing.assert_allclose(p.loc[fp.index,'target_eV'],fp.profile_range_eV,atol=1e-12,rtol=0)

    def test_archive_recount_and_lower_fidelity_separation(self):
        a=csv('DFT_archive_recount.csv');self.assertEqual(len(a),1681)
        self.assertEqual(a.DFT_images.value_counts().to_dict(),{5:1253,7:428})
        self.assertTrue(a.initial_images.eq(a.DFT_images).all())
        self.assertTrue(a.serialized_energy_count.eq(a.DFT_images).all())
        self.assertLess(a.source_range_minus_unchanged_label_eV.abs().max(),1e-9)
        self.assertEqual(int(a.internal_minimum.sum()),262)
        b=csv('BVEL_parent_crystal_inventory.csv');self.assertEqual(len(b),12807);self.assertTrue(b.material_id.is_unique)
        low=csv('BVSE_path_inventory.csv.gz')
        self.assertEqual(low.source.value_counts().to_dict(),{'LiTraj_optimized_BVSE122k':122421,'LiTraj_original_paired_BVSE':1681})
        self.assertFalse(set(low.material_id)-set(b.material_id))
        self.assertEqual(low[low.source=='LiTraj_optimized_BVSE122k'].material_id.nunique(),11290)
        self.assertTrue(low.mobile_ion.eq('Li').all())

    def test_frozen_cathode_membership_and_historical_flags(self):
        old=pd.read_csv(C21/'Data/Cathode_Physics_Features_radius_v2.csv').set_index('source_record_id')
        p=self.paths[self.paths.frozen_provisional_cathode].set_index('source_record_id')
        self.assertEqual(set(p.index),set(old.index));self.assertEqual(len(p),61)
        np.testing.assert_allclose(p.loc[old.index,'target_eV'],old.migration_barrier_eV,rtol=0,atol=1e-12)
        dev=self.paths[self.paths.source=='Devi2025_literature']
        self.assertEqual(dev.source_role.value_counts().sort_values().tolist(),[54,71,159])
        h=js(OUT/'historical_audit_summary.json')
        self.assertEqual((h['original_71_actual_rows'],h['current_61_actual_rows'],h['historical_rows_newly_removed']),(71,61,0))
        self.assertIn('unresolved',h['publication_619_snapshot_discrepancy'])
        self.assertIn('unresolved',h['publication_867_snapshot_discrepancy'])

    def test_selected_portfolio_and_no_fabricated_Na_paths(self):
        c=csv('candidate_discovery_12_systems.csv')
        self.assertEqual(len(c),12);self.assertEqual(set(c[c.selected].candidate_id),SELECTED)
        self.assertEqual(set(c[c.selected].mobile_ion),{'Li','Na'})
        self.assertEqual(c[c.selected].family.nunique(),4)
        n=c.set_index('candidate_id').loc['NVP']
        self.assertEqual(n.local_DFT_paths,0);self.assertEqual(n.locally_available_endpoint_pairs,0)
        self.assertEqual(n.verified_transition_states,0)
        self.assertFalse(c.coordinate_blocks_are_independent_material_count.any())
        self.assertFalse(c.BVEL_formula_match_is_phase_certificate.any())

    def test_FP_full_comparison_and_quarantine(self):
        c=csv('FP_formula_only_comparisons.csv')
        self.assertEqual(len(c),154*12);self.assertEqual(c.source_record_id.nunique(),154)
        self.assertTrue(c.quarantine_status_unchanged.all());self.assertFalse(c.new_training_admission.any())
        self.assertFalse(c.exact_phase_or_path_match.any())
        leads=c[c.mobile_ion_match & c.full_composition_match & c.host_composition_match]
        self.assertEqual(leads[['candidate_id','source_record_id']].values.tolist(),[['LVP','FPDeErr2026:99619|1']])
        self.assertFalse(leads.candidate_id.isin(SELECTED).any())

    def test_selected_structure_copies_against_original_coordinates(self):
        registry=csv('structural_provenance_registry.csv');self.assertEqual(len(registry),30)
        prepared={r['source_record_id']:r for r in js(C21/'Data/independent_endpoint_inputs_v1.json')['records']}
        for row in registry.itertuples():
            path=OUT/row.new_structure_file;self.assertEqual(sha(path),row.sha256)
            a=Structure.from_dict(js(path))
            src=self.raw[row.source_record_id]['structure_'+('ini' if row.endpoint=='initial' else 'fin')] if row.source_record_id.startswith('Devi') else prepared[row.source_record_id][row.endpoint]
            b=decode(src)
            self.assertEqual(a.species,b.species)
            np.testing.assert_allclose(a.lattice.matrix,b.lattice.matrix,atol=1e-12,rtol=0)
            np.testing.assert_allclose(a.cart_coords,b.cart_coords,atol=1e-10,rtol=0)
        self.assertFalse(registry.copy_is_new_relaxation.any());self.assertFalse(registry.target_peak_used_as_input.any())

    def test_independent_periodic_geometry_and_coordination(self):
        g=csv('candidate_endpoint_geometry.csv');self.assertEqual(len(g),120)
        self.assertTrue(g.PBC_search_complete.all());self.assertLess(g.maximum_PBC_comparison_error_A.max(),5e-10)
        registry=csv('structural_provenance_registry.csv')
        lookup=g.set_index(['source_record_id','endpoint'])
        for row in registry.itertuples():
            s=Structure.from_dict(js(OUT/row.new_structure_file));v=lookup.loc[(row.source_record_id,row.endpoint)]
            matrix=s.distance_matrix;np.fill_diagonal(matrix,np.inf)
            self.assertAlmostEqual(float(matrix.min()),v.min_interatomic_distance_A,places=9)
            if pd.notna(v.mover_index):
                mover=int(v.mover_index)
                oxygen=[i for i,a in enumerate(s) if a.specie.symbol=='O']
                self.assertAlmostEqual(float(matrix[mover,oxygen].min()),v.nearest_mover_O_A,places=9)
                for cut,col in [(2.5,'O_CN_2p5A'),(3.,'O_CN_3p0A'),(3.5,'O_CN_3p5A')]:
                    # Enumerates all images in a sphere, not just unique atom indices.
                    count=sum(n.specie.symbol=='O' for n in s.get_sites_in_sphere(s[mover].coords,cut,include_index=True) if n.index!=mover or n.nn_distance>1e-9)
                    self.assertEqual(count,v[col])
        lco=g[g.candidate_id.eq('LCO')]
        self.assertTrue(lco.mover_index.isna().all());self.assertTrue(lco.nearest_mover_O_A.isna().all())

    def test_NAMP_issue_reproduced_directly_from_raw_structures(self):
        g=csv('candidate_endpoint_geometry.csv');n=g[g.candidate_id.eq('NAMP')]
        self.assertEqual(len(n),6)
        self.assertFalse(n.host_stoichiometry_matches_named_family.any())
        for sid in ['Devi2025:208','Devi2025:252','Devi2025:420']:
            for endpoint,key in [('initial','structure_ini'),('final','structure_fin')]:
                s=decode(self.raw[sid][key]);self.assertAlmostEqual(s.composition['P']/s.composition['O'],.375)
                mat=s.distance_matrix;np.fill_diagonal(mat,np.inf)
                i,j=np.unravel_index(mat.argmin(),mat.shape)
                self.assertEqual((s[i].specie.symbol,s[j].specie.symbol),('P','P'))
                self.assertTrue(.014<mat[i,j]<.0144)
        q=csv('source_integrity_findings.csv')
        self.assertFalse(q.original_label_modified.any());self.assertFalse(q.previous_training_population_modified.any())

    def test_host_leads_never_promoted_to_exact_path(self):
        h=csv('BVEL_literature_host_crosswalk.csv')
        self.assertFalse(h.admissible_paired_DFT_BVSE_label.any())
        self.assertFalse(h.exact_migration_endpoints_and_image_match.any())
        matched=h[h.host_coordinate_match]
        self.assertTrue(((matched.candidate_id=='LFP') & (matched.BVEL_material_id=='mp-19017')).any())
        self.assertTrue(((matched.candidate_id=='LCO') & (matched.BVEL_material_id=='mp-22526')).any())

    def test_feature_absence_and_leakage_contract(self):
        f=csv('feature_availability_and_leakage_registry.csv');self.assertEqual(len(f),28)
        self.assertEqual(int(f.available_from_equilibrium_crystal_alone.sum()),6)
        self.assertFalse(f.target_NEB_transition_state_required.any())
        self.assertEqual(f[f.independent_low_fidelity_path_required].feature_name.tolist(),['BVSE_input_eV'])
        c=csv('cross_material_representation_readiness.csv');self.assertEqual(len(c),10)
        self.assertTrue(c[c.records==0].complete_scalar_pct.isna().all())
        supported=c[c.records>0].set_index(['candidate_id','population'])
        self.assertEqual(len(supported),2)
        self.assertEqual(supported.loc[('LMSO','B_general_Li_DFT'),'complete_27_scalar_rows'],4)
        self.assertEqual(supported.loc[('LMSO','B_general_Li_DFT'),'coordinate_or_conservative_groups'],3)
        self.assertEqual(supported.loc[('NFP_O','A_frozen_provisional_cathodes'),'complete_27_scalar_rows'],1)
        self.assertFalse(c.AIGINN_encoding_is_model_validation.any())

    def test_strict_group_purging_and_cross_ion_feasibility(self):
        g=csv('current_cathode_validation_units.csv');self.assertEqual(sorted(g.paths),[3,5,6,47])
        s=csv('generalization_partition_feasibility.csv')
        self.assertFalse(s.model_trained.any());self.assertFalse(s.predictive_performance_reported.any())
        self.assertTrue(s[s.population=='A'].source_paper_overlap_count.eq(0).all())
        # B contains one source paper: populated within-source partitions cannot
        # be described as independent paper-domain validation.
        nonempty_B=s[(s.population=='B') & (s.train_paths>0) & (s.test_paths>0)]
        self.assertTrue(nonempty_B.source_paper_overlap_count.eq(1).all())
        p=s[(s.population=='A') & s.validation_question.eq('cross_ion')].set_index('heldout_unit')
        self.assertEqual(p.loc['Na',['train_paths','test_paths','purged_related_paths','train_blocking_groups']].tolist(),[6,33,22,1])
        self.assertEqual(p.loc['Li',['train_paths','test_paths','purged_related_paths','train_blocking_groups']].tolist(),[8,28,25,2])
        b=s[(s.population=='B') & s.validation_question.eq('cross_ion')].set_index('heldout_unit')
        self.assertEqual(b.loc['Na','test_paths'],0);self.assertEqual(b.loc['Li','train_paths'],0)
        material=s[(s.population=='B') & s.validation_question.eq('leave_one_nominal_material_out') & s.heldout_unit.eq('LMSO')]
        self.assertEqual(material.test_paths.tolist(),[4]);self.assertEqual(material.test_blocking_groups.tolist(),[3])
        members=csv('selected_partition_membership.csv.gz')
        for _,part in members.groupby(['population','validation_question','heldout_unit']):
            self.assertFalse(set(part[part.partition=='train'].blocking_group)&set(part[part.partition=='test'].blocking_group))

    def test_primary_literature_and_typed_experiments(self):
        r=csv('literature_evidence_registry.csv');self.assertEqual(len(r),34)
        self.assertTrue(r.doi.is_unique);self.assertEqual(int(r.original_research.sum()),33)
        self.assertFalse(r.full_original_text_copied.any());self.assertFalse(r.new_training_label.any())
        for cid in SELECTED:
            primary=r[r.original_research & r.candidate_ids.str.split(';').apply(lambda x:cid in x)]
            self.assertGreaterEqual(len(primary),3,cid)
        e=csv('experimental_transport_evidence.csv');self.assertEqual(len(e),8)
        self.assertFalse(e.ionic_conductivity_label.any());self.assertFalse(e.new_training_eligible.any())
        self.assertFalse(e.matched_local_atomistic_specimen.any())
        self.assertTrue(e[e.candidate_id.isin(['LMSO','NVP'])].temperature_K.isna().all())
        self.assertEqual(len(e[e.quantity=='tracer-diffusion activation enthalpy']),2)
        self.assertTrue(set(e.doi)<=set(r.doi))

    def test_microstructure_and_RVE_NO_GO_preserved(self):
        m=js(OUT/'microstructure_readiness_decision.json')
        self.assertTrue(m['inherited_RVE_decision'].startswith('NO-GO'))
        self.assertEqual(m['exact_new_atomic_particle_electrode_tuples'],0)
        self.assertFalse(m['representative_whole_electrode_coefficient'])
        self.assertFalse(m['multiplying_NLR_pore_factor_by_unrelated_cathode_hop_barrier_allowed'])
        old=OUT.parent/'22C_RVE_Qualification'/'RVE_acceptance_gates.csv'
        # Locate the inherited file from the completed microstructure stage, not a guessed directory.
        inputs=js(OUT/'stage_state.json')['05_microstructure_linkage_audit']['input_hashes']
        old=next(Path(p) for p in inputs if Path(p).name=='RVE_acceptance_gates.csv')
        pd.testing.assert_frame_equal(csv('preserved_RVE_gate_context.csv'),pd.read_csv(old))
        c=csv('microstructure_integration_by_material.csv').set_index('candidate_id')
        self.assertEqual(c.loc['LFP','local_catalogue_scans'],6);self.assertEqual(c.loc['LCO','local_catalogue_scans'],5)
        self.assertFalse(c.exact_atomic_particle_electrode_transport_tuple.any())

    def test_transparent_scorecard_and_research_boundaries(self):
        score=csv('material_selection_scorecard.csv');self.assertEqual(len(score),50)
        self.assertEqual(score.groupby('candidate_id').criterion.nunique().tolist(),[10]*5)
        self.assertTrue(score.numeric_weight.isna().all());self.assertTrue(score.composite_score.isna().all())
        d=js(OUT/'generalization_readiness_decision.json')
        self.assertEqual(d['new_model_fits'],0);self.assertEqual(d['new_model_inference'],0)
        self.assertFalse(d['B_has_Na_transfer_validation']);self.assertFalse(d['PINN_or_transport_equation_enforcement_claim'])

    def test_static_code_has_no_model_or_physical_execution(self):
        forbidden={'torch','xgboost','sklearn','gpytorch','jax','tensorflow','requests','urllib','fairchem'}
        badcalls={'predict','predict_proba','fit_transform','load_model','get_potential_energy','get_forces','optimize','minimize'}
        for file in OUT.glob('*.py'):
            tree=ast.parse(file.read_text(),filename=file.name)
            for node in ast.walk(tree):
                if isinstance(node,(ast.Import,ast.ImportFrom)):
                    modules=[a.name for a in node.names] if isinstance(node,ast.Import) else [node.module or '']
                    self.assertFalse({s.split('.')[0] for s in modules}&forbidden,file.name)
                if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute):
                    self.assertNotIn(node.func.attr,badcalls,file.name)
                    if node.func.attr=='fit':
                        self.assertIn(file.name,{'inventory.py','candidates.py'})
                        self.assertIsInstance(node.func.value,ast.Name)
                        self.assertEqual(node.func.value.id,'matcher')
        # No unqualified execution of previous checkpoint scripts or model entry points.
        self.assertFalse(js(OUT/'preservation_baseline.json')['prior_checkpoint_mains_executed'])

    def test_review_notebook_executed_without_errors(self):
        import nbformat
        n=nbformat.read(OUT/'Checkpoint22K_Review.ipynb',as_version=4)
        code=[c for c in n.cells if c.cell_type=='code'];self.assertGreaterEqual(len(code),8)
        self.assertTrue(all(c.execution_count is not None for c in code))
        self.assertFalse([o for c in code for o in c.outputs if o.output_type=='error'])
        self.assertEqual(js(OUT/'notebook_execution.json')['code_cells'],len(code))
        self.assertEqual(n.metadata.model_fits,0);self.assertEqual(n.metadata.physical_calculations,0)

    def test_figures_and_resolved_report_links(self):
        review=js(OUT/'figure_review.json');self.assertEqual(len(review['figures']),3)
        for f in review['figures']:
            self.assertTrue(f['visually_reviewed']);self.assertEqual(f['status'],'pass')
            self.assertEqual(sha(OUT/f['path']),f['sha256'])
            self.assertTrue((OUT/f['path']).with_suffix('.svg').is_file())
        for p in OUT.rglob('*.md'):
            text=p.read_text()
            self.assertFalse(any(ord(c)<32 and c not in '\n\t' for c in text),p.name)
            for target in re.findall(r'\]\(([^)]+)\)',text):
                if target.startswith(('https://','http://','#')):continue
                self.assertTrue((p.parent/target.split('#')[0]).exists(),(p.name,target))

    def test_source_and_artifact_hash_manifests(self):
        for r in csv('source_provenance_manifest.csv').itertuples():
            self.assertEqual(sha(ROOT/r.path),r.sha256,r.path)
        for r in csv('artifact_provenance_manifest.csv').itertuples():
            # The preservation test refreshes this dated certificate during this
            # suite. finalize.py records its final hash after the suite finishes.
            if r.checkpoint_relative_path=='preservation_verification.json':continue
            self.assertEqual(sha(ROOT/r.path),r.sha256,r.path)
        self.assertEqual(len(verify_stages()),8)
        record=js(OUT/'stage_state.json')['02_candidate_geometry']
        self.assertEqual(sum(n.startswith('structures/') for n in record['output_hashes']),30)

    def test_historical_byte_preservation_and_git_head(self):
        result=preserve()
        self.assertEqual(result['protected_files'],43550)
        self.assertFalse(result['changed_prior_files']);self.assertFalse(result['outside_checkpoint_changes'])
        self.assertTrue(result['HEAD_unchanged'])

def main():
    tick=time.monotonic();log=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromTestCase(StudyChecks)
    # Existing focused geometric/identity regressions, without invoking previous checkpoint mains.
    sys.path.insert(0,str(ROOT))
    for name in ['test_checkpoint18_batch_periodic','test_checkpoint18_identifiers']:
        file=ROOT/'tests/transport'/f'{name}.py';spec=importlib.util.spec_from_file_location('cp22k_'+name,file)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(module))
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (OUT/'verification_test_log.txt').write_text(log.getvalue())
    dump('verification_tests.json',dict(verified_UTC=now(),status='passed' if result.wasSuccessful() else 'failed',
        tests_run=result.testsRun,failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),
        actual_seconds=time.monotonic()-tick,existing_geometry_identity_regressions=6,
        models_fitted=0,physical_jobs=0,log='verification_test_log.txt'))
    print(log.getvalue());raise SystemExit(0 if result.wasSuccessful() else 1)
if __name__=='__main__':main()
