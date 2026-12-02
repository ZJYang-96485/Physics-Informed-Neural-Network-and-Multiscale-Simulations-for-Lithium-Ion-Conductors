"""Matched XGB/ALIGNN cooperative study; inner-group ensemble weights only."""
from pathlib import Path
import json,sys,time,argparse
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold
from threadpoolctl import threadpool_limits
OUT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(OUT),str(OUT/'XGBoost'),str(OUT/'IonPath_ALIGNN')]
from preflight import verify,sha,log
from learning import Fitted,metrics,FIT_LOG,PARTITIONS,export_xgb
from readouts import load_population,FeatureTransform,fit_readout,predict_readout,export_readout,LINEAGE

def models_for_partition(task,data,arrays,indices,groupfield,context,views=True):
    frame=data.copy();frame['fit_group']=frame[groupfield];protocol=json.loads((OUT/'XGBoost/training_protocol.json').read_text());blocks=protocol['feature_blocks'];base=protocol['endpoint_recipes']['XGB_shallow'];dimension=8 if task=='A' else 32
    transform=FeatureTransform(dimension).fit(arrays,frame,indices);z=transform.transform(arrays,frame,np.arange(len(frame)))['z'].numpy();names=['graph_PC_'+str(i+1) for i in range(z.shape[1])];frame=pd.concat([frame.reset_index(drop=True),pd.DataFrame(z,columns=names)],axis=1)
    blocks=blocks|dict(embedding=names,physics_embedding=blocks['Combined_Physics']+names)
    choices={'physics':('Combined_Physics',False),'embedding':('embedding',False),'physics_embedding':('physics_embedding',False)} if views else {}
    if task=='C':choices.update(physics_BVSE=('Combined_Physics',True),physics_embedding_BVSE=('physics_embedding',True))
    if not views:choices={'ensemble_XGB_component':('Combined_Physics',task=='C')}
    fitted={k:Fitted(base|dict(feature_block=b,use_BVSE=bv),blocks,context+':'+k).fit(frame.iloc[indices]) for k,(b,bv) in choices.items()}
    ridge=fit_readout(task,'Frozen_Ridge',data,arrays,indices,groupfield,context+':independent_neural_Ridge');return frame,fitted,ridge

def ensemble_selection(task,data,arrays,train,groupfield,context):
    rows=[];train=np.asarray(train);groups=data.iloc[train][groupfield].to_numpy()
    for inner,(a,b) in enumerate(GroupKFold(3).split(train,groups=groups),1):
        tr,va=train[a],train[b];assert not set(data.iloc[tr][groupfield])&set(data.iloc[va][groupfield]);frame,fits,ridge=models_for_partition(task,data,arrays,tr,groupfield,context+':inner'+str(inner),views=False);px=fits['ensemble_XGB_component'].predict(frame.iloc[va]);pn=predict_readout(ridge,data,arrays,va)
        for idx,x,n in zip(va,px,pn):rows.append(dict(source_record_id=data.iloc[idx].source_record_id,group=data.iloc[idx][groupfield],actual_eV=data.iloc[idx].target_eV,xgb_eV=float(x),neural_eV=float(n),inner_fold=inner))
    p=pd.DataFrame(rows);trials=[]
    for alpha in [0.,.25,.5,.75,1.]:trials.append(dict(neural_weight=alpha,**metrics(p.actual_eV,(1-alpha)*p.xgb_eV+alpha*p.neural_eV,p.group)))
    best=min(x['group_balanced_mae_eV'] for x in trials);alpha=min(x['neural_weight'] for x in trials if x['group_balanced_mae_eV']<=best+.005)
    return alpha,p,trials

def main(task):
    verify();start=time.monotonic();folder=OUT/'Hybrid'/('Task'+task);folder.mkdir(exist_ok=True,parents=True)
    if (folder/'evaluation_manifest.json').exists():raise FileExistsError('Preserve cooperative result')
    data,arrays=load_population(task);lookup={s:i for i,s in enumerate(data.source_record_id)};splits=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv');splits=splits[(splits.task_population==('A_cathode61' if task=='A' else 'LiTraj1681'))&(splits.inner_kind!='fixed_control_only')];rows=[];selected=[];inner_rows=[]
    for n,s in enumerate(splits.itertuples(),1):
        tr=np.array([lookup[x] for x in s.train_ids.split(';')]);te=np.array([lookup[x] for x in s.test_ids.split(';')]);alpha,inner,trials=ensemble_selection(task,data,arrays,tr,s.group_field,task+':'+s.validation+':'+s.split_id);inner_rows.extend(dict(validation=s.validation,split_id=s.split_id,**r) for r in inner.to_dict('records'));selected.extend(dict(validation=s.validation,split_id=s.split_id,selected_alpha=alpha,selected=r['neural_weight']==alpha,outer_targets_used=False,**r) for r in trials)
        frame,models,ridge=models_for_partition(task,data,arrays,tr,s.group_field,task+':'+s.validation+':'+s.split_id+':outer');values={k:f.predict(frame.iloc[te]) for k,f in models.items()};pn=predict_readout(ridge,data,arrays,te);px=values['physics_BVSE' if task=='C' else 'physics'];values.update(neural_Ridge=pn,inner_selected_ensemble=(1-alpha)*px+alpha*pn)
        for name,p in values.items():
            for idx,value,x,nval in zip(te,p,px,pn):
                r=data.iloc[idx];rows.append(dict(task=task,validation=s.validation,split_id=s.split_id,model_id=name,source_record_id=r.source_record_id,evaluation_group=r[s.group_field],material_id=r.get('material_id',''),actual_eV=r.target_eV,prediction_eV=float(value),ensemble_neural_weight=alpha,component_disagreement_eV=float(abs(x-nval)),uncertainty_calibrated=False))
        print('Cooperative',task,n,'/',len(splits),s.validation,s.split_id,'alpha',alpha,flush=True)
    pred=pd.DataFrame(rows);pred.to_csv(folder/'fold_predictions.csv',index=False);scores=[];errors=[]
    for (v,m),p in pred.groupby(['validation','model_id']):scores.append(dict(task=task,validation=v,model_id=m,**metrics(p.actual_eV,p.prediction_eV,p.evaluation_group,p.material_id if task!='A' else None)))
    for v,p in pred.groupby('validation'):
        pivot=p.pivot(index='source_record_id',columns='model_id',values='prediction_eV');truth=p.drop_duplicates('source_record_id').set_index('source_record_id').actual_eV;ax=truth-pivot['physics_BVSE' if task=='C' else 'physics'];an=truth-pivot.neural_Ridge
        errors.append(dict(task=task,validation=v,n=len(pivot),signed_error_correlation=float(ax.corr(an)),absolute_error_correlation=float(abs(ax).corr(abs(an))),neural_smaller_error_fraction=float((abs(an)<abs(ax)).mean()),disagreement_calibrated=False))
    pd.DataFrame(scores).to_csv(folder/'hybrid_model_comparison.csv',index=False);pd.DataFrame(selected).to_csv(folder/'ensemble_selection.csv',index=False);pd.DataFrame(inner_rows).to_csv(folder/'ensemble_inner_predictions.csv',index=False);pd.DataFrame(errors).to_csv(folder/'error_complementarity.csv',index=False)
    indices=np.arange(len(data));groupfield='connected_group' if task=='A' else 'structure_equivalence_group';alpha,inner,trials=ensemble_selection(task,data,arrays,indices,groupfield,task+':all_training_only');frame,fits,ridge=models_for_partition(task,data,arrays,indices,groupfield,task+':all_refit',views=False);export_xgb(fits['ensemble_XGB_component'],folder/'models','ensemble_xgb_v1');export_readout(ridge,folder/'models/neural_ridge',dict(task=task,standalone_neural_member='frozen ALIGNN Ridge',not_same_head_as_standalone_Regularized_MLP=True));(folder/'models/ensemble_v1.json').write_text(json.dumps(dict(task=task,neural_weight=alpha,selected_inner_trials=trials,all_data_refit_not_OOF=True),indent=2)+'\n')
    (folder/'fit_lineage.json').write_text(json.dumps(dict(classical_fits=FIT_LOG,partitions=PARTITIONS,neural_fits=LINEAGE),separators=(',',':'))+'\n')
    manifest=dict(task=task,status='complete',n_paths=len(data),outer_splits=len(splits),seconds=time.monotonic()-start,all_PCA_fold_local=True,all_ensemble_weights_inner_only=True,teacher_residual_learning=False,protocol_sha256=sha(OUT/'IonPath_ALIGNN/neural_protocol_v1.json'),output_sha256={p.name:sha(p) for p in folder.glob('*.csv')})
    (folder/'evaluation_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');verify();log('cooperative_models_complete',**manifest);print(manifest)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--task',choices=['A','B','C'],required=True);args=p.parse_args()
    with threadpool_limits(limits=1):main(args.task)
