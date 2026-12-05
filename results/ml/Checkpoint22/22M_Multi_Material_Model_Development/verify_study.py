"""Scientific target, split, posterior, figure and preservation checks; no model fits."""
import ast,io,re,unittest,importlib.util
import numpy as np,pandas as pd
from common import *
from run_study import verify_stages
environment();sys.path.insert(0,str(ROOT))
def csv(n):return pd.read_csv(OUT/n)
class StudyChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=csv('data/Dataset_P_Qualified_Profile_Ranges_v1.csv')
        cls.outer=csv('locked_outer_splits.csv');cls.inner=csv('locked_inner_splits.csv')
        cls.lineage=js(OUT/'all_fit_lineage.json');cls.protocol=js(OUT/'training_protocol_v1.json')
        cls.pred=csv('outer_predictions_seed_mean.csv.gz')
    def test_01_authoritative_counts_and_raw_labels(self):
        a=csv('authoritative_source_counts.csv').set_index('population').records
        for n,v in [('Original multi-ion source',619),('Source Li',175),('Source Na',109),('DFT archive index',1681),('BVEL index',12807),('Optimized BVSE index',122421),('Known-parent BVSE audit',14525)]:self.assertEqual(a[n],v)
        self.assertTrue(js(OUT/'authoritative_recount.json')['all_284_reported_labels_equal_raw_source'])
    def test_02_strict_and_profile_tasks_separate(self):
        self.assertEqual(len(csv('data/Dataset_A_Strict_Directional_DFT_v1.csv')),0)
        self.assertEqual(len(self.d),1681);self.assertFalse(self.d.strict_directional_barrier_qualified.any())
        self.assertTrue(self.d.target_definition.str.contains('profile').all())
    def test_03_targets_and_exact_pairs_equal_source(self):
        m=pd.read_csv(C21/'Data/LiTraj_Path_Manifest.csv').set_index('source_record_id');d=self.d.set_index('source_record_id')
        np.testing.assert_allclose(d.loc[m.index].target_eV,m.DFT_original_profile_range_eV,atol=1e-12,rtol=0)
        np.testing.assert_allclose(d.loc[m.index].BVSE_input_eV,m.BVSE_preconditioner_range_eV,atol=1e-12,rtol=0)
    def test_04_no_fabricated_labels_or_outlier_exclusions(self):
        e=csv('data_admission_and_exclusion_manifest.csv')
        self.assertEqual(len(e),2119);self.assertEqual(int(e.profile_benchmark_admitted.sum()),1681)
        self.assertFalse(e.label_modified.any() or e.previous_ML_prediction_used_as_label.any())
        self.assertEqual(set(self.d.source_record_id),set(e[e.profile_benchmark_admitted].source_record_id))
    def test_05_NAMP_quarantine_is_retained(self):
        e=csv('data_admission_and_exclusion_manifest.csv').set_index('source_record_id')
        for sid in ['Devi2025:208','Devi2025:252','Devi2025:420']:
            self.assertFalse(e.loc[sid,'strict_DFT_admitted'] or e.loc[sid,'profile_benchmark_admitted'])
            self.assertIn('quarantine',e.loc[sid,'reason'])
    def test_06_typed_experimental_and_MD_tables(self):
        self.assertEqual(len(csv('data/Dataset_D_Experimental_Diffusion_v1.csv')),8)
        self.assertEqual(len(csv('data/Dataset_D_Experimental_Conductivity_v1.csv')),1)
        self.assertEqual(len(csv('data/MD_Separate_Transport_v1.csv')),6)
        self.assertTrue(csv('data/Dataset_D_Experimental_Conductivity_v1.csv').original_units.eq('S/cm').all())
    def test_07_primary_population_coverage(self):
        self.assertEqual(self.d.structure_group.nunique(),826)
        self.assertTrue(self.d.mobile_ion.eq('Li').all());self.assertEqual(self.d.publication_id.nunique(),1)
        self.assertEqual(csv('group_registry.csv').host_component.nunique(),594)
    def test_08_outer_groups_disjoint_and_complete(self):
        for (scheme,fold),q in self.outer.groupby(['scheme','outer_fold']):
            self.assertEqual(set(q.source_record_id),set(self.d.source_record_id))
            self.assertFalse(set(q[q.role=='train'].validation_group)&set(q[q.role=='test'].validation_group))
        tests=self.outer[self.outer.role.eq('test')]
        self.assertTrue(tests.groupby(['scheme','source_record_id']).size().eq(1).all())
    def test_09_host_and_coordinate_aliases_do_not_cross(self):
        g=csv('group_registry.csv').set_index('source_record_id')
        for fold,q in self.outer[self.outer.scheme.eq('host_chemistry')].groupby('outer_fold'):
            tr=g.loc[q[q.role=='train'].source_record_id];te=g.loc[q[q.role=='test'].source_record_id]
            for col in ['host_composition_key','framework_group','host_component']:self.assertFalse(set(tr[col])&set(te[col]))
    def test_10_inner_splits_only_use_outer_training(self):
        for (scheme,fold),q in self.inner.groupby(['scheme','outer_fold']):
            if scheme=='deployment':expected=set(self.d.source_record_id)
            else:
                a=self.outer[(self.outer.scheme==scheme)&(self.outer.outer_fold==fold)];expected=set(a[a.role=='train'].source_record_id)
            self.assertEqual(set(q.source_record_id),expected)
            self.assertFalse(set(q[q.inner_fold==0].validation_group)&set(q[q.inner_fold==1].validation_group))
    def test_11_protocol_and_external_lock_precede_final_fits(self):
        p=self.protocol
        for name,key in [('locked_outer_splits.csv','outer_sha256'),('locked_inner_splits.csv','inner_sha256'),('locked_external_evidence.csv','external_lock_sha256')]:self.assertEqual(sha(OUT/name),p[key])
        for name,r in js(OUT/'stage_state.json').items():
            if name.startswith('03_training_'):self.assertGreaterEqual(r['started_UTC'],p['locked_UTC'])
        self.assertFalse(csv('locked_external_evidence.csv').usable_exact_external_DFT_labels.any())
    def test_12_fit_lineage_never_uses_outer_test(self):
        for record in self.lineage:
            context=record['context'];parts=context.split('/');scheme=parts[0]
            if scheme not in ['framework','host_chemistry']:continue
            fold=int(parts[1]);q=self.outer[(self.outer.scheme==scheme)&(self.outer.outer_fold==fold)]
            tr=set(q[q.role=='train'].source_record_id);te=set(q[q.role=='test'].source_record_id)
            ids=set(record['training_ids']);self.assertTrue(ids<=tr);self.assertFalse(ids&te)
            transform=set(record.get('transformation_fit_ids',record.get('transformer_fit_ids',[])))
            self.assertEqual(ids,transform)
    def test_13_neural_early_stop_is_internal(self):
        for r in self.lineage:
            if r.get('family')!='AIGINN':continue
            a=set(r['early_stop_train_ids']);b=set(r['early_stop_validation_ids']);ids=set(r['training_ids'])
            self.assertFalse(a&b);self.assertEqual(a|b,ids)
            registry=csv('group_registry.csv').set_index('source_record_id')
            col='framework_group' if r['context'].startswith('framework/') else 'host_component'
            self.assertFalse(set(registry.loc[list(a),col])&set(registry.loc[list(b),col]))
            self.assertTrue(1<=r['selected_epochs']<=120)
    def test_14_feature_whitelist_and_no_imputation(self):
        b=js(OUT/'feature_blocks.json');self.assertEqual(len(b['structural']),27)
        forbidden={'target_eV','source_record_id','material_id','structure_group','formula','family','publication_id'}
        self.assertFalse(forbidden&set(b['structural']))
        self.assertTrue(np.isfinite(self.d[b['structural']+b['auxiliary']].to_numpy(float)).all())
        self.assertFalse(b['new_imputation'])
    def test_15_frozen_representation_order_and_backbone(self):
        with np.load(OUT/'data/frozen_endpoint_embeddings_v1.npz') as a:
            self.assertEqual(a['source_record_ids'].tolist(),self.d.source_record_id.tolist());self.assertEqual(a['combined'].shape,(1681,1024));self.assertTrue(np.isfinite(a['combined']).all())
        for r in self.lineage:
            if r.get('family')=='AIGINN':self.assertEqual(r['backbone_updates'],0)
    def test_16_completed_experiment_counts(self):
        self.assertEqual(len(list((OUT/'jobs').glob('*/job_result.json'))),21)
        s=js(OUT/'analysis_summary.json');self.assertEqual(s['completed_fit_calls'],576)
        self.assertEqual(len(self.lineage),576);self.assertEqual(s['GP_optimized_fits'],111)
        self.assertEqual(s['GP_optimizer_converged'],111)
    def test_17_kernel_choice_and_tuning_provenance(self):
        for file in (OUT/'jobs').glob('*/selections.csv'):
            d=pd.read_csv(file);self.assertFalse(d.outer_test_used.any())
            gp=json.loads(d[d.family.eq('GP')].config.iloc[0]);self.assertIn(gp['kernel'],['Matern32','RBF'])
        for file in (OUT/'jobs').glob('*/inner_tuning.csv'):self.assertFalse(pd.read_csv(file).outer_targets_used.any())
    def test_18_new_models_and_GP_posteriors_retained(self):
        d=csv('new_model_artifact_registry.csv');self.assertEqual(len(d),196)
        gp=d[d.family.eq('GP')];self.assertEqual(len(gp),21);self.assertTrue(gp.fitted_posterior_retained.all())
        for r in gp.itertuples():
            with np.load(OUT/r.model_directory/'posterior_or_transform.npz') as a:
                n=int(a['n']);self.assertEqual(len(a['chol_packed']),n*(n+1)//2);self.assertTrue(np.isfinite(a['alpha']).all())
    def test_19_all_export_replays_match(self):
        d=csv('all_persistence_replay.csv');self.assertTrue(d.passed.all())
        self.assertLess(d.max_prediction_change_eV.max(),2e-5)
        self.assertLess(d.max_SD_change_eV.dropna().max(),2e-8)
    def test_20_independent_saved_GP_inference_matches_OOF(self):
        from models import predict_saved
        folder=OUT/'jobs/host_chemistry_1_P_BVSE_aux/models/GP_seed22101'
        q=self.pred[(self.pred.scheme=='host_chemistry')&(self.pred.outer_fold==1)&(self.pred.task=='P_BVSE_aux')&(self.pred.model=='GP')].head(12)
        d=self.d.set_index('source_record_id').loc[q.source_record_id]
        p,sd=predict_saved(folder,d,return_std=True)
        np.testing.assert_allclose(p,q.prediction_eV,atol=1e-10,rtol=0);np.testing.assert_allclose(sd,q.GP_SD_eV,atol=1e-10,rtol=0)
    def test_21_saved_inference_does_not_fit(self):
        tree=ast.parse((OUT/'models.py').read_text());fun=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='predict_saved')
        calls=[n.func.attr for n in ast.walk(fun) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)]
        self.assertNotIn('fit',calls);self.assertNotIn('fit_transform',calls)
    def test_22_identical_evaluation_populations(self):
        for key,q in self.pred.groupby(['scheme','task','model']):self.assertEqual(set(q.source_record_id),set(self.d.source_record_id),key)
        self.assertTrue(self.pred.groupby(['scheme','task','model','source_record_id']).size().eq(1).all())
    def test_23_common_DFT_baselines_are_identical(self):
        for scheme in ['framework','host_chemistry']:
            for model in ['Mean','Median']:
                q=self.pred[(self.pred.scheme==scheme)&(self.pred.model==model)].pivot(index='source_record_id',columns='task',values='prediction_eV')
                np.testing.assert_array_equal(q.P_structural,q.P_BVSE_aux);np.testing.assert_array_equal(q.P_structural,q.P_delta)
        self.assertTrue(self.pred.model.eq('Residual_Median').any())
    def test_24_pooled_and_group_metrics_recalculate(self):
        for r in csv('model_metrics.csv').itertuples():
            q=self.pred[(self.pred.scheme==r.scheme)&(self.pred.task==r.task)&(self.pred.model==r.model)]
            e=q.prediction_eV-q.actual_eV;self.assertAlmostEqual(abs(e).mean(),r.MAE_eV,places=12)
            group=pd.DataFrame({'g':q.validation_group,'e':abs(e)}).groupby('g').e.mean().mean();self.assertAlmostEqual(group,r.group_macro_MAE_eV,places=12)
    def test_25_neural_seed_counts_and_positive_direct_heads(self):
        raw=csv('outer_predictions_per_seed.csv.gz')
        q=raw[(raw.model=='AIGINN') & raw.task.isin(['P_structural','P_BVSE_aux'])]
        self.assertTrue(q.groupby(['scheme','task','source_record_id']).seed.nunique().eq(3).all())
        self.assertTrue((q.prediction_eV>=0).all())
    def test_26_negative_extrapolations_are_flagged_not_removed(self):
        p=self.pred;self.assertEqual(int(p.negative_prediction.sum()),int((p.prediction_eV<0).sum()))
        self.assertGreater(int(p.negative_prediction.sum()),0)
        self.assertTrue(p.actual_eV.ge(0).all())
    def test_27_pairwise_interpretation_matches_bootstrap(self):
        d=csv('multi_fidelity_paired_comparisons.csv')
        aux=d[d.task_A.eq('P_BVSE_aux')&d.task_B.eq('P_structural')]
        self.assertEqual(len(aux),6);self.assertTrue((aux.bootstrap_high_eV<0).all())
        nn=d[(d.model_A=='AIGINN')&(d.model_B=='GP')]
        self.assertTrue((nn.bootstrap_low_eV<0).all() and (nn.bootstrap_high_eV>0).all())
    def test_28_uncertainty_coverage_is_empirical_and_uncalibrated(self):
        d=csv('GP_nominal_interval_calibration.csv')
        self.assertTrue(d.path_coverage.between(0,1).all());self.assertFalse(d.external_calibration.any())
        for r in d[d.nominal_coverage.eq(.95)].itertuples():
            p=self.pred[(self.pred.scheme==r.scheme)&(self.pred.task==r.task)&(self.pred.model=='GP')]
            coverage=(abs(p.error_eV)<=1.959963984540054*p.GP_SD_eV).mean();self.assertAlmostEqual(coverage,r.path_coverage,places=12)
    def test_29_learning_curves_use_training_groups(self):
        d=csv('learning_curves.csv');self.assertEqual(len(d),27)
        self.assertEqual(set(d.fraction),{.25,.5,1.});self.assertFalse(d.test_targets_used_for_selection.any())
        self.assertEqual(js(OUT/'additional_experiments_summary.json')['learning_curve_fits'],18)
    def test_30_SHAP_additivity_and_causal_flags(self):
        d=csv('SHAP_integrity_checks.csv');self.assertTrue(d.passed.all());self.assertLess(d.max_additivity_error_eV.max(),5e-5)
        self.assertFalse(csv('deployment_SHAP_interactions.csv').causality.any())
        self.assertFalse(csv('feature_importance_stability.csv').feature_importance_is_causal.any())
    def test_31_candidate_outputs_and_contract(self):
        d=csv('candidate_predictions_per_seed.csv');self.assertEqual(len(d),136)
        self.assertEqual(d.path_id.nunique(),11);self.assertEqual(d.candidate_id.nunique(),3)
        self.assertTrue(d.all_required_inputs_complete.all());self.assertFalse(d.independent_external_validation.any())
        self.assertTrue(d.target.str.contains('profile').all())
        self.assertTrue(np.isfinite(d.prediction_eV).all())
    def test_32_prospective_and_seen_cases_are_distinct(self):
        d=csv('candidate_predictions_per_seed.csv');pros=d[d.prospective_new_geometry]
        self.assertEqual(pros.path_id.nunique(),4);self.assertFalse(pros.training_path_seen.any())
        self.assertTrue(pros.training_parent_framework_seen.all() and pros.training_nominal_material_seen.all())
        self.assertTrue(pros.applicability.eq('LIMITED_DOMAIN').all())
        self.assertTrue(d[~d.prospective_new_geometry].training_path_seen.all())
    def test_33_missing_candidate_inputs_not_invented(self):
        d=csv('candidate_model_availability.csv');self.assertEqual(len(d),15)
        self.assertEqual(int(d.new_model_available.sum()),2)
        self.assertTrue(d[~d.new_model_available].status.eq('UNSUPPORTED').all())
        self.assertFalse(csv('candidate_predictions_per_seed.csv').candidate_id.isin(['NAMP','NVP','NMC811']).any())
    def test_34_four_LMSO_edges_preserve_original_basis(self):
        m=pd.read_csv(I/'endpoint_manifest.csv').set_index('candidate_id');self.assertAlmostEqual(m.loc['CP22I_P18','edge_length_A'],4.463,delta=.002)
        self.assertEqual(json.loads(m.loc['CP22I_P18','canonical_vacancy_image']),[0,0,0])
        self.assertFalse(m.DFT_relaxed.any() or m.stable_basins_verified.any())
    def test_35_external_and_cross_ion_NO_GO(self):
        v=js(OUT/'validation_feasibility.json')
        for k in ['structural_family','publication_holdout','Li_to_Na','strict_directional_DFT','external_DFT']:self.assertTrue(v[k].startswith('NO-GO'))
        self.assertEqual(len(csv('data/Dataset_B_Comparable_DFT_v1.csv')),0)
    def test_36_literature_review_scope_is_honest(self):
        d=csv('literature_review_66_reference_registry.csv');self.assertEqual(len(d),66);self.assertEqual(int(d.new_in_22L.sum()),32)
        s=js(OUT/'literature_research_status.json');self.assertEqual(s['deeper_fulltext_or_indexed_primary_papers'],7);self.assertFalse(s['all_66_full_papers_read'])
        self.assertFalse(csv('literature_figure_inventory.csv').published_graphic_copied.any())
    def test_37_new_microstructure_values_are_reported_not_normalized(self):
        d=csv('new_literature_microstructure_observations.csv');self.assertEqual(len(d),14)
        sums=d.groupby('specimen').reported_percent.sum();self.assertAlmostEqual(sums['Material 1'],99.0);self.assertAlmostEqual(sums['Commercial comparison'],99.9)
        self.assertFalse(d.renormalized.any() or d.primary_training_label.any() or d.external_validation_label.any())
    def test_38_new_LNMO_values_are_context_only(self):
        d=csv('new_LNMO_directional_barriers_context_only.csv');self.assertEqual(d.barrier_eV.tolist(),[.34,.30,.14,.12])
        self.assertTrue(d.compatibility.eq('INCOMPATIBLE_TARGET').all());self.assertTrue(d.discovered_after_training_lock.all())
        self.assertFalse(d.admitted_to_training.any() or d.external_quantitative_error_permitted.any())
    def test_39_RVE_and_effective_transport_not_promoted(self):
        old=js(L/'microstructure_preservation_and_readiness.json');self.assertTrue(old['RVE_decision'].startswith('NO-GO'))
        self.assertEqual([old['past_accepted_cases'],old['past_pore_cases']],[66,69])
        self.assertEqual(js(OUT/'candidate_inference_summary.json')['physical_simulations'],0)
        self.assertIn('NO-GO',(OUT/'Physical_Mechanisms_and_Microstructure.md').read_text())
    def test_40_fifteen_original_export_sets(self):
        d=csv('figure_manifest.csv');self.assertEqual(len(d),15)
        for r in d.itertuples():
            for n in [r.PNG,r.PDF,r.SVG,r.caption]:self.assertTrue((OUT/n).is_file())
            self.assertEqual(r.DPI,300)
        self.assertTrue(csv('figure_planning_matrix.csv').status.str.startswith('generated').all())
    def test_41_vector_export_and_visual_certificate(self):
        a=js(OUT/'figure_export_checks.json');review=js(OUT/'figure_review.json')
        self.assertEqual(len(a['figures']),15);self.assertEqual(a['presentation_packet_pages'],7)
        self.assertTrue(review['all_final_figures_visually_reviewed'])
        for r in a['figures']:
            self.assertEqual(r['PDF_embedded_images'],0);self.assertEqual(r['text_outside_page'],0)
            for key in ['PNG','PDF','SVG']:self.assertEqual(sha(OUT/r[key]),r[key+'_sha256'])
    def test_42_figure_sources_and_presentation_packet(self):
        for r in csv('figure_source_manifest.csv').itertuples():self.assertEqual(sha(ROOT/r.source_file),r.sha256)
        packet=js(OUT/'presentation_packet.json');self.assertEqual(packet['figure_order'],[3,4,7,10,11,13,15])
        self.assertEqual(sha(OUT/'Checkpoint22M_Presentation_Figures.pdf'),packet['PDF_sha256'])
    def test_43_executed_notebook(self):
        import nbformat
        n=nbformat.read(OUT/'Checkpoint22M_Review.ipynb',as_version=4);code=[c for c in n.cells if c.cell_type=='code']
        self.assertEqual(len(code),11);self.assertTrue(all(c.execution_count is not None for c in code))
        self.assertFalse(any(o.output_type=='error' for c in code for o in c.outputs))
        self.assertFalse(any('\t' in c.source for c in n.cells if c.cell_type=='markdown'))
    def test_44_reports_links_and_math_integrity(self):
        for p in [*OUT.glob('*.md'),*(OUT/'model_cards').glob('*.md')]:
            t=p.read_text();self.assertFalse(any(ord(c)<32 and c not in '\n\r\t' for c in t))
            for target in re.findall(r'\]\(([^)]+)\)',t):
                if target.startswith(('https://','http://','#')):continue
                self.assertTrue((p.parent/target).exists(),(p.name,target))
        self.assertIn('softplus',(OUT/'model_cards/AIGINN.md').read_text())
    def test_45_completed_stages_and_resume_hashes(self):
        records=verify_stages();self.assertGreaterEqual(len(records),33)
        self.assertTrue(all(r['verified'] for r in records),records)
    def test_46_source_and_final_artifact_manifests(self):
        for r in csv('source_provenance_manifest.csv').itertuples():self.assertEqual(sha(ROOT/r.path),r.sha256)
        volatile={'preservation_verification.json','verification_tests.json','verification_test_log.txt','execution_summary.json','Hardware_and_Execution_Report.md','resume_verification.json'}
        for r in csv('artifact_provenance_manifest.csv').itertuples():
            if r.checkpoint_relative_path not in volatile:self.assertEqual(sha(ROOT/r.path),r.sha256,r.path)
    def test_47_historical_preservation_and_git_boundary(self):
        p=preserve();self.assertEqual(p['protected_files'],43957)
        self.assertTrue(p['HEAD_unchanged']);self.assertFalse(p['changed_prior_files'] or p['outside_checkpoint_changes'])
    def test_48_supplementary_assets_visible_articles_ignored(self):
        names=['candidate_predictions_per_seed.csv','jobs/deployment_-1_P_structural/models/GP_seed22101/posterior_or_transform.npz',
            'figures/04_Model_Validation/CP22M_04.pdf','runtime/reading/NMCParticle2021.pdf','__pycache__/cache.pyc']
        paths=[str((OUT/n).relative_to(ROOT)) for n in names]
        q=subprocess.run(['git','check-ignore','--stdin'],input='\n'.join(paths)+'\n',text=True,cwd=ROOT,capture_output=True)
        self.assertEqual(set(q.stdout.splitlines()),set(paths[-2:]))
def main():
    tick=time.monotonic();started=now();prior=js(OUT/'verification_tests.json') if (OUT/'verification_tests.json').exists() else None
    history=prior.get('attempt_history',[]) if prior else []
    if prior:history.append({k:prior.get(k) for k in ['started_UTC','status','actual_seconds','tests','failures','errors']})
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(StudyChecks)
    for name in ['test_checkpoint18_batch_periodic','test_checkpoint18_identifiers']:
        spec=importlib.util.spec_from_file_location(name,ROOT/'tests/transport'/f'{name}.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(m))
    stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    (OUT/'verification_test_log.txt').write_text(stream.getvalue())
    dump('verification_tests.json',dict(status='passed' if result.wasSuccessful() else 'failed',started_UTC=started,finished_UTC=now(),actual_seconds=time.monotonic()-tick,
        tests=result.testsRun,checkpoint_checks=48,inherited_focused_checks=6,failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),
        new_model_fit_calls=0,new_physical_calculations=0,attempt_history=history))
    print(stream.getvalue());raise SystemExit(0 if result.wasSuccessful() else 1)
if __name__=='__main__':main()
