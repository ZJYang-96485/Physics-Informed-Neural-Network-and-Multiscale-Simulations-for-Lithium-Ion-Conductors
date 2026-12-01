"""Execute the prespecified CP19 nested grouped discovery, then finalize separately.

CP16 M0–M7 results are read as historical references, not retrained. Every new
choice is selected with inner training groups only. No DFT/MD/NN or git writes.
"""
from __future__ import annotations
import argparse,json,os,sys,platform
from datetime import datetime,timezone
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR','/tmp/checkpoint17_mpl')
import numpy as np
import pandas as pd
from importlib.metadata import version

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path[:0]=[str(ROOT),str(R)]
from checkpoint19_preflight import verify,sha,git
from src.models.checkpoint19_training import SelectionEngine,metrics,split_groups,ridge_fit_predict,identifier_hash


def guard():
    verify();gate=json.loads((R/'checkpoint19_feature_gate.json').read_text())
    if gate['status']!='ready_for_exploratory_DFT_barrier_discovery':raise ValueError('Physical-feature gate is not open')
    for name,digest in gate['input_sha256'].items():
        if sha(R/name)!=digest:raise ValueError('Prepared feature/protocol/reference input changed: '+name)
    if sha(ROOT/'src/models/checkpoint19_geometry.py')!=gate['geometry_code_sha256']:raise ValueError('Geometry implementation changed after validation')
    data=pd.read_csv(R/'checkpoint19_modeling_dataset.csv')
    decision=json.loads((R/'checkpoint19_feature_definition_decisions.json').read_text())
    protocol=json.loads((R/'checkpoint19_preregistered_protocol.json').read_text())
    registry=pd.read_csv(R/'checkpoint19_physics_feature_registry.csv').set_index('feature_name')
    for model in ['M2','M8','M9']:
        features=decision['feature_sets'][model]
        if not registry.loc[features,'eligible_for_new_model_selection'].all():raise ValueError('Unapproved model predictor')
        if not np.isfinite(data[features].to_numpy(float)).all():raise ValueError('Incomplete predictor')
    if data.target_units.ne('eV').any() or not np.isfinite(data.migration_barrier_eV).all():raise ValueError('Invalid DFT barrier target')
    return data,decision,protocol,registry,gate


def populations(data):
    frozen=pd.read_csv(R/'checkpoint16_population_fold_manifest.csv')
    for pop,n,g in [('A',71,11),('B',61,10),('B_sensitivity',59,9)]:
        ids=set(frozen.loc[frozen.population==pop,'canonical_path_id'])
        part=data[data.canonical_path_id.isin(ids)].copy()
        if (len(part),part.connected_group.nunique())!=(n,g):raise ValueError('Population definition changed')
        yield pop,part


def prediction_rows(test,pred,train,pop,protocol,split_id,model_id,features,selected_set,parameter_id):
    median=float(np.median(train.migration_barrier_eV))
    rows=[]
    for row,value in zip(test.itertuples(),pred,strict=True):
        actual=float(row.migration_barrier_eV);value=float(value)
        rows.append(dict(origin='CP19_new_fit',run_type='new_prespecified_discovery',hop_length_variant='canonical_except_M9_certified_MIC',
            population=pop,validation_protocol=protocol,split_id=split_id,
            held_out_groups=';'.join(sorted(test.connected_group.unique())),model_id=model_id,
            model_label=model_id,feature_count=len(features),actual_feature_names=';'.join(features),
            selected_feature_set=selected_set,selected_parameter_id=parameter_id,
            canonical_path_id=row.canonical_path_id,source_record_id=row.source_record_id,upstream_jid=row.upstream_jid,
            mobile_ion=row.mobile_ion,connected_group=row.connected_group,
            original_cp4_threefold_fold=int(row.cp4_threefold_fold),actual_barrier_eV=actual,prediction_eV=value,
            residual_eV=actual-value,absolute_error_eV=abs(actual-value),squared_error_eV2=(actual-value)**2,
            training_fold_median_eV=median,n_train=len(train),n_test=len(test),
            n_train_groups=train.connected_group.nunique(),n_test_groups=test.connected_group.nunique(),
            affected_by_robust_hop_correction=int(row.upstream_jid) in {151,338},
            beta_NaVP2O7_attribution_pair=row.source_record_id in {'Devi2025:110','Devi2025:488'}))
    return rows


def summarize(predictions):
    results=[];group_results=[]
    keys=['population','validation_protocol','model_id']
    for (pop,scheme,model),part in predictions.groupby(keys,sort=True):
        if part.canonical_path_id.duplicated().any():raise ValueError('Multiple outer predictions for one record/model/scheme')
        if not np.isfinite(part.prediction_eV).all():raise ValueError('Missing held-out prediction')
        for split_id,section in [('ALL',part),*list(part.groupby('split_id'))]:
            score=metrics(section.actual_barrier_eV,section.prediction_eV,section.connected_group)
            baseline=metrics(section.actual_barrier_eV,section.training_fold_median_eV,section.connected_group)
            results.append(dict(population=pop,validation_protocol=scheme,model_id=model,
                origin=section.origin.iloc[0],aggregation_level='overall' if split_id=='ALL' else 'outer_fold',split_id=split_id,
                **score,training_fold_median_mae_eV=baseline['mae_eV'],
                mae_improvement_vs_median_eV=baseline['mae_eV']-score['mae_eV'],
                mae_improvement_vs_median_pct=100*(baseline['mae_eV']-score['mae_eV'])/baseline['mae_eV'] if baseline['mae_eV'] else np.nan,
                training_fold_median_group_balanced_mae_eV=baseline['group_balanced_mae_eV'],
                group_balanced_mae_improvement_eV=baseline['group_balanced_mae_eV']-score['group_balanced_mae_eV'],
                actual_feature_count_min=int(section.feature_count.min()),actual_feature_count_max=int(section.feature_count.max()),
                negative_raw_predictions=int((section.prediction_eV<0).sum())))
        for group,section in part.groupby('connected_group'):
            score=metrics(section.actual_barrier_eV,section.prediction_eV,section.connected_group)
            baseline=float(abs(section.actual_barrier_eV-section.training_fold_median_eV).mean())
            group_results.append(dict(population=pop,validation_protocol=scheme,model_id=model,connected_group=group,
                **score,median_baseline_mae_eV=baseline,mae_improvement_vs_median_eV=baseline-score['mae_eV'],
                dominant_primary_group=group=='A-C01',prediction_scope='held-out connected group'))
    return pd.DataFrame(results),pd.DataFrame(group_results)


def evaluate():
    data,decision,protocol,registry,gate=guard()
    started=datetime.now(timezone.utc).isoformat()
    source_hashes={str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__),ROOT/'src/models/checkpoint19_training.py']}
    engine=SelectionEngine(decision['feature_sets'],protocol)
    old=pd.read_csv(R/'checkpoint16_oof_predictions.csv')
    old=old[(old.run_type=='primary_ablation')&(old.hop_length_variant=='canonical')].copy()
    old['origin']='CP16_frozen_reference';old['selected_feature_set']=old.model_id
    old['selected_parameter_id']='P0_reference'
    old['actual_feature_names']=old.model_id.map(lambda key:';'.join(decision['feature_sets'][key]))
    new_rows=[];selection_rows=[];outer_registry=[];ridge_count=0
    models_dir=R/'checkpoint19_models';models_dir.mkdir(exist_ok=True)
    for pop,part in populations(data):
        for scheme in ['threefold','LOGO']:
            for split_id,train,test in split_groups(part,scheme):
                context=f'{pop}:{scheme}:{split_id}'
                forbidden=sorted(test.connected_group.unique())
                selected,selection=engine.select(train,context,forbidden_groups=forbidden)
                selection_rows.extend(dict(population=pop,outer_protocol=scheme,outer_split=split_id,**row) for row in selection)
                ridge=ridge_fit_predict(train,test,decision['feature_sets']['M2']);ridge_count+=1
                new_rows.extend(prediction_rows(test,ridge,train,pop,scheme,split_id,'Ridge_M2',decision['feature_sets']['M2'],'M2','Ridge_alpha10'))
                fixed={}
                for model_id in ['M8','M9']:
                    fitted=engine.fit(train,model_id,'P0_reference',context+':fixed_'+model_id)
                    fixed[(model_id,'P0_reference')]=fitted
                    new_rows.extend(prediction_rows(test,fitted.predict(test),train,pop,scheme,split_id,model_id,
                        fitted.features,model_id,'P0_reference'))
                key=(selected['model_id'],selected['parameter_id'])
                fitted=fixed[key] if key in fixed else engine.fit(train,*key,context+':selected')
                new_rows.extend(prediction_rows(test,fitted.predict(test),train,pop,scheme,split_id,'XGB_nested_selection',
                    fitted.features,*key))
                outer_registry.append(dict(population=pop,validation_protocol=scheme,split_id=split_id,
                    selected_feature_set=key[0],selected_parameter_id=key[1],n_train=len(train),n_test=len(test),
                    training_path_ids=';'.join(train.canonical_path_id),held_out_path_ids=';'.join(test.canonical_path_id),
                    training_group_ids=';'.join(sorted(train.connected_group.unique())),held_out_group_ids=';'.join(forbidden),
                    selected_features=';'.join(fitted.features),selection_read_outer_targets=False))
                if pop=='B' and scheme=='threefold':
                    model_path=models_dir/(pop+'_'+scheme+'_'+split_id+'.json')
                    fitted.estimator.save_model(model_path)
                    schema=dict(features=fitted.features,exclusions=fitted.exclusions,model_id=key[0],parameter_id=key[1],
                        train_ids=train.canonical_path_id.tolist(),test_ids=test.canonical_path_id.tolist(),
                        train_groups=sorted(train.connected_group.unique()),test_groups=forbidden,
                        model_sha256=sha(model_path),data_sha256=sha(R/'checkpoint19_modeling_dataset.csv'))
                    model_path.with_suffix('.schema.json').write_text(json.dumps(schema,indent=2)+'\n')
                progress=dict(status='evaluating',last_outer_split=context,XGBoost_fit_calls=engine.fit_count,
                    Ridge_fit_calls=ridge_count,completed_outer_splits=len(outer_registry),started_UTC=started,
                    updated_UTC=datetime.now(timezone.utc).isoformat(),source_code_sha256=source_hashes)
                (R/'checkpoint19_evaluation_progress.json').write_text(json.dumps(progress,indent=2)+'\n')
                print(context,'selected',*key,'features',len(fitted.features),'XGB fits',engine.fit_count,flush=True)
    # This is final configuration selection on all B, not its held-out performance.
    primary=dict(populations(data))['B']
    final_choice,final_scores=engine.select(primary,'final_all_B_configuration_selection',forbidden_groups=[])
    selection_rows.extend(dict(population='B',outer_protocol='final_selection_only',outer_split='ALL_B',**row) for row in final_scores)
    predictions=pd.concat([old,pd.DataFrame(new_rows)],ignore_index=True)
    for (pop,scheme,model),section in predictions.groupby(['population','validation_protocol','model_id']):
        reference=old[(old.population==pop)&(old.validation_protocol==scheme)&(old.model_id=='M0')].set_index('canonical_path_id')
        if set(section.canonical_path_id)!=set(reference.index):raise ValueError('Unpaired held-out population')
        if not np.allclose(section.training_fold_median_eV,reference.loc[section.canonical_path_id,'prediction_eV'],atol=1e-12,rtol=0):
            raise ValueError('Training-fold median differs from frozen reference')
    comparisons,groups=summarize(predictions)
    outputs={'checkpoint19_oof_predictions.csv':predictions,'checkpoint19_model_comparison.csv':comparisons,
        'checkpoint19_group_error_summary.csv':groups,'checkpoint19_hyperparameter_sensitivity.csv':pd.DataFrame(selection_rows),
        'checkpoint19_outer_selection_manifest.csv':pd.DataFrame(outer_registry),
        'checkpoint19_fit_lineage.csv':pd.DataFrame(engine.fit_lineage)}
    for name,frame in outputs.items():frame.to_csv(R/name,index=False)
    choice=dict(selected_feature_set=final_choice['model_id'],selected_parameter_id=final_choice['parameter_id'],
        selection_inner_group_balanced_mae_eV=final_choice['group_balanced_mae_eV'],
        selection_inner_pooled_mae_eV=final_choice['mae_eV'],
        selection_scores_are_not_generalization_performance=True,
        feature_candidates=decision['feature_sets'][final_choice['model_id']],
        parameters={**protocol['common_XGBoost_parameters'],**protocol['parameter_candidates'][final_choice['parameter_id']],
                    'importance_type':'gain'},population='B',training_paths=61,training_groups=10,
        training_dataset_sha256=sha(R/'checkpoint19_modeling_dataset.csv'),
        feature_gate_sha256=sha(R/'checkpoint19_feature_gate.json'),protocol_sha256=sha(R/'checkpoint19_preregistered_protocol.json'),
        selection_rule=protocol['selection'],source_code_sha256=source_hashes,
        selected_UTC=datetime.now(timezone.utc).isoformat(),final_estimator_fitted=False)
    (R/'checkpoint19_selected_configuration.json').write_text(json.dumps(choice,indent=2,allow_nan=False)+'\n')
    result=dict(status='grouped_discovery_complete_final_fit_and_presentation_pending',started_UTC=started,
        finished_UTC=datetime.now(timezone.utc).isoformat(),XGBoost_fit_calls=engine.fit_count,Ridge_fit_calls=ridge_count,
        historical_CP16_model_refits=0,outer_splits=len(outer_registry),final_choice=choice,
        outputs_sha256={name:sha(R/name) for name in outputs},source_code_sha256=source_hashes,
        no_DFT_MD_NN=True,no_commit_push=True)
    for name,digest in source_hashes.items():
        if sha(ROOT/name)!=digest:raise ValueError('Model source changed during discovery')
    (R/'checkpoint19_evaluation_manifest.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    verify();print('Discovery complete; final XGBoost estimator not fitted yet.',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--evaluate',action='store_true');args=parser.parse_args()
    if not args.evaluate:parser.error('Explicit --evaluate required to fit the prespecified models')
    evaluate()
