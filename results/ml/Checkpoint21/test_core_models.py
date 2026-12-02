"""Meaningful leakage, population, algorithm and metric-replay checks."""
from pathlib import Path
import sys,json,time,warnings
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold,KFold
from xgboost import XGBRFRegressor,Booster,DMatrix
OUT=Path(__file__).resolve().parent;sys.path[:0]=[str(OUT),str(OUT/'XGBoost')]
from preflight import verify,sha,log
from learning import metrics,weight_values

def main():
    start=time.monotonic();checks=[]
    def check(name,fn):
        try:detail=fn();checks.append(dict(name=name,status='passed',detail=detail))
        except Exception as e:checks.append(dict(name=name,status='failed',detail=repr(e)))
    check('all_previous_checkpoint_bytes_preserved',lambda:bool(verify()))
    protocol=json.loads((OUT/'XGBoost/training_protocol.json').read_text());splits=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv')
    def schemas():
        forbidden={'target_eV','migration_barrier_eV','source_record_id','material_id','framework','connected_group','paper','em_dft','em_bvse'}
        assert all(not forbidden&set(v) for v in protocol['feature_blocks'].values());return 'all numeric block schemas exclude identifiers and target outputs'
    check('feature_schema_target_identifier_exclusion',schemas)
    for task in 'ABC':
        folder=OUT/'XGBoost'/('Task'+task);data=pd.read_csv(OUT/'Data'/('Cathode_Physics_Features_v1.csv' if task=='A' else 'LiTraj_Physics_Features_v1.csv')).set_index('source_record_id',drop=False);data['structure_equivalence_group']=data.structure_group
        if task!='A':data['composition_group']=data.material_id.map(pd.read_csv(OUT/'Data/LiTraj_Structure_Manifest.csv').set_index('material_id').composition_group)
        split=splits[splits.task_population==('A_cathode61' if task=='A' else 'LiTraj1681')];prediction=pd.read_csv(folder/'fold_predictions.csv');lineage=pd.read_csv(folder/'fit_lineage_v2.csv');parts=json.loads((folder/'training_partitions_v2.json').read_text())
        def memberships():
            count=0
            for s in split.itertuples():
                tr=set(s.train_ids.split(';'));te=set(s.test_ids.split(';'));assert not tr&te;assert len(tr|te)==len(data)
                if s.validation!='published_split_replication':assert not set(data.loc[list(tr),s.group_field])&set(data.loc[list(te),s.group_field])
                p=prediction[(prediction.validation==s.validation)&(prediction.split_id==s.split_id)]
                for _,a in p.groupby('model_id'):assert set(a.source_record_id)==te
                prefix=task+':'+s.validation+':'+s.split_id+':'
                for r in lineage[lineage.context.str.startswith(prefix)].itertuples():
                    ids=set(parts[r.partition_id]['source_record_ids']);assert ids<=tr and not ids&te;count+=1
                    if ':inner:' in r.context:
                        fold=int(r.context.rsplit(':',1)[-1]);frame=data.loc[s.train_ids.split(';')];kind=KFold(5,shuffle=False) if s.inner_kind=='published_row5' else GroupKFold(3);folds=list(kind.split(frame,groups=None if s.inner_kind=='published_row5' else frame[s.group_field]));a,b=folds[fold-1];assert ids==set(frame.iloc[a].source_record_id)
            return dict(outer_splits=len(split),verified_fit_calls=count,old_published_equivalence_overlap_is_explicit=True)
        check(task+'_outer_inner_and_prediction_membership',memberships)
        def weighting():
            for r in lineage.itertuples():
                p=parts[r.partition_id];frame=pd.DataFrame(dict(fit_group=p['fit_groups']));w=weight_values(frame,r.weighting);assert np.isclose(w.mean(),r.weight_mean);assert np.isclose(w.min(),r.weight_min);assert np.isclose(w.max(),r.weight_max)
                if r.family=='KNN':assert r.actual_KNN_neighbors<=r.n_train
            return dict(fits=len(lineage),effective_weights_fold_local=True)
        check(task+'_weights_and_small_fold_neighbor_caps',weighting)
        def replay():
            observed=pd.read_csv(folder/'model_comparison.csv')
            for (v,m,seed),p in prediction.groupby(['validation','model_id','seed']):
                reference=observed[(observed.validation==v)&(observed.model_id==m)&(observed.seed==seed)].iloc[0];score=metrics(p.actual_eV,p.prediction_eV,p.evaluation_group,p.material_id if task!='A' else None)
                for k in ['mae_eV','rmse_eV','r2','group_balanced_mae_eV','bias_eV']:assert np.isclose(score[k],reference[k],atol=1e-10,rtol=1e-10),k
            if task!='C':
                for s in split.itertuples():
                    p=prediction[(prediction.validation==s.validation)&(prediction.split_id==s.split_id)&(prediction.model_id=='Median')];assert np.allclose(p.prediction_eV,np.median(data.loc[s.train_ids.split(';')].target_eV),rtol=0,atol=1e-12)
            return 'all reported scores reproduced from saved OOF predictions;median training-only'
        check(task+'_metrics_and_dummy_replayed',replay)
        def top_out():
            cert=json.loads((folder/'removed_input_certificates_v2.json').read_text());assert all(not set(r['removed_features'])&set(r['actual_input_features']) for r in cert);return len(cert)
        check(task+'_actual_top_and_block_inputs_removed',top_out)
    def paired_controls():
        a=pd.read_csv(OUT/'XGBoost/TaskB/fold_predictions.csv');b=pd.read_csv(OUT/'XGBoost/TaskC/fold_predictions.csv');keys=['validation','split_id','source_record_id'];a=a[a.model_id=='Direct_XGB_matched'].set_index(keys).sort_index();b=b[b.model_id=='Direct_XGB_matched'].set_index(keys).sort_index();assert a.index.equals(b.index) and np.array_equal(a.prediction_eV,b.prediction_eV);return len(a)
    check('B_C_matched_endpoint_control_exact_equality',paired_controls)
    def rf_semantics():
        with warnings.catch_warnings():warnings.simplefilter('ignore');model=XGBRFRegressor(n_estimators=7,max_depth=2,n_jobs=1,random_state=2101).fit(np.arange(36).reshape(12,3),np.arange(12))
        booster=model.get_booster();cfg=json.loads(booster.save_config());params=cfg['learner']['gradient_booster']['gbtree_model_param'];assert booster.num_boosted_rounds()==1 and int(params['num_parallel_tree'])==7 and len(booster.get_dump())==7;return dict(boosting_rounds=1,parallel_trees=7,not_sklearn_RF=True)
    check('installed_XGBRF_parallel_tree_semantics',rf_semantics)
    def geometric_correction():
        audit=pd.read_csv(OUT/'XGBoost/RadiusV2/geometry_correction_audit.csv')
        for r in audit.itertuples():
            c=json.loads(r.certificate);assert c['radius_adjusted_search_certified'] and c['omitted_lower_bound_A']>r.corrected_v2_A
        return dict(certified=len(audit),changed=int((audit.delta_A.abs()>1e-8).sum()))
    check('radius_adjusted_search_independent_completeness',geometric_correction)
    report=dict(status='passed' if all(r['status']=='passed' for r in checks) else 'failed',checks=checks,seconds=time.monotonic()-start)
    (OUT/'Tests/core_model_tests_v2.json').write_text(json.dumps(report,indent=2)+'\n');log('core_model_tests_v2',status=report['status'],seconds=report['seconds']);print(json.dumps(report,indent=2))
    if report['status']!='passed':raise SystemExit(1)
if __name__=='__main__':main()
