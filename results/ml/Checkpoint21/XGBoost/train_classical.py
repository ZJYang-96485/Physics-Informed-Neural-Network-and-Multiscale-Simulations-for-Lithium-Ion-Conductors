"""Controlled TaskA/B/C model comparisons; no outer-score optimization."""
from pathlib import Path
import argparse,json,sys,time,copy
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT),str(OUT/'XGBoost')]
from preflight import initialize,verify,sha,log
from learning import Fitted,select,metrics,FIT_LOG,PARTITIONS,WARNINGS,export_xgb,predict_export

def main(task):
    initialize();started=time.monotonic();folder=OUT/'XGBoost'/('Task'+task);folder.mkdir(exist_ok=True,parents=True)
    if (folder/'evaluation_manifest.json').exists():raise FileExistsError('Preserve completed experiment')
    protocol=json.loads((OUT/'XGBoost/training_protocol.json').read_text());blocks=protocol['feature_blocks'];recipes=protocol['multifidelity_recipes' if task=='C' else 'endpoint_recipes'];seed=protocol['primary_seed']
    file='Cathode_Physics_Features_v1.csv' if task=='A' else 'LiTraj_Physics_Features_v1.csv';data=pd.read_csv(OUT/'Data'/file).set_index('source_record_id',drop=False)
    if task!='A':
        parent=pd.read_csv(OUT/'Data/LiTraj_Structure_Manifest.csv').set_index('material_id');data['structure_equivalence_group']=data.structure_group;data['composition_group']=data.material_id.map(parent.composition_group)
    split=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv');split=split[split.task_population==('A_cathode61' if task=='A' else 'LiTraj1681')]
    baseline=protocol['endpoint_recipes']['XGB_shallow'];rf=protocol['endpoint_recipes']['RF_leaf2'];predictions=[];trials=[];selections=[];importance=[];topout=[]
    historical=pd.read_csv(ROOT/'results/ml/Checkpoint20B/XGBoost/fold_predictions.csv') if task=='A' else None
    def save_predictions(s,test,model_id,fit,values,selected,sd=None):
        for j,row in enumerate(test.itertuples()):
            predictions.append(dict(task=task,population='cathode61_reported_Em' if task=='A' else 'LiTraj1681_DFT_original_range',validation=s.validation,split_id=s.split_id,model_id=model_id,
              selected_recipe=selected,source_record_id=row.source_record_id,material_id=getattr(row,'material_id',''),mobile_ion=getattr(row,'mobile_ion','Li'),
              evaluation_group=getattr(row,s.group_field),actual_eV=row.target_eV,prediction_eV=float(values[j]),residual_eV=float(row.target_eV-values[j]),absolute_error_eV=float(abs(row.target_eV-values[j])),
              n_train=len(s.train_ids.split(';')),n_test=len(test),seed=seed,GP_conditional_SD_eV=float(sd[j]) if sd is not None else np.nan,uncertainty_calibrated=False,negative_raw_prediction=values[j]<0))
    for n,s in enumerate(split.itertuples(),1):
        train=data.loc[s.train_ids.split(';')].copy();test=data.loc[s.test_ids.split(';')].copy();train['fit_group']=train[s.group_field];test['fit_group']=test[s.group_field]
        if set(train.source_record_id)&set(test.source_record_id):raise ValueError('Outer record overlap')
        if s.validation!='published_split_replication' and set(train.fit_group)&set(test.fit_group):raise ValueError('Outer group overlap')
        context=task+':'+s.validation+':'+s.split_id
        if s.inner_kind!='fixed_control_only':
            winner,families,inner=select(train,recipes,blocks,context,s.inner_kind,forbidden=test.source_record_id)
            trials.extend(dict(task=task,validation=s.validation,split_id=s.split_id,**r) for r in inner)
            chosen={family:recipes[name]|dict(recipe_id=name) for family,name in families.items()};chosen['Nested_selected']=recipes[winner]|dict(recipe_id=winner)
            selections.append(dict(task=task,validation=s.validation,split_id=s.split_id,winner=winner,within_family=json.dumps(families,sort_keys=True),train_ids=s.train_ids,test_ids=s.test_ids))
        else:
            chosen={'Median':dict(family='Median',parameters={},weighting='unweighted',feature_block='CP19_12'),'XGB':baseline|dict(recipe_id='fixed_XGB_shallow'),'RF':rf|dict(recipe_id='fixed_RF_leaf2')}
            if task=='C':chosen.update(Raw_BVSE=recipes['Raw_BVSE'],XGB_BVSE=recipes['XGB_shallow'],Residual_XGB=recipes['Residual_XGB'])
        chosen['Direct_XGB_matched']=baseline|dict(recipe_id='XGB_shallow')
        if task=='C':chosen['Direct_RF_matched']=rf|dict(recipe_id='RF_leaf2')
        fits={}
        for model_id,recipe in chosen.items():
            fitted=Fitted(recipe,blocks,context+':outer:'+model_id).fit(train);value,sd=fitted.predict(test,return_std=True);fits[model_id]=fitted;save_predictions(s,test,model_id,fitted,value,recipe.get('recipe_id',model_id),sd)
        # Ablations and diagnostic sensitivities are fixed and never re-enter selection.
        if s.inner_kind!='fixed_control_only':
            for block in ['CP19_12','CP20A_35','Literature_Voronoi','Local_Coordination','Neighbor_Chemistry','Free_Space','Edge_Geometry','Persistent_Topology','Combined_Physics','Coordination_2p5_sensitivity','Coordination_3p5_sensitivity']:
                recipe=copy.deepcopy(baseline);recipe['feature_block']=block
                if task=='C':recipe['use_BVSE']=True
                fit=Fitted(recipe,blocks,context+':ablation:'+block).fit(train);save_predictions(s,test,'Block_'+block,fit,fit.predict(test),'fixed_'+block)
            for weighting in ['unweighted','equal_group','tempered']:
                for family,base in [('XGB',baseline),('RF',rf)]:
                    recipe=copy.deepcopy(base);recipe['weighting']=weighting
                    if task=='C':recipe['use_BVSE']=True
                    fit=Fitted(recipe,blocks,context+':weight:'+family+':'+weighting).fit(train);save_predictions(s,test,'Weight_'+family+'_'+weighting,fit,fit.predict(test),'fixed_'+weighting)
            for loss in ['squared','absolute','pseudohuber','log1p']:
                recipe=copy.deepcopy(baseline)
                if task=='C':recipe['use_BVSE']=True
                if loss=='absolute':recipe['parameters']['objective']='reg:absoluteerror'
                if loss=='pseudohuber':recipe['parameters'].update(objective='reg:pseudohubererror',huber_slope=.25,min_child_weight=1)
                if loss=='log1p':recipe['target_mode']='log1p'
                fit=Fitted(recipe,blocks,context+':loss:'+loss).fit(train);save_predictions(s,test,'Loss_'+loss,fit,fit.predict(test),'fixed_'+loss)
            # Fixed tree SHAP and training-only top-feature removal.
            recipe=copy.deepcopy(baseline)
            if task=='C':recipe['use_BVSE']=True
            fixed=Fitted(recipe,blocks,context+':interpretation').fit(train);contrib,names=fixed.native_shap(test);training_contrib,_=fixed.native_shap(train)
            train_importance=abs(training_contrib[:,:-1]).mean(axis=0);rank=np.argsort(-train_importance,kind='stable');top=names[int(rank[0])]
            for j,name in enumerate(names):importance.append(dict(task=task,validation=s.validation,split_id=s.split_id,seed=2101,feature_name=name,training_mean_abs_SHAP=float(train_importance[j]),heldout_mean_abs_SHAP=float(abs(contrib[:,j]).mean()),in_training_selected_schema=True))
            reduced=list(k for k in blocks[recipe['feature_block']] if k!=top);reduced_recipe=recipe|dict(feature_block='top_removed',use_BVSE=bool(recipe.get('use_BVSE',False) and top!='BVSE_input_eV'));newblocks=blocks|dict(top_removed=reduced)
            fit=Fitted(reduced_recipe,newblocks,context+':remove_training_top:'+top).fit(train);value=fit.predict(test);save_predictions(s,test,'Leave_training_top_feature_out',fit,value,'removed_'+top);topout.append(dict(task=task,validation=s.validation,split_id=s.split_id,removed_feature=top,selection='training TreeSHAP only',outer_targets_used=False))
            # Held-out block permutations: correlated/possibly unreal samples, not causal.
            rng=np.random.default_rng(2101);reference=metrics(test.target_eV,fixed.predict(test),test.fit_group)['group_balanced_mae_eV']
            for block in ['Literature_Voronoi','Neighbor_Chemistry','Edge_Geometry','Persistent_Topology']:
                selected=[k for k in blocks[block] if k not in blocks['CP19_12'] and k in fixed.transformer.names]
                if not selected:continue
                changed=test.copy();order=rng.permutation(len(test));changed.loc[:,selected]=test[selected].to_numpy()[order]
                score=metrics(test.target_eV,fixed.predict(changed),test.fit_group)['group_balanced_mae_eV'];importance.append(dict(task=task,validation=s.validation,split_id=s.split_id,seed=2101,feature_name='BLOCK:'+block,heldout_permutation_delta_gMAE=score-reference,permutation_definition='joint block permutation among held-out paths;score uses held-out groups;not a valid materials intervention'))
            for otherseed in [2102,2103]:
                rec=copy.deepcopy(recipe);rec['parameters']['random_state']=otherseed;fit=Fitted(rec,blocks,context+':seed:'+str(otherseed)).fit(train);value=fit.predict(test)
                before=len(predictions);save_predictions(s,test,'Seed_'+str(otherseed),fit,value,'fixed_XGB')
                for record in predictions[before:]:record['seed']=otherseed
                contrib,names=fit.native_shap(test)
                for j,name in enumerate(names):importance.append(dict(task=task,validation=s.validation,split_id=s.split_id,seed=otherseed,feature_name=name,heldout_mean_abs_SHAP=float(abs(contrib[:,j]).mean()),in_training_selected_schema=True))
        if task=='A':
            raw_protocol,validation=s.validation.rsplit('_',1);validation='threefold' if validation=='threefold' else 'LOGO'
            for old_id,label in [('Median','CP20B_median_saved'),('Nested_selected','CP20B_nested_saved'),('X2_endpoint_depth2','CP20B_physical_X2_saved')]:
                old=historical[(historical.protocol==raw_protocol)&(historical.validation==validation)&(historical.split_id==s.split_id)&(historical.model_id==old_id)&(historical.seed==404)].set_index('source_record_id').loc[test.source_record_id]
                assert np.allclose(old.actual_barrier_eV,test.target_eV,rtol=0,atol=1e-12);save_predictions(s,test,label,None,old.prediction_eV.to_numpy(),'preserved_OOF_not_refitted')
        pd.DataFrame(predictions).to_csv(folder/'fold_predictions.partial.csv',index=False)
        print('Task',task,n,'/',len(split),s.validation,s.split_id,flush=True)
    frame=pd.DataFrame(predictions);frame.to_csv(folder/'fold_predictions.csv',index=False);(folder/'fold_predictions.partial.csv').unlink()
    overall=[];group_scores=[];high=[];ion=[]
    for (validation,model,seed),part in frame.groupby(['validation','model_id','seed']):
        base=dict(task=task,validation=validation,model_id=model,seed=int(seed));mat=part.material_id if task!='A' else None
        overall.append(base|metrics(part.actual_eV,part.prediction_eV,part.evaluation_group,mat))
        for g,rows in part.groupby('evaluation_group'):group_scores.append(base|dict(evaluation_group=g)|metrics(rows.actual_eV,rows.prediction_eV,rows.evaluation_group,rows.material_id if task!='A' else None))
        for element,rows in part.groupby('mobile_ion'):ion.append(base|dict(mobile_ion=element)|metrics(rows.actual_eV,rows.prediction_eV,rows.evaluation_group))
        for cutoff in [1.,2.]:
            rows=part[part.actual_eV>=cutoff]
            if len(rows):high.append(base|dict(target_at_least_eV=cutoff)|metrics(rows.actual_eV,rows.prediction_eV,rows.evaluation_group,rows.material_id if task!='A' else None))
    comparison=pd.DataFrame(overall);comparison.to_csv(folder/'model_comparison.csv',index=False);pd.DataFrame(group_scores).to_csv(folder/'structure_metrics.csv',index=False);pd.DataFrame(high).to_csv(folder/'high_barrier_analysis.csv',index=False);pd.DataFrame(ion).to_csv(folder/'ion_metrics.csv',index=False)
    pd.DataFrame(trials).to_csv(folder/'inner_selection.csv',index=False);pd.DataFrame(selections).to_csv(folder/'outer_selection.csv',index=False);pd.DataFrame(importance).to_csv(folder/'feature_importance_stability.csv',index=False);pd.DataFrame(topout).to_csv(folder/'leave_top_feature_out_manifest.csv',index=False)
    comparison[comparison.model_id.str.startswith('Block_')].to_csv(folder/'feature_ablation.csv',index=False)
    # Preserve a genuine standalone gradient-boosting model even if another family wins.
    full=data.copy();full['fit_group']=full.connected_group if task=='A' else full.structure_equivalence_group
    xgb_candidates={k:v for k,v in recipes.items() if v['family']=='XGB'};winner,families,inner=select(full,xgb_candidates,blocks,task+':final_all','group3')
    fitted=Fitted(xgb_candidates[winner]|dict(recipe_id=winner),blocks,task+':final_all:fit').fit(full);export_xgb(fitted,folder/'models','xgboost_v1')
    assert np.array_equal(fitted.predict(full),predict_export(full,folder/'models','xgboost_v1'))
    pd.DataFrame(inner).to_csv(folder/'final_training_only_selection.csv',index=False)
    (folder/'selected_model_manifest.json').write_text(json.dumps(dict(status='exploratory_pending_cross_protocol_promotion_audit',selected_XGB_recipe=winner,family='XGBRegressor genuine gradient boosting',training_records=len(full),target='reported cathode Em' if task=='A' else 'original LiTraj DFT energy-profile range',units='eV',BVSE_source='paired preconditioner, not separate122k labels' if task=='C' else None,all_data_refit_not_OOF=True,roundtrip_exact=True,model_state_sha256=sha(folder/'models/xgboost_v1.state.json')),indent=2)+'\n')
    pd.DataFrame(FIT_LOG).to_csv(folder/'fit_lineage.csv',index=False);(folder/'training_partitions.json').write_text(json.dumps(PARTITIONS,separators=(',',':'))+'\n');pd.DataFrame(WARNINGS,columns=['context','message']).to_csv(folder/'warnings.csv',index=False)
    manifest=dict(status='complete',task=task,records=len(data),outer_splits=len(split),fit_calls=len(FIT_LOG),seconds=time.monotonic()-started,selected_XGB_recipe=winner,
      protocol_sha256=sha(OUT/'XGBoost/training_protocol.json'),implementation_contract_sha256=sha(OUT/'XGBoost/training_implementation_contract_v1.json'),data_sha256=sha(OUT/'Data'/file),split_sha256=sha(OUT/'Data/Validation_Split_Manifest_v1.csv'),
      software='main environment versions preserved from preflight;no package substitutions',new154_in_training=False,targets_unchanged=True,
      output_sha256={p.name:sha(p) for p in folder.glob('*.csv')})
    (folder/'evaluation_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');log('classical_task_complete',command=' '.join(sys.argv),**manifest);verify();print(json.dumps({k:v for k,v in manifest.items() if k!='output_sha256'},indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--task',choices=['A','B','C'],required=True);args=parser.parse_args()
    with threadpool_limits(limits=1):main(args.task)
