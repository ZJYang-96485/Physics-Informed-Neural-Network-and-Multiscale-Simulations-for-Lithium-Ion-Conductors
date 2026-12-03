"""Leakage,grouping,target,calibration and saved-interface integration tests."""
import sys,json,unittest,time,copy
from unittest.mock import patch
sys.dont_write_bytecode=True
import numpy as np,pandas as pd
from preflight import OUT,ROOT,CP21,sha,verify,dump
from common import data_table,load_arrays,learning,BLOCKS,SYM,add_symmetry,recipes,score,readouts

class GeneralizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=data_table();cls.protocol=json.loads((OUT/'experimental_protocol_v1.json').read_text());cls.state=json.loads((OUT/'run_state.json').read_text());cls.pred=pd.read_csv(OUT/'cross_validated_predictions.csv.gz');cls.assign=pd.read_csv(OUT/'validation_assignments.csv')

    def test_immutable_sources_and_frozen_protocol(self):
        verify()
        for name,digest in self.protocol['frozen_file_hashes'].items():self.assertEqual(sha(OUT/name),digest)
        for name,digest in self.protocol['source_hashes'].items():self.assertEqual(sha(ROOT/name),digest)
        self.assertEqual(json.loads((CP21/'task_contracts_v1.json').read_text()),json.loads((OUT/'task_contracts_original_v1.json').read_text()))
        self.assertTrue(json.loads((OUT/'baseline_reproduction.json').read_text())['successful'])

    def test_targets_pairs_populations(self):
        d=self.data;source=pd.read_csv(CP21/'Data/LiTraj_Path_Manifest.csv').set_index('source_record_id').loc[d.source_record_id]
        self.assertEqual((len(d),d.fit_group.nunique(),d.material_id.nunique()),(1681,826,867))
        self.assertTrue(np.allclose(d.target_eV,source.em_dft,atol=1e-10,rtol=0))
        self.assertTrue(np.allclose(d.BVSE_input_eV,source.em_bvse,atol=1e-10,rtol=0))
        a=pd.read_csv(CP21/'Data/Cathode_Physics_Features_v1.csv')
        self.assertEqual(a.mobile_ion.value_counts().to_dict(),dict(Na=33,Li=28));self.assertEqual(a.conservative_component.nunique(),4)
        self.assertEqual(a.verified_framework_group.nunique(),23);self.assertEqual(a.source_paper_group.nunique(),12)

    def test_frozen_outer_inner_and_purge_assignments(self):
        a=self.assign
        self.assertTrue((a.groupby('fit_group').outer_fold.nunique()==1).all())
        inner=pd.read_csv(OUT/'inner_validation_assignments.csv');cal=pd.read_csv(OUT/'calibration_assignments.csv')
        for fold in range(5):
            train=a[a.outer_fold!=fold];test=a[a.outer_fold==fold];i=inner[inner.outer_fold==fold];c=cal[cal.outer_fold==fold]
            self.assertEqual(set(i.source_record_id),set(train.source_record_id));self.assertEqual(set(c.source_record_id),set(train.source_record_id))
            self.assertFalse(set(train.fit_group)&set(test.fit_group));self.assertTrue((i.groupby('fit_group').inner_fold.nunique()==1).all());self.assertTrue((c.groupby('fit_group').role.nunique()==1).all())
        lookup=self.data.set_index('source_record_id')
        for r in pd.read_csv(OUT/'generalization_split_manifest.csv').itertuples():
            tr=set(r.train_ids.split(';'));te=set(r.test_ids.split(';'));purged=set(r.purged_ids.split(';')) if isinstance(r.purged_ids,str) else set()
            self.assertFalse(tr&te);self.assertFalse(set(lookup.loc[list(tr)].fit_group)&set(lookup.loc[list(te)].fit_group));self.assertEqual(tr|te|purged,set(lookup.index))
            if r.split_id=='high_barrier_ge2eV':self.assertTrue((lookup.loc[list(tr)].target_eV<2).all());self.assertTrue((lookup.loc[list(te)].target_eV>=2).all())

    def test_no_identifiers_or_posttarget_features(self):
        forbidden={'source_record_id','material_id','target_eV','migration_barrier_eV','fit_group','outer_fold','source','framework','NEB_images','NLR_transport'}
        for name in ['Sym_Combined','Sym_Core','Sym_No_Voronoi','Sym_No_Topology']:self.assertFalse(forbidden&set(BLOCKS[name]))
        registry=pd.read_csv(OUT/'feature_availability_leakage_audit.csv');self.assertFalse(registry.target_DFT_required.any());self.assertFalse(registry.identifier_used_as_feature.any())
        self.assertEqual(len(SYM),5)

    def test_endpoint_aliases_reverse_and_exact_inherited_definitions(self):
        d=self.data;rev=d.copy()
        for original,(_,a,b) in SYM.items():rev[a],rev[b]=d[b].copy(),d[a].copy()
        rev=add_symmetry(rev)
        for _,(name,a,b) in SYM.items():self.assertTrue(np.allclose(d[name],rev[name],equal_nan=True))
        self.assertTrue(np.allclose(d.cp19_initial_radial_distortion,d.x20_initial_radial_distortion,equal_nan=True))
        self.assertTrue(np.allclose(d.cp19_initial_anion_q4,d.x20_initial_Q4,equal_nan=True))
        self.assertTrue(np.allclose(d.cp19_initial_point_voronoi_A3,d.e21_initial_voronoi_A3,equal_nan=True))

    def test_residual_target_training_only_mock(self):
        # Instrument the existing estimator wrapper without training a new model.
        class Recorder:
            def __init__(self,**kw):pass
            def fit(self,x,y,sample_weight=None):self.y=np.array(y);return self
            def predict(self,x):return np.full(len(x),.25)
        d=self.data.iloc[:8].copy();r=recipes('C',22041)['Residual_XGB_depth3']
        with patch.object(learning,'XGBRegressor',Recorder):
            fit=learning.Fitted(r,BLOCKS,'unit_mock_no_real_estimator_fit').fit(d)
            self.assertTrue(np.array_equal(fit.model.y,d.target_eV.to_numpy()-d.BVSE_input_eV.to_numpy()))
            test=self.data.iloc[8:10].copy();before=fit.predict(test);test.target_eV=1e9;after=fit.predict(test)
            self.assertTrue(np.array_equal(before,after));self.assertTrue(np.allclose(before,.25+test.BVSE_input_eV))

    def test_preprocessing_does_not_fit_on_test_rows(self):
        train=self.data.iloc[:40];test=self.data.iloc[40:42].copy();tr=learning.Transform().fit(train,BLOCKS['Sym_Combined'],True);before=json.dumps(tr.state(),sort_keys=True)
        test.loc[:,tr.names]=1e10;tr.transform(test);self.assertEqual(before,json.dumps(tr.state(),sort_keys=True))
        for name in tr.names:self.assertAlmostEqual(tr.medians[name],float(np.nanmedian(train[name])))

    def test_shared_graph_PCA_equals_original_transform(self):
        from common import neural_transform
        arrays=load_arrays();ix=np.arange(100)
        original=readouts.FeatureTransform(32,False).fit(arrays,self.data,ix,'combined',False,False)
        shared=neural_transform(self.data,arrays,ix,'Gated_Physics','B')
        other=neural_transform(self.data,arrays,ix,'Regularized_MLP','B')
        self.assertIs(shared.scaler,other.scaler);self.assertIs(shared.pca,other.pca)
        self.assertTrue(np.allclose(original.transform(arrays,self.data,ix)['z'].numpy(),shared.transform(arrays,self.data,ix)['z'].numpy(),atol=1e-6,rtol=0))

    def test_actual_fit_lineage_excludes_outer_records(self):
        for name in self.state['completed_jobs']:
            folder=OUT/'jobs'/name;result=json.loads((folder/'job_result.json').read_text())
            if result.get('mode')=='all_data_inference_refits':continue
            outertrain=set(result['outer_training_ids']);outertest=set(result['outer_test_ids']);self.assertFalse(set(result['outer_training_groups'])&set(result['outer_test_groups']))
            parts=json.loads((folder/'classical_training_partitions.json').read_text())
            for value in parts.values():
                ids=set(value['source_record_ids']);self.assertTrue(ids<=outertrain);self.assertFalse(ids&outertest)
            for fit in json.loads((folder/'neural_fit_lineage.json').read_text()):
                ids=set(fit['training_ids']);self.assertTrue(ids<=outertrain);self.assertFalse(ids&outertest);self.assertEqual(set(fit['PCA_fit_ids']),ids)
                if 'epoch_selection_train_ids' in fit:
                    a=set(fit['epoch_selection_train_ids']);b=set(fit['epoch_selection_validation_ids']);self.assertFalse(a&b);self.assertEqual(a|b,ids)
                    lookup=self.data.set_index('source_record_id');self.assertFalse(set(lookup.loc[list(a)].fit_group)&set(lookup.loc[list(b)].fit_group))

    def test_complete_oof_population_every_model_seed(self):
        for _,g in self.pred.groupby(['task','model_id','seed']):
            self.assertEqual(len(g),1681);self.assertEqual(g.source_record_id.nunique(),1681);self.assertEqual(g.evaluation_group.nunique(),826)
            expected=g.source_record_id.map(self.assign.set_index('source_record_id').outer_fold)
            self.assertTrue(np.array_equal(g.outer_fold,expected));self.assertTrue(np.isfinite(g.prediction_eV).all())
        self.assertEqual(set(self.pred.seed),{22041,22042,22043})

    def test_inner_selection_and_ensemble_weights_replayed(self):
        from model_worker import pick
        for name in [n for n in self.state['completed_jobs'] if '_outer' in n]:
            folder=OUT/'jobs'/name;inner=pd.read_csv(folder/'inner_predictions.csv.gz');selected=pd.read_csv(folder/'model_selection.csv');outer=pd.read_csv(folder/'outer_predictions.csv')
            for seed,g in inner.groupby('seed'):
                task=g.task.iloc[0];scores={k:score(h.actual_eV,h.prediction_eV,h.evaluation_group)['group_balanced_mae_eV'] for k,h in g.groupby('model_id')};q=selected[selected.seed==seed]
                xnames=self.protocol['selection']['XGB_candidates']+(self.protocol['selection']['C_additional_XGB_candidates'] if task=='C' else [])
                xgb=pick(scores,xnames);nn=pick(scores,self.protocol['neural_kinds'])
                self.assertEqual(q[q.selected_XGB].candidate.iloc[0],xgb);self.assertEqual(q[q.selected_AIGINN].candidate.iloc[0],nn)
                matrix=g.pivot(index='source_record_id',columns='model_id',values='prediction_eV');truth=g.drop_duplicates('source_record_id').set_index('source_record_id').loc[matrix.index]
                alpha_scores={a:score(truth.actual_eV,(1-a)*matrix[xgb]+a*matrix[nn],truth.evaluation_group)['group_balanced_mae_eV'] for a in [0.,.25,.5,.75,1.]}
                alpha=min(a for a,value in alpha_scores.items() if value<=min(alpha_scores.values())+.005);self.assertEqual(q.ensemble_neural_weight.iloc[0],alpha)
                o=outer[outer.seed==seed].pivot(index='source_record_id',columns='model_id',values='prediction_eV');self.assertTrue(np.allclose(o.Inner_selected_ensemble,(1-alpha)*o.XGB_selected+alpha*o.AIGINN_selected))

    def test_metrics_and_group_bootstrap_replayed(self):
        saved=pd.read_csv(OUT/'model_metrics_by_seed.csv').set_index(['task','model_id','seed'])
        for key,g in self.pred.groupby(['task','model_id','seed']):
            r=saved.loc[key];e=g.prediction_eV-g.actual_eV
            self.assertAlmostEqual(r.mae_eV,float(abs(e).mean()));self.assertAlmostEqual(r.rmse_eV,float(np.sqrt((e**2).mean())));self.assertAlmostEqual(r.mean_bias_eV,float(e.mean()))
            grouped=g.assign(error=abs(e)).groupby('evaluation_group').error.mean();self.assertAlmostEqual(r.group_balanced_mae_eV,float(grouped.mean()));self.assertAlmostEqual(r.max_group_mae_eV,float(grouped.max()))
        group=pd.read_csv(OUT/'per_group_errors.csv.gz')
        for r in pd.read_csv(OUT/'paired_group_bootstrap_comparisons.csv').itertuples():
            matrix=group[group.task==r.task].groupby(['evaluation_group','model_id']).MAE_eV.mean().unstack('model_id');delta=(matrix[r.model_A]-matrix[r.model_B]).dropna().to_numpy()
            self.assertEqual(r.n_paired_groups,len(delta));self.assertAlmostEqual(r.delta_group_MAE_eV,float(delta.mean()))
            rng=np.random.default_rng(22204);draw=np.array([rng.choice(delta,len(delta),replace=True).mean() for _ in range(2000)])
            self.assertTrue(np.allclose([r.lower95_eV,r.upper95_eV],np.quantile(draw,[.025,.975])))

    def test_calibration_labels_excluded_from_fit(self):
        c=pd.read_csv(OUT/'calibration_assignments.csv')
        for name in [n for n in self.state['completed_jobs'] if '_outer' in n]:
            folder=OUT/'jobs'/name;j=json.loads((folder/'job_result.json').read_text());fold=j['outer_fold'];ids=set(c[(c.outer_fold==fold)&(c.role=='proper_train')].source_record_id)
            fits=pd.read_csv(folder/'classical_fit_lineage.csv');parts=json.loads((folder/'classical_training_partitions.json').read_text());row=fits[fits.context.str.contains('splitconformal_GP')].iloc[0]
            self.assertEqual(set(parts[row.partition_id]['source_record_ids']),ids)
        intervals=pd.read_csv(OUT/'calibrated_GP_intervals.csv');self.assertEqual(len(intervals),3362);self.assertTrue((intervals.lower_eV<=intervals.upper_eV).all())

    def test_endpoint_reversal_and_resource_limits(self):
        r=pd.read_csv(OUT/'endpoint_reversal_checks.csv');self.assertTrue(r.passed.all());self.assertTrue((r.max_absolute_prediction_change_eV<=2e-5).all())
        log=pd.read_csv(OUT/'resource_and_fit_log.csv');good=log[log.completed];self.assertTrue((good.maximum_memory_fraction<=.5).all());self.assertTrue((good.peak_RSS_bytes<=1700000000).all())
        self.assertLessEqual(self.state['charged_worker_wall_seconds'],7200);self.assertLessEqual(self.state['estimator_fit_calls'],3500)
        self.assertAlmostEqual(self.state['charged_worker_wall_seconds'],float(log.charged_wall_seconds.sum()));self.assertEqual(self.state['estimator_fit_calls'],int(log.estimator_fit_calls.sum()))
        self.assertTrue((OUT/'failed_attempts/C_outer0_attempt1').is_dir());self.assertTrue((log.status=='live_memory_guard').any())

    def test_saved_models_roundtrip_on_actual_outer_rows(self):
        from inference import predict_features
        arrays=load_arrays();lookup={v:i for i,v in enumerate(self.data.source_record_id)}
        for name in [n for n in self.state['completed_jobs'] if '_outer' in n]:
            folder=OUT/'jobs'/name;pred=pd.read_csv(folder/'outer_predictions.csv')
            for seed,g in pred.groupby('seed'):
                task=g.task.iloc[0];x=g[g.model_id=='XGB_selected'].iloc[:2];indices=np.array([lookup[v] for v in x.source_record_id]);frame=self.data.iloc[indices]
                values=predict_features(frame,task,'XGBoost',folder=folder/f'models_seed{seed}/XGBoost');self.assertTrue(np.allclose(values,x.prediction_eV,atol=1e-9,rtol=0))
                n=g[g.model_id=='AIGINN_selected'].set_index('source_record_id').loc[x.source_record_id];a={k:v[indices] for k,v in arrays.items()};values=predict_features(frame,task,'AIGINN',a,folder/f'models_seed{seed}/AIGINN');self.assertTrue(np.allclose(values,n.prediction_eV,atol=2e-5,rtol=0))

def main():
    start=time.monotonic()
    with (OUT/'test_log.txt').open('w') as stream:r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(GeneralizationTests))
    result=dict(successful=r.wasSuccessful(),tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),seconds=time.monotonic()-start,real_model_training_performed_by_tests=False,residual_target_unit_test='mocked estimator;not counted as empirical model fit')
    dump(OUT/'test_results.json',result);print(json.dumps(result,indent=2))
    if not r.wasSuccessful():print((OUT/'test_log.txt').read_text());raise SystemExit(1)
if __name__=='__main__':main()
