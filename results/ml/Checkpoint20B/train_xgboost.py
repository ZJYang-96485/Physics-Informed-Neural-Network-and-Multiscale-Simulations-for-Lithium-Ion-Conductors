"""Controlled CP20B cathode experiments across the four audited protocols."""
from pathlib import Path
import json,sys,time
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT)]
from preflight import initialize,verify,log,sha,A
from learning import Fitted,choose,metrics,FIT_LOG,WARNING_LOG,weights,export_fit,predict_export

def main():
    initialize();began=time.monotonic();folder=OUT/'XGBoost';protocol=json.loads((folder/'training_protocol.json').read_text())
    if (folder/'evaluation_manifest.json').exists():raise FileExistsError('Evaluation already completed; version a new experiment')
    data=pd.read_csv(OUT/'Validation/cathode_modeling_table.csv');data=data.set_index('source_record_id',drop=False)
    splits=pd.read_csv(OUT/'Validation/split_manifest.csv');recipes=protocol['recipes'];blocks=protocol['feature_blocks']
    predictions=[];inner_results=[];selections=[];deletion=[]
    for n,split in enumerate(splits.itertuples(),1):
        if not split.nested_selection_eligible:raise ValueError('Insufficient independent training groups: '+split.split_id)
        context=split.protocol+':'+split.validation+':'+split.split_id
        train=data.loc[split.train_ids.split(';')].copy();test=data.loc[split.test_ids.split(';')].copy()
        train['fit_group']=train[split.grouping_field];test['fit_group']=test[split.grouping_field]
        if set(train.fit_group)&set(test.fit_group):raise ValueError('Outer groups overlap')
        selected,trials=choose(train,recipes,blocks,context,forbidden_ids=test.source_record_id)
        inner_results.extend(dict(protocol=split.protocol,validation=split.validation,split_id=split.split_id,**row) for row in trials)
        comparisons={name:{'kind':name,'feature_block':'CP19_12','weighting':'unweighted'} for name in ['Median','BalancedMedian','Ridge','GP']}
        comparisons.update(recipes);comparisons['Nested_selected']=recipes[selected]
        for name,recipe in comparisons.items():
            model=Fitted(recipe,blocks[recipe['feature_block']],context+':outer:'+name).fit(train);values,sd=model.predict(test)
            spread=np.full(len(test),np.nan)
            if name=='Nested_selected':
                sampled=[]
                for group in np.random.default_rng(404).permutation(sorted(train.fit_group.unique()))[:12]:
                    reduced=train[train.fit_group!=group]
                    if reduced.fit_group.nunique()<2:continue
                    dropped=Fitted(recipe,blocks[recipe['feature_block']],context+':delete:'+str(group)).fit(reduced)
                    sampled.append(dropped.predict(test)[0]);deletion.append(dict(protocol=split.protocol,validation=split.validation,split_id=split.split_id,dropped_group=group,remaining_groups=reduced.fit_group.nunique()))
                if len(sampled)>1:spread=np.std(sampled,axis=0,ddof=1)
                selections.append(dict(protocol=split.protocol,validation=split.validation,split_id=split.split_id,selected_recipe=selected,features=';'.join(model.transformer.names),training_ids=split.train_ids,test_ids=split.test_ids,n_train=len(train),n_test=len(test)))
            for i,row in enumerate(test.itertuples()):
                predictions.append(dict(protocol=split.protocol,validation=split.validation,split_id=split.split_id,model_id=name,
                  source_record_id=row.source_record_id,mobile_ion=row.mobile_ion,CP19_connected_group=row.connected_group,
                  evaluation_group=getattr(row,split.grouping_field),actual_barrier_eV=row.migration_barrier_eV,prediction_eV=float(values[i]),
                  residual_eV=float(row.migration_barrier_eV-values[i]),absolute_error_eV=float(abs(row.migration_barrier_eV-values[i])),
                  GP_conditional_SD_eV=float(sd[i]),delete_group_model_spread_eV=float(spread[i]),uncertainty_calibrated=False,
                  n_train=len(train),n_test=len(test),selected_recipe=selected if name=='Nested_selected' else name,seed=404,negative_raw_prediction=values[i]<0))
        # Fixed model and weighting are identical across all original nine blocks.
        for name in protocol['original_nine_block_ids']:
            recipe=protocol['feature_ablation_recipe']|{'interaction_mode':'none'}
            model=Fitted(recipe,blocks[name],context+':ablation:'+name).fit(train);values,_=model.predict(test)
            for value,row in zip(values,test.itertuples()):
                predictions.append(dict(protocol=split.protocol,validation=split.validation,split_id=split.split_id,model_id='Ablation_'+name,source_record_id=row.source_record_id,mobile_ion=row.mobile_ion,CP19_connected_group=row.connected_group,
                  evaluation_group=getattr(row,split.grouping_field),actual_barrier_eV=row.migration_barrier_eV,prediction_eV=float(value),residual_eV=float(row.migration_barrier_eV-value),absolute_error_eV=float(abs(row.migration_barrier_eV-value)),uncertainty_calibrated=False,n_train=len(train),n_test=len(test),seed=404,negative_raw_prediction=value<0))
        # Multi-seed sensitivity was fixed before new evaluation; never pick a seed.
        if split.protocol=='A_historical':
            for name in ['X0_CP19_fixed','X2_endpoint_depth2']:
                for seed in [405,406]:
                    recipe=json.loads(json.dumps(recipes[name]));recipe['parameters']['random_state']=seed
                    model=Fitted(recipe,blocks[recipe['feature_block']],context+f':seed:{name}:{seed}').fit(train);values,_=model.predict(test)
                    for value,row in zip(values,test.itertuples()):
                        predictions.append(dict(protocol=split.protocol,validation=split.validation,split_id=split.split_id,model_id=name,source_record_id=row.source_record_id,mobile_ion=row.mobile_ion,CP19_connected_group=row.connected_group,evaluation_group=getattr(row,split.grouping_field),actual_barrier_eV=row.migration_barrier_eV,prediction_eV=float(value),residual_eV=float(row.migration_barrier_eV-value),absolute_error_eV=float(abs(row.migration_barrier_eV-value)),seed=seed,uncertainty_calibrated=False,n_train=len(train),n_test=len(test),negative_raw_prediction=value<0))
        pd.DataFrame(predictions).to_csv(folder/'fold_predictions.partial.csv',index=False)
        print(f'{n}/{len(splits)} {context} selected={selected}',flush=True)
    frame=pd.DataFrame(predictions);frame.to_csv(folder/'fold_predictions.csv',index=False);(folder/'fold_predictions.partial.csv').unlink()
    pd.DataFrame(inner_results).to_csv(folder/'inner_selection.csv',index=False);pd.DataFrame(selections).to_csv(folder/'outer_selection.csv',index=False)
    pd.DataFrame(FIT_LOG).to_csv(folder/'fit_lineage.csv',index=False);pd.DataFrame(WARNING_LOG,columns=['context','message']).to_csv(folder/'fit_warnings.csv',index=False)
    pd.DataFrame(deletion).to_csv(folder/'delete_group_manifest.csv',index=False)
    overall=[];folds=[];groups=[];ions=[];strata=[]
    for (p,v,m,seed),part in frame.groupby(['protocol','validation','model_id','seed']):
        base=dict(protocol=p,validation=v,model_id=m,seed=int(seed))
        score=metrics(part.actual_barrier_eV,part.prediction_eV,part.evaluation_group)
        overall.append(base|score|dict(bias_eV=part.residual_eV.mean(),negative_predictions=int(part.negative_raw_prediction.sum())))
        for split,g in part.groupby('split_id'):folds.append(base|dict(split_id=split)|metrics(g.actual_barrier_eV,g.prediction_eV,g.evaluation_group))
        for group,g in part.groupby('evaluation_group'):groups.append(base|dict(evaluation_group=group)|metrics(g.actual_barrier_eV,g.prediction_eV,g.evaluation_group)|dict(bias_eV=g.residual_eV.mean()))
        for ion,g in part.groupby('mobile_ion'):ions.append(base|dict(mobile_ion=ion)|metrics(g.actual_barrier_eV,g.prediction_eV,g.evaluation_group)|dict(bias_eV=g.residual_eV.mean()))
        for name,g in [('target>=1eV',part[part.actual_barrier_eV>=1]),('C01',part[part.CP19_connected_group=='A-C01']),('score_without_C01',part[part.CP19_connected_group!='A-C01'])]:
            if len(g):strata.append(base|dict(stratum=name,scope='saved-prediction diagnosis, not refitting or target-based selection')|metrics(g.actual_barrier_eV,g.prediction_eV,g.evaluation_group)|dict(bias_eV=g.residual_eV.mean()))
    comparison=pd.DataFrame(overall);comparison.to_csv(folder/'model_comparison.csv',index=False)
    pd.DataFrame(folds).to_csv(folder/'fold_metrics.csv',index=False);pd.DataFrame(groups).to_csv(folder/'group_metrics.csv',index=False);pd.DataFrame(ions).to_csv(folder/'ion_metrics.csv',index=False);pd.DataFrame(strata).to_csv(folder/'stratified_errors.csv',index=False)
    comparison[comparison.model_id.str.startswith('Ablation_')].to_csv(folder/'feature_ablation.csv',index=False)
    comparison[comparison.model_id.isin(['X0_CP19_fixed','X1_group_weighted','S0_tempered_core','X2_endpoint_depth2','S1_unweighted_endpoint','S2_tempered_endpoint','BalancedMedian','Median'])].to_csv(folder/'weighting_sensitivity.csv',index=False)
    comparison[comparison.model_id.isin(['S3_unconstrained_motifs','S4_within_block_motifs','S5_cross_block_motifs'])].to_csv(folder/'interaction_sensitivity.csv',index=False)
    # Repeat the same inner rule on allB; outer scores never set final parameters.
    full=data.copy();full['fit_group']=full.connected_group
    selected,trials=choose(full,recipes,blocks,'final_all_B')
    final=Fitted(recipes[selected],blocks[recipes[selected]['feature_block']],'final_all_B:fit').fit(full)
    state=export_fit(final,folder/'models','exploratory_xgb_v1')
    original=final.predict(full)[0];restored=predict_export(full,folder/'models','exploratory_xgb_v1')
    if not np.array_equal(original,restored):raise RuntimeError('Final model roundtrip differs')
    pd.DataFrame(trials).to_csv(folder/'final_training_only_selection.csv',index=False)
    final_manifest=dict(status='exploratory_fit_pending_promotion_assessment',selected_recipe=selected,selection='all-B inner-group rule, not best outer MAE',
      training_paths=61,grouping='ten original CP19 connected groups',state=state,protocol_sha256=sha(folder/'training_protocol.json'),
      validation_performance_is_selection_procedure=True,roundtrip_exact=True,no_CP19_replacement=True)
    (folder/'selected_model_manifest.json').write_text(json.dumps(final_manifest,indent=2)+'\n')
    pd.DataFrame(FIT_LOG).to_csv(folder/'fit_lineage.csv',index=False)
    manifest=dict(status='complete',elapsed_seconds=time.monotonic()-began,outer_splits=len(splits),fit_calls=len(FIT_LOG),
      protocol_sha256=sha(folder/'training_protocol.json'),split_sha256=sha(OUT/'Validation/split_manifest.csv'),
      output_sha256={p.name:sha(p) for p in folder.glob('*.csv')},final_selected_recipe=selected,
      no_additional_data_or_target_deletions=True,new154_in_training=False)
    (folder/'evaluation_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');log('XGBoost_controlled_evaluation_complete',command=' '.join(sys.argv),**manifest);verify();print(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
