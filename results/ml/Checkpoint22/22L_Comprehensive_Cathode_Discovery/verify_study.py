"""Integrity, target, overlap and reproducibility checks; no fitting or inference."""
import ast,io,re,unittest,itertools
import numpy as np,pandas as pd
from common import *
from portfolio import BASE
from run_study import verify_stages
environment();sys.path.insert(0,str(ROOT))

def csv(n):return pd.read_csv(OUT/n)

class Integrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths=csv('DFT_LiNa_path_inventory.csv')
        cls.pred=csv('candidate_predictions_per_model_seed.csv')
        cls.short=csv('fifteen_material_shortlist.csv')
        cls.obs=csv('literature_extracted_observations.csv')

    def test_01_populations_remain_source_typed(self):
        p=self.paths
        self.assertEqual(len(p),2119)
        self.assertEqual(sorted(p.groupby('source').size()),[154,284,1681])
        source=p[p.source.eq('Devi2025_literature')]
        self.assertEqual(source.mobile_ion.value_counts().to_dict(),{'Li':175,'Na':109})
        self.assertTrue(p.original_target_unchanged.all())
        self.assertFalse(p.cross_source_phase_or_path_match_verified.any())

    def test_02_raw_profiles_and_energy_conventions(self):
        r=csv('DFT_archive_recount.csv')
        self.assertEqual(r.DFT_images.value_counts().to_dict(),{5:1253,7:428})
        self.assertEqual(int(r.internal_minimum.sum()),262)
        self.assertLess(r.source_range_minus_unchanged_label_eV.abs().max(),1e-9)
        self.assertFalse(r.rigorous_saddle_convergence_verified.any())
        self.assertTrue((r.initial_images==r.DFT_images).all())

    def test_03_profile_labels_equal_frozen_manifest(self):
        old=pd.read_csv(C21/'Data/LiTraj_Path_Manifest.csv').set_index('source_record_id')
        new=self.paths[self.paths.source.eq('LiTraj_DFT')].set_index('source_record_id')
        np.testing.assert_allclose(new.loc[old.index].target_eV,old.DFT_original_profile_range_eV,atol=1e-12,rtol=0)

    def test_04_BVSE_counting_units_are_not_pooled(self):
        c=js(OUT/'counting_contract.json')
        self.assertEqual([c[k] for k in ['known_parent_BVSE_source_inputs','optimized_BVSE_paths','original_DFT_paired_preconditioners','BVEL_crystal_threshold_frames']],
                         [14525,122421,1681,12807])
        d=csv('BVSE_known_parent_source_input_audit.csv')
        self.assertEqual(len(d),14525)
        for n in ['source_frame_is_complete_optimized_path','paired_C_scalar_substitution_permitted','optimized_BVSE_DFT_path_equivalence_verified']:
            self.assertFalse(d[n].any())
        for n in ['cell_identity_verified','species_order_verified','unique_translation_cosets_verified','source_edge_Li_sites_verified']:
            self.assertTrue(d[n].all())

    def test_05_discovery_is_broad_and_not_cathode_certification(self):
        self.assertEqual(len(csv('complete_computational_material_inventory.csv')),13033)
        self.assertEqual(len(csv('composition_redox_discovery_leads.csv')),10147)
        d=csv('expanded_candidate_discovery.csv')
        self.assertEqual(len(d),36);self.assertEqual(int(d.computational_lead.sum()),30)
        self.assertFalse(d.phase_formula_match_is_identity.any())
        self.assertTrue(d.independent_global_framework_count.isna().all())

    def test_06_composition_normalization_does_not_certify_phase(self):
        from discovery import key
        self.assertEqual(key('Li2Fe2P2O8','Li'),key('LiFePO4','Li'))
        self.assertEqual(key('LiNi0.5Mn1.5O4','Li'),key('Li2NiMn3O8','Li'))
        d=csv('expanded_candidate_discovery.csv').set_index('candidate_id')
        self.assertEqual(key(d.loc['NFP_O','formula'],'Na'),key(d.loc['NFP_M','formula'],'Na'))
        self.assertNotEqual(d.loc['NFP_O','phase_scope'],d.loc['NFP_M','phase_scope'])

    def test_07_portfolio_and_sensitivity(self):
        s=self.short
        self.assertEqual(s.candidate_id.tolist(),BASE)
        self.assertEqual(s.mobile_ion.value_counts().to_dict(),{'Li':11,'Na':4})
        self.assertEqual(s.family.nunique(),9)
        self.assertTrue(set(['LMSO','LFP','LCO','NFP_O','NVP'])<=set(BASE))
        d=js(OUT/'selection_decision.json');self.assertFalse(d['selection_used_prediction_magnitude'])
        score=csv('six_dimension_evidence_scorecard.csv')
        self.assertEqual(len(score),216)
        self.assertTrue(score.composite_score.isna().all() and score.numeric_weight.isna().all())
        ranks=csv('prioritization_sensitivity.csv')
        self.assertEqual(ranks.scenario.nunique(),3)
        self.assertTrue((ranks[ranks.candidate_id.eq('LMSO')].planning_rank==1).all())

    def test_08_NAMP_quarantine_is_raw_and_unmodified(self):
        q=csv('NAMP_structural_quarantine_manifest.csv')
        self.assertEqual(len(q),6);self.assertEqual(q.source_record_id.nunique(),3)
        np.testing.assert_allclose(q.actual_P_O,.375,atol=0,rtol=0)
        self.assertTrue(q.anomaly_present_before_our_processing.all() and q.matches_22K_minimum.all())
        self.assertFalse(q.automatic_repair.any() or q.training_or_inference_query_permitted.any())
        self.assertFalse(self.pred.candidate_id.eq('NAMP').any())

    def test_09_independent_periodic_search_for_NAMP_pairs(self):
        from pymatgen.core import Structure
        raw={f'Devi2025:{r["jid"]}':r for r in js(R/'Checkpoint20A/XGBoost/sources/devi2025_original_619.json')}
        for row in csv('NAMP_structural_quarantine_manifest.csv').itertuples():
            d=raw[row.source_record_id]['structure_ini' if row.endpoint=='initial' else 'structure_fin']
            self.assertEqual(hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest(),row.raw_structure_sha256)
            s=Structure(d['lattice_mat'],d['elements'],d['coords'],coords_are_cartesian=d.get('cartesian',False))
            i,j=[int(x.split(':')[0]) for x in row.pair.split('--')]
            self.assertEqual([s[i].specie.symbol,s[j].specie.symbol],['P','P'])
            cell=s.lattice.matrix;delta=s.frac_coords[j]-s.frac_coords[i];center=-np.rint(delta).astype(int)
            upper=np.linalg.norm((delta+center)@cell);sigma=np.linalg.svd(cell,compute_uv=False).min()
            radius=int(np.ceil(upper/sigma+np.sqrt(3)/2))
            shifts=np.array(list(itertools.product(range(-radius,radius+1),repeat=3)))+center
            robust=np.linalg.norm((delta+shifts)@cell,axis=1).min()
            self.assertAlmostEqual(robust,row.min_periodic_P_pair_A,places=10)

    def test_10_source_requests_preserve_atoms_and_exclude_targets(self):
        raw={f'Devi2025:{r["jid"]}':r for r in js(R/'Checkpoint20A/XGBoost/sources/devi2025_original_619.json')}
        requests=list((OUT/'requests').glob('*.json'));self.assertEqual(len(requests),14)
        for path in requests:
            sid=path.stem.replace('Devi2025_','Devi2025:');q=js(path)
            self.assertEqual(q['initial'],raw[sid]['structure_ini']);self.assertEqual(q['final'],raw[sid]['structure_fin'])
            self.assertFalse({'energy','target','target_eV','forces','em_dft','migration_barrier_eV'}&set(q))
            self.assertTrue(q['final_endpoint_independently_available'])
        d=csv('path_prediction_input_registry.csv')
        held=d[d.input_status.eq('UNSUPPORTED')]
        self.assertEqual(len(held),6)
        self.assertTrue(set(['LCO','LFSF'])<=set(held.candidate_id))

    def test_11_prospective_edges_preserve_22I_and_22J(self):
        from pymatgen.core import Structure
        d=csv('path_prediction_input_registry.csv');q=d[d.population.eq('22I_prospective_LMSO')]
        self.assertEqual(len(q),4);self.assertFalse(q.equilibrium_minimum_verified.any())
        f=pd.read_csv(I/'candidate_physical_features.csv').set_index('candidate_id')
        row=f.loc['CP22I_P18']
        edge_columns=[c for c in f if 'edge_length' in c]
        self.assertTrue(any(abs(float(row[c])-4.463)<.002 for c in edge_columns))
        request=js(ROOT/q[q.path_id.eq('CP22I_P18')].request_file.iloc[0])
        self.assertAlmostEqual(np.linalg.norm(request['specified_edge_vector_A']),4.463,delta=.002)
        self.assertTrue('zero' in q[q.path_id.eq('CP22I_P18')].source_path_information.iloc[0])
        self.assertEqual(js(OUT/'input_preparation_summary.json')['new_paths_generated'],0)

    def test_12_encoder_execution_and_convention(self):
        e=js(OUT/'encoder_execution.json');self.assertEqual(e['endpoint_structures'],28)
        self.assertEqual(e['backbone_updates'],0);self.assertEqual(e['new_encoder_fits'],0)
        self.assertEqual(sha(OUT/'encode_candidate.py'),sha(D/'encode_candidate.py'))
        self.assertIn('signed',e['representation'])
        requests=js(OUT/'legacy_A_encoder_requests.json')
        self.assertFalse(requests['target_labels_present']);self.assertEqual(len(requests['structures']),28)
        with np.load(OUT/'legacy_A_frozen_embeddings.npz') as z:
            self.assertEqual(len(z.files),14)
            self.assertTrue(all(np.isfinite(z[k]).all() and z[k].size==1024 for k in z.files))

    def test_13_DOI_registry_and_metadata(self):
        d=csv('literature_evidence_database.csv')
        self.assertEqual(len(d),66);self.assertEqual(d.doi.str.lower().nunique(),66)
        self.assertEqual(int(d.original_research.sum()),65)
        self.assertEqual(int(d.evidence_origin.str.startswith('CP22L').sum()),32)
        self.assertTrue(d.DOI_metadata_verified.all())
        self.assertFalse(d.fulltext_copied.any() or d.new_training_label.any())
        for r in csv('public_source_provenance.csv').itertuples():
            m=js(OUT/r.metadata_file);self.assertEqual(m['status'],'verified')
            self.assertEqual(m['doi_registered'].lower(),r.doi.lower())
            self.assertEqual(sha(OUT/r.metadata_file),r.sha256)

    def test_14_numeric_literature_is_typed_and_not_training(self):
        d=self.obs;self.assertEqual(len(d),28)
        self.assertFalse(d.new_training_eligible.any() or d.exact_local_structure_and_path_match.any() or d.independent_validation_ready.any())
        required=['paper_title','authors','journal','publication_year','doi','method','conditions','original_units','source_locator']
        self.assertFalse(d[required].isna().any().any())
        self.assertTrue(np.isfinite(d.value_low).all())
        bounded=d.relation.ne('greater than')
        self.assertTrue(np.isfinite(d.loc[bounded,'value_high']).all())
        self.assertTrue(d.loc[~bounded,'value_high'].isna().all())

    def test_15_conditions_are_not_invented(self):
        d=self.obs
        self.assertTrue(d[d.reference_id.eq('Amin2017LNMO')].temperature_K.isna().all())
        self.assertTrue((d[d.reference_id.eq('Flack2022')].temperature_K==700).all())
        md=d[d.reference_id.eq('Flack2022')]
        self.assertTrue(md['method'].str.contains('momentum redistribution',case=False).all())
        self.assertTrue(md.quantity.str.contains('shooter-assisted',case=False).all())
        self.assertTrue(md.conditions.str.contains('perturbs dynamics').all())
        local=d[d.reference_id.eq('Sugiyama2020LMP') & d.quantity.str.contains('self-diffusion')]
        self.assertEqual(local.temperature_K.tolist(),[300.0])

    def test_16_access_failure_does_not_admit_atomic_files(self):
        a=csv('primary_fulltext_access_audit.csv')
        self.assertEqual(len(a),5)
        self.assertEqual(js(OUT/'literature_research_summary.json')['original_new_atomic_path_files_admitted'],0)
        self.assertEqual(js(OUT/'NVP_pathway_recovery_assessment.json')['local_DFT_path_records'],0)

    def test_17_model_bundles_and_native_weights(self):
        r=csv('frozen_model_registry.csv');self.assertEqual(len(r),68)
        a=csv('frozen_model_artifacts.csv');self.assertEqual(len(a),134)
        self.assertEqual(a.model_id.nunique(),67)
        for row in a.itertuples():self.assertEqual(sha(ROOT/row.path),row.sha256)
        self.assertEqual(js(OUT/'existing_fusion_weight_audit.json')['neural_weight'],0)

    def test_18_GP_is_archived_only(self):
        self.assertFalse(self.pred.family.eq('GP').any())
        self.assertFalse(js(OUT/'GP_artifact_search.json')['posterior_found'])
        self.assertEqual(js(OUT/'inference_execution.json')['GP_new_inference'],0)
        d=csv('archived_GP_and_median_candidate_references.csv')
        self.assertTrue(d.execution_kind.eq('ARCHIVED_OOF_REFERENCE').all())

    def test_19_actual_inference_counts_and_scope(self):
        p=self.pred
        self.assertEqual(len(p),143);self.assertEqual(p.path_id.nunique(),25)
        self.assertEqual(p.candidate_id.nunique(),8)
        self.assertEqual(set(p.candidate_id)-set(BASE),{'LNP'})
        self.assertEqual(p[p.candidate_id.isin(BASE)].candidate_id.nunique(),7)
        self.assertEqual(int(csv('candidate_prediction_coverage_final.csv').actual_inference_executed.sum()),7)
        self.assertEqual(js(OUT/'inference_execution.json')['failed_calls'],0)

    def test_20_prediction_lineage(self):
        lineage=csv('inference_model_artifact_lineage.csv').set_index('model_id')
        for mid,part in self.pred.groupby('model_id'):
            row=lineage.loc[mid]
            self.assertEqual(sha(ROOT/row.state_file),row.state_sha256)
            self.assertEqual(sha(ROOT/row.predictor_file),row.predictor_sha256)
            self.assertTrue(part.model_state_sha256.eq(row.state_sha256).all())

    def test_21_finite_features_and_output_contract(self):
        p=self.pred
        self.assertTrue(p.all_required_features_complete.all())
        self.assertTrue(np.isfinite(p.prediction_eV).all() and p.units.eq('eV').all())
        for flag in ['source_target_or_peak_used_as_input','new_training_or_calibration','negative_prediction','independent_external_validation']:
            self.assertFalse(p[flag].any())
        self.assertEqual(set(p[p.task.eq('A')].target_definition),{'reported heterogeneous literature Em; directional convention unverified'})
        self.assertEqual(set(p[p.task.isin(['B','C'])].target_definition),{'LiTraj nonspin PBE sampled-profile max-minus-min energy range'})
        self.assertFalse(p.target_definition.str.contains('conductivity|cm2/s',case=False).any())

    def test_22_readout_framework_holdout_and_seen_baseline(self):
        p=self.pred;source=p[p.model_id.str.startswith('D_') & p.path_id.str.startswith('LiTraj')]
        self.assertEqual(len(source),84)
        self.assertFalse(source.training_record_seen.any() or source.training_framework_seen.any())
        inventory=self.paths.set_index('source_record_id')
        membership=csv('frozen_model_training_membership.csv.gz').groupby('model_id').source_record_id.agg(set)
        for row in source.drop_duplicates(['path_id','model_id']).itertuples():
            groups=set(inventory.loc[list(membership[row.model_id]),'coordinate_framework_group'])
            self.assertNotIn(row.framework_id,groups)
        seen=p[p.model_id.eq('C21_C_ALL_AIGINN')]
        self.assertEqual(len(seen),7);self.assertTrue(seen.training_record_seen.all())

    def test_23_encoder_overlap_and_Na_limits(self):
        p=self.pred
        self.assertTrue(p[p.family.eq('AIGINN')].encoder_pretraining_overlap_unresolved.all())
        self.assertFalse(p[p.family.eq('XGBoost')].encoder_pretraining_overlap_unresolved.any())
        source=self.paths.set_index('source_record_id')
        q=p[p.task.isin(['B','C']) & p.path_id.str.startswith('LiTraj')]
        self.assertTrue(source.loc[q.path_id,'mobile_ion'].eq('Li').all())
        self.assertTrue(p[p.task.eq('A')].training_contains_NAMP_anomaly.all())

    def test_24_replay_matches_frozen_predictions(self):
        r=csv('frozen_prediction_reproduction.csv')
        self.assertEqual(len(r),108);self.assertTrue(r.passed.all())
        self.assertLessEqual(r.absolute_difference_eV.max(),2e-5)

    def test_25_domain_and_uncertainty_not_calibration(self):
        self.assertEqual(set(self.pred.applicability),{'IN_DOMAIN_EXPLORATORY','LIMITED_DOMAIN','OUT_OF_DOMAIN'})
        self.assertEqual(int(self.pred.applicability.eq('OUT_OF_DOMAIN').sum()),1)
        self.assertFalse(csv('candidate_prediction_summary.csv').seed_spread_is_confidence_interval.any())
        self.assertFalse(js(OUT/'comparison_summary.json')['seed_spread_is_calibrated_uncertainty'])

    def test_26_source_comparison_uses_only_exact_quantity(self):
        d=csv('prediction_source_comparisons.csv');ok=d[d.quantitative_comparison_permitted]
        self.assertEqual(len(ok),91)
        self.assertTrue(ok.task.isin(['B','C']).all())
        np.testing.assert_allclose(ok.error_eV,ok.prediction_eV-ok.source_value_eV,atol=1e-12,rtol=0)
        self.assertTrue(d[~d.quantitative_comparison_permitted].error_eV.isna().all())
        self.assertFalse(d.independent_external_validation.any())

    def test_27_external_context_has_no_fabricated_errors(self):
        d=csv('literature_prediction_compatibility.csv')
        self.assertEqual(set(d.comparison_classification),{'METHOD_INCOMPATIBLE','INSUFFICIENT_INFORMATION'})
        self.assertTrue(d.error.isna().all());self.assertFalse(d.quantitative_error_permitted.any())
        self.assertEqual(js(OUT/'comparison_summary.json')['independent_external_target_matches'],0)
        self.assertFalse(csv('external_evidence_reservation_registry.csv').independent_DFT_path_validation_ready.any())

    def test_28_harmonized_data_stays_quantity_typed(self):
        folder=OUT/'harmonized'
        self.assertEqual(len(list(folder.glob('*.csv*'))),13)
        self.assertEqual(len(pd.read_csv(folder/'DFT_reported_Em.csv.gz')),284)
        self.assertEqual(len(pd.read_csv(folder/'DFT_PBE_profile_ranges.csv.gz')),1681)
        self.assertEqual(len(pd.read_csv(folder/'external_DFT_quarantined_ranges.csv.gz')),154)
        sigma=pd.read_csv(folder/'experimental_ionic_conductivity.csv')
        self.assertTrue(sigma.original_units.eq('S/cm').all())
        self.assertEqual(len(sigma),1)

    def test_29_RVE_and_CBD_findings_preserved(self):
        d=js(OUT/'microstructure_preservation_and_readiness.json')
        self.assertEqual([d['past_accepted_cases'],d['past_pore_cases']],[66,69])
        self.assertTrue(d['RVE_decision'].startswith('NO-GO'))
        self.assertEqual(len(d['RVE_failed_gates']),4)
        self.assertAlmostEqual(d['inherited_CBD_relative_change_min'],-.2092027085516441)
        self.assertAlmostEqual(d['inherited_CBD_relative_change_max'],-.1692043785159009)
        self.assertEqual(d['new_solver_jobs'],0)

    def test_30_imaging_is_catalogue_only(self):
        d=csv('shortlist_imaging_catalogue_leads.csv')
        self.assertEqual(int(d.candidate_id.eq('NMC811').sum()),31)
        self.assertFalse(d.acquired_here.any() or d.same_atomistic_specimen.any())
        self.assertEqual(self.short.set_index('candidate_id').loc['NMC811','local_imaging_catalogue_scans'],31)

    def test_31_figures_have_review_and_traceable_sources(self):
        review=js(OUT/'figure_review.json');self.assertEqual(len(review['figures']),9)
        for r in review['figures']:
            self.assertTrue(r['visually_reviewed']);self.assertEqual(sha(OUT/r['file']),r['sha256'])
            stem=Path(r['file']).stem
            self.assertTrue((OUT/'figures'/(stem+'.svg')).is_file())
            self.assertTrue((OUT/'figures'/(stem+'_caption.md')).is_file())
        for r in csv('figure_source_manifest.csv').itertuples():self.assertEqual(sha(OUT/r.source_file),r.source_sha256)

    def test_32_notebook_was_executed_without_errors(self):
        import nbformat
        n=nbformat.read(OUT/'Checkpoint22L_Review.ipynb',as_version=4)
        code=[c for c in n.cells if c.cell_type=='code']
        self.assertEqual(len(code),12)
        self.assertTrue(all(c.execution_count is not None for c in code))
        self.assertFalse(any(o.output_type=='error' for c in code for o in c.outputs))
        self.assertTrue(js(OUT/'notebook_execution.json')['executed'])
        self.assertFalse(any('\t' in c.source for c in n.cells if c.cell_type=='markdown'))

    def test_33_reports_are_linked_and_readable(self):
        expected_final={'execution_summary.json','verification_tests.json','verification_test_log.txt','artifact_provenance_manifest.csv','source_provenance_manifest.csv'}
        for path in [*OUT.glob('*.md'),*(OUT/'materials').glob('*.md')]:
            text=path.read_text();self.assertFalse(any(ord(c)<32 and c not in '\n\r\t' for c in text))
            for link in re.findall(r'\]\(([^)]+)\)',text):
                if link.startswith(('https://','http://','#')):continue
                self.assertTrue((path.parent/link).exists() or link in expected_final,(path.name,link))
        self.assertEqual(len(list((OUT/'materials').glob('*_Investigation.md'))),15)
        text=(OUT/'ML_Predictive_Screening.md').read_text()
        self.assertIn(r'\hat E',text);self.assertIn('NAMP',text)

    def test_34_all_stage_inputs_outputs_verify(self):
        records=verify_stages();self.assertEqual(len(records),14)
        self.assertTrue(all(r['verified'] for r in records),records)

    def test_35_no_new_fit_or_optimizer_call_in_code(self):
        banned={'fit','fit_transform','backward','train_model','minimize'}
        for path in OUT.glob('*.py'):
            tree=ast.parse(path.read_text(),filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute):
                    self.assertNotIn(node.func.attr,banned,(path.name,node.lineno))
        e=js(OUT/'inference_execution.json')
        self.assertEqual([e[k] for k in ['model_fits','optimizer_steps','backbone_updates','physical_simulations']],[0,0,0,0])

    def test_36_source_and_artifact_hash_manifests(self):
        for row in csv('source_provenance_manifest.csv').itertuples():
            self.assertEqual(sha(ROOT/row.path),row.sha256)
        volatile={'preservation_verification.json','verification_tests.json','verification_test_log.txt','execution_summary.json','resume_verification.json'}
        for row in csv('artifact_provenance_manifest.csv').itertuples():
            if row.checkpoint_relative_path not in volatile:self.assertEqual(sha(ROOT/row.path),row.sha256,row.path)

    def test_37_historical_preservation_and_git_boundary(self):
        p=preserve();self.assertEqual(p['protected_files'],43684)
        self.assertFalse(p['changed_prior_files'] or p['outside_checkpoint_changes'])
        self.assertTrue(p['HEAD_unchanged'])

    def test_38_ignore_rules_keep_reviewable_supplementary_files(self):
        paths=['literature_evidence_database.csv','requests/Devi2025_275.json','figures/CP22L_01_material_universe.svg',
               'runtime/cache.tmp','__pycache__/cache.pyc']
        names=[str((OUT/n).relative_to(ROOT)) for n in paths]
        result=subprocess.run(['git','check-ignore','--stdin'],input='\n'.join(names)+'\n',text=True,cwd=ROOT,capture_output=True)
        ignored=set(result.stdout.splitlines())
        self.assertEqual(ignored,set(names[-2:]))

def main():
    started=now();tick=time.monotonic();buffer=io.StringIO()
    prior=js(OUT/'verification_tests.json') if (OUT/'verification_tests.json').exists() else None
    history=prior.get('attempt_history',[]) if prior else []
    if prior:history.append({k:prior.get(k) for k in ['started_UTC','finished_UTC','actual_seconds','status','tests','failures','errors']})
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Integrity)
    # Existing small tests verify the periodic-image certificate and MP-ID identity.
    import importlib.util
    for name in ['test_checkpoint18_batch_periodic','test_checkpoint18_identifiers']:
        spec=importlib.util.spec_from_file_location(name,ROOT/'tests/transport'/f'{name}.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(module))
    result=unittest.TextTestRunner(stream=buffer,verbosity=2).run(suite)
    (OUT/'verification_test_log.txt').write_text(buffer.getvalue())
    dump('verification_tests.json',dict(status='passed' if result.wasSuccessful() else 'failed',
        started_UTC=started,finished_UTC=now(),actual_seconds=time.monotonic()-tick,tests=result.testsRun,
        checkpoint_tests=38,inherited_focused_tests=6,failures=len(result.failures),errors=len(result.errors),
        skipped=len(result.skipped),model_fits=0,physical_calculations=0,attempt_history=history,
        initial_test_corrections='Allow explicitly one-sided published bounds to retain unknown upper values; verify enhanced-sampling semantics across method, quantity and conditions rather than one wording. Research data unchanged.'))
    print(buffer.getvalue());raise SystemExit(0 if result.wasSuccessful() else 1)

if __name__=='__main__':main()
