"""One bounded outer/task job;all selection is inside its training groups."""
import sys,os,json,time,copy,resource,argparse
sys.dont_write_bytecode=True
from preflight import OUT,CP21,sha,dump,log
from common import data_table,load_arrays,neural_transform,readouts,learning,BLOCKS,recipes,score
import numpy as np,pandas as pd,torch
from sklearn.model_selection import GroupShuffleSplit
from threadpoolctl import threadpool_limits
torch.set_num_threads(1)
NN_LOG=[];COUNTS=0

def progress(folder,event,**kw):
    global COUNTS
    COUNTS+=int(kw.get('estimator_fit_calls',0));assert COUNTS<=1000
    dump(folder/'progress.json',dict(event=event,fit_calls=COUNTS,UTC=__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),**kw))

def fit_nn(task,kind,data,arrays,indices,seed,context,folder):
    start=time.monotonic();indices=np.array(indices);target=data.target_eV.to_numpy(float);virtual=kind=='Virtual_Attention';headkind='Regularized_MLP' if kind=='Path_MLP' else kind
    detail=dict(context=context,task=task,kind=kind,seed=seed,training_ids=data.iloc[indices].source_record_id.tolist(),training_groups=data.iloc[indices].fit_group.tolist(),transformation_fit_ids=data.iloc[indices].source_record_id.tolist(),backbone_updates=0,outer_targets_used=False)
    tr=neural_transform(data,arrays,indices,kind,task);batch=tr.transform(arrays,data,indices)
    if kind=='Frozen_Ridge':
        model=readouts.Ridge(alpha=10.);model.fit(torch.cat([batch['z'],batch['p']],1).numpy(),target[indices],sample_weight=learning.weight_values(data.iloc[indices],'equal_group'));epochs=None;history=[];calls=1
    else:
        a,b=next(GroupShuffleSplit(n_splits=1,test_size=.15,random_state=22501).split(indices,groups=data.iloc[indices].fit_group))
        a,b=indices[a],indices[b];assert not set(data.iloc[a].fit_group)&set(data.iloc[b].fit_group)
        itr=neural_transform(data,arrays,a,kind,task);ib=itr.transform(arrays,data,a);vb=itr.transform(arrays,data,b)
        torch.manual_seed(seed);model=readouts.Head(headkind,ib['z'].shape[1],ib['p'].shape[1],32,ib['bank'].shape[-1] if virtual else 24)
        epochs,history=readouts.fit_epochs(model,ib,torch.tensor(target[a],dtype=torch.float32),torch.tensor(learning.weight_values(data.iloc[a],'equal_group'),dtype=torch.float32),200,128,seed,(vb,target[b],data.iloc[b].fit_group.to_numpy()))
        torch.manual_seed(seed);model=readouts.Head(headkind,batch['z'].shape[1],batch['p'].shape[1],32,batch['bank'].shape[-1] if virtual else 24)
        readouts.fit_epochs(model,batch,torch.tensor(target[indices],dtype=torch.float32),torch.tensor(learning.weight_values(data.iloc[indices],'equal_group'),dtype=torch.float32),epochs,128,seed)
        detail.update(epoch_selection_train_ids=data.iloc[a].source_record_id.tolist(),epoch_selection_validation_ids=data.iloc[b].source_record_id.tolist(),selected_epochs=epochs);calls=2
    detail.update(seconds=time.monotonic()-start,estimator_fit_calls=calls,physical_inputs=tr.phys_names,PCA_fit_ids=data.iloc[indices].source_record_id.tolist())
    NN_LOG.append(detail);progress(folder,context,estimator_fit_calls=calls)
    return dict(transform=tr,model=model,kind=headkind,epochs=epochs,history=history)

def fit_classical(recipe,train,context,folder):
    fitted=learning.Fitted(recipe,BLOCKS,context).fit(train)
    progress(folder,context,estimator_fit_calls=int(recipe['family'] not in ['Median','Raw_BVSE']))
    return fitted

def pick(errors,names):
    minimum=min(errors[k] for k in names);band=[k for k in names if errors[k]<=minimum+.005]
    return min(band,key=lambda k:(len(BLOCKS.get('Sym_Combined',[])) if 'XGB' in k else {'Frozen_Ridge':0,'Regularized_MLP':1,'Path_MLP':2,'Gated_Physics':3,'Virtual_Attention':4}.get(k,9), 'Residual' in k,'depth3' in k,k))

def save_rows(rows,data,indices,values,model,task,fold,seed,stage='outer',sd=None):
    for j,ix in enumerate(indices):
        r=data.iloc[ix];rows.append(dict(task=task,outer_fold=fold,seed=seed,stage=stage,model_id=model,source_record_id=r.source_record_id,material_id=r.material_id,evaluation_group=r.fit_group,actual_eV=r.target_eV,prediction_eV=float(values[j]),mean_error_eV=float(values[j]-r.target_eV),absolute_error_eV=float(abs(values[j]-r.target_eV)),GP_SD_eV=float(sd[j]) if sd is not None and np.isfinite(sd[j]) else None))

def run_primary(task,fold,folder,only_seed=None):
    start=time.monotonic();data=data_table();arrays=load_arrays();assignment=pd.read_csv(OUT/'validation_assignments.csv');assert list(assignment.source_record_id)==list(data.source_record_id)
    outer=assignment.outer_fold.to_numpy();train=np.flatnonzero(outer!=fold);test=np.flatnonzero(outer==fold)
    assert not set(data.iloc[train].fit_group)&set(data.iloc[test].fit_group)
    protocol=json.loads((OUT/'experimental_protocol_v1.json').read_text());inner_table=pd.read_csv(OUT/'inner_validation_assignments.csv');inner_table=inner_table[inner_table.outer_fold==fold].set_index('source_record_id');innerfold=data.iloc[train].source_record_id.map(inner_table.inner_fold).to_numpy()
    outer_rows=[];inner_rows=[];selections=[];importances=[];reversal=[]
    for seed in ([only_seed] if only_seed is not None else protocol['seeds']):
        candidates=recipes(task,seed);heads=protocol['neural_kinds'];oof={k:np.full(len(train),np.nan) for k in list(candidates)+heads}
        for inner in range(3):
            a,b=train[innerfold!=inner],train[innerfold==inner];relative=np.flatnonzero(innerfold==inner)
            assert not set(data.iloc[a].fit_group)&set(data.iloc[b].fit_group)
            for name,r in candidates.items():
                fit=fit_classical(r,data.iloc[a],f'{task}:{fold}:{seed}:inner{inner}:{name}',folder);oof[name][relative]=fit.predict(data.iloc[b])
            for kind in heads:
                fit=fit_nn(task,kind,data,arrays,a,seed,f'{task}:{fold}:{seed}:inner{inner}:{kind}',folder);oof[kind][relative]=readouts.predict_readout(fit,data,arrays,b)
        assert all(np.isfinite(v).all() for v in oof.values())
        errors={k:score(data.iloc[train].target_eV,p,data.iloc[train].fit_group)['group_balanced_mae_eV'] for k,p in oof.items()}
        xgbnames=protocol['selection']['XGB_candidates']+(protocol['selection']['C_additional_XGB_candidates'] if task=='C' else [])
        xgb=pick(errors,xgbnames);nn=pick(errors,heads);classical=pick(errors,['GP','RF','Median']+(['Residual_RF','Linear_BVSE','Raw_BVSE'] if task=='C' else []))
        alpha_scores={a:score(data.iloc[train].target_eV,(1-a)*oof[xgb]+a*oof[nn],data.iloc[train].fit_group)['group_balanced_mae_eV'] for a in protocol['selection']['ensemble_neural_weights']}
        alpha=min(a for a,value in alpha_scores.items() if value<=min(alpha_scores.values())+.005)
        for name,value in errors.items():selections.append(dict(task=task,outer_fold=fold,seed=seed,candidate=name,inner_group_MAE_eV=value,selected_XGB=name==xgb,selected_AIGINN=name==nn,selected_classical=name==classical,ensemble_neural_weight=alpha,selection_target_records='outer training only',outer_targets_used=False))
        for name,values in oof.items():save_rows(inner_rows,data,train,values,name,task,fold,seed,'inner_OOF')
        fits={};values={}
        for name,r in candidates.items():
            fit=fit_classical(r,data.iloc[train],f'{task}:{fold}:{seed}:outer:{name}',folder);p,sd=fit.predict(data.iloc[test],return_std=True);fits[name]=fit;values[name]=p;save_rows(outer_rows,data,test,p,name,task,fold,seed,sd=sd)
        for kind in heads:
            fit=fit_nn(task,kind,data,arrays,train,seed,f'{task}:{fold}:{seed}:outer:{kind}',folder);p=readouts.predict_readout(fit,data,arrays,test);fits[kind]=fit;values[kind]=p;save_rows(outer_rows,data,test,p,kind,task,fold,seed)
            # Swap endpoint bank order;N1 mean/abs-difference and scalar aliases
            # are invariant. Attention must also be invariant to this permutation.
            reversed_arrays={key:value[test] for key,value in arrays.items()}
            for key in ['bank','bank_distance','bank_mask']:
                b=reversed_arrays[key];half=b.shape[1]//2;reversed_arrays[key]=np.concatenate([b[:,half:],b[:,:half]],axis=1)
            pr=readouts.predict_readout(fit,data.iloc[test].reset_index(drop=True),reversed_arrays,np.arange(len(test)))
            reversal.append(dict(task=task,outer_fold=fold,seed=seed,model_id=kind,n=len(test),max_absolute_prediction_change_eV=float(abs(pr-p).max()),tolerance_eV=2e-5,passed=bool(np.allclose(pr,p,atol=2e-5,rtol=0)),definition='exchange endpoint-derived mean/abs representation and permute entire real-node banks;physics aliases symmetric;translation reversal preserves edge length'))
        for alias,name in [('XGB_selected',xgb),('AIGINN_selected',nn),('Classical_selected',classical)]:save_rows(outer_rows,data,test,values[name],alias,task,fold,seed)
        save_rows(outer_rows,data,test,(1-alpha)*values[xgb]+alpha*values[nn],'Inner_selected_ensemble',task,fold,seed)
        contrib,names=fits[xgb].native_shap(data.iloc[train]);importance=abs(contrib[:,:-1]).mean(axis=0)
        for name,value in zip(names,importance):importances.append(dict(task=task,outer_fold=fold,seed=seed,selected_recipe=xgb,feature_name=name,training_mean_abs_SHAP_eV=float(value),explanation_target='BVSE correction only;add baseline separately' if xgb.startswith('Residual') else 'direct DFT range'))
        mod=folder/f'models_seed{seed}';learning.export_xgb(fits[xgb],mod/'XGBoost','model');readouts.export_readout(fits[nn],mod/'AIGINN',dict(task=task,selected_kind=nn,seed=seed,fit_groups=data.iloc[train].fit_group.unique().tolist(),target='original DFT profile range,eV',status='outer-training fit;not all-data deployment'))
        assert np.array_equal(values[xgb],learning.predict_export(data.iloc[test],mod/'XGBoost','model'))
        pd.DataFrame(outer_rows).to_csv(folder/'outer_predictions.csv',index=False)
        pd.DataFrame(inner_rows).to_csv(folder/'inner_predictions.csv.gz',index=False,compression='gzip')
        pd.DataFrame(selections).to_csv(folder/'model_selection.csv',index=False)
        pd.DataFrame(learning.FIT_LOG).to_csv(folder/'classical_fit_lineage.csv',index=False);dump(folder/'classical_training_partitions.json',learning.PARTITIONS);dump(folder/'neural_fit_lineage.json',NN_LOG)
        print(task,fold,'seed',seed,'complete;fitcalls',COUNTS,'seconds',round(time.monotonic()-start,1),flush=True)
    # Honest fixed-recipe split-conformal sensitivity,with calibration labels
    # excluded from all fitting/model-selection of this separate GP.
    cal=pd.read_csv(OUT/'calibration_assignments.csv');cal=cal[cal.outer_fold==fold].set_index('source_record_id');role=data.source_record_id.map(cal.role)
    proper=np.flatnonzero(role=='proper_train');calix=np.flatnonzero(role=='calibration')
    gp=fit_classical(recipes(task,22041)['GP'],data.iloc[proper],f'{task}:{fold}:splitconformal_GP:proper_train',folder)
    cp=gp.predict(data.iloc[calix]);scores=pd.DataFrame(dict(group=data.iloc[calix].fit_group.to_numpy(),error=abs(cp-data.iloc[calix].target_eV.to_numpy()))).groupby('group').error.max().to_numpy()
    rank=min(len(scores),int(np.ceil((len(scores)+1)*.9)));q=float(np.sort(scores)[rank-1]);pred=gp.predict(data.iloc[test]);interval=[]
    for j,ix in enumerate(test):
        r=data.iloc[ix];interval.append(dict(task=task,outer_fold=fold,source_record_id=r.source_record_id,evaluation_group=r.fit_group,actual_eV=r.target_eV,prediction_eV=pred[j],lower_eV=pred[j]-q,upper_eV=pred[j]+q,covered=bool(abs(pred[j]-r.target_eV)<=q),q_group_max_eV=q,calibration_groups=len(scores),rank=rank,nominal_group_coverage=.9,external_exchangeability_verified=False))
    pd.DataFrame(interval).to_csv(folder/'calibrated_GP_intervals.csv',index=False)
    pd.DataFrame(importances).to_csv(folder/'feature_importance.csv',index=False);pd.DataFrame(reversal).to_csv(folder/'endpoint_reversal_checks.csv',index=False)
    return dict(task=task,outer_fold=fold,seed=only_seed,mode='primary',seconds=time.monotonic()-start,estimator_fit_calls=COUNTS,outer_training_ids=data.iloc[train].source_record_id.tolist(),outer_test_ids=data.iloc[test].source_record_id.tolist(),outer_training_groups=data.iloc[train].fit_group.unique().tolist(),outer_test_groups=data.iloc[test].fit_group.unique().tolist())

def run_sensitivity(task,split_id,folder):
    start=time.monotonic();data=data_table();arrays=load_arrays();m=pd.read_csv(OUT/'generalization_split_manifest.csv').set_index('split_id').loc[split_id];lookup={v:i for i,v in enumerate(data.source_record_id)}
    train=np.array([lookup[v] for v in m.train_ids.split(';')]);test=np.array([lookup[v] for v in m.test_ids.split(';')]);assert not set(data.iloc[train].fit_group)&set(data.iloc[test].fit_group)
    rows=[];seed=22041
    fixed=recipes(task,seed)
    for name in ['Median','RF','GP','XGB_sym_pseudo' if task=='B' else 'XGB_sym_depth3']+(['Residual_XGB_depth3','Raw_BVSE'] if task=='C' else []):
        fit=fit_classical(fixed[name],data.iloc[train],f'{task}:{split_id}:fixed:{name}',folder);save_rows(rows,data,test,fit.predict(data.iloc[test]),name,task,split_id,seed,'sensitivity')
    for kind in ['Gated_Physics','Path_MLP']:
        fit=fit_nn(task,kind,data,arrays,train,seed,f'{task}:{split_id}:fixed:{kind}',folder);save_rows(rows,data,test,readouts.predict_readout(fit,data,arrays,test),kind,task,split_id,seed,'sensitivity')
    pd.DataFrame(rows).to_csv(folder/'outer_predictions.csv',index=False)
    return dict(task=task,split_id=split_id,mode='sensitivity',seconds=time.monotonic()-start,estimator_fit_calls=COUNTS,outer_training_ids=data.iloc[train].source_record_id.tolist(),outer_test_ids=data.iloc[test].source_record_id.tolist(),outer_training_groups=data.iloc[train].fit_group.unique().tolist(),outer_test_groups=data.iloc[test].fit_group.unique().tolist(),purged_ids=m.purged_ids if isinstance(m.purged_ids,str) else '')

def run_deployment(folder,only_task=None):
    start=time.monotonic();data=data_table();arrays=load_arrays();p=json.loads((OUT/'experimental_protocol_v1.json').read_text());dp=json.loads((OUT/'deployment_protocol_v1.json').read_text())
    assert sha(OUT/'deployment_inner_assignments.csv')==dp['assignment_sha256']
    assignment=pd.read_csv(OUT/'deployment_inner_assignments.csv');assert list(assignment.source_record_id)==list(data.source_record_id)
    fold=assignment.deployment_inner_fold.to_numpy();seed=22041;selections=[];allindices=np.arange(len(data))
    for task in ([only_task] if only_task else ['B','C']):
        names=p['selection']['XGB_candidates']+(p['selection']['C_additional_XGB_candidates'] if task=='C' else []);heads=p['neural_kinds'];r=recipes(task,seed);oof={k:np.full(len(data),np.nan) for k in names+heads}
        for inner in range(3):
            a,b=np.flatnonzero(fold!=inner),np.flatnonzero(fold==inner)
            for name in names:
                fit=fit_classical(r[name],data.iloc[a],f'{task}:deployment:inner{inner}:{name}',folder);oof[name][b]=fit.predict(data.iloc[b])
            for kind in heads:
                fit=fit_nn(task,kind,data,arrays,a,seed,f'{task}:deployment:inner{inner}:{kind}',folder);oof[kind][b]=readouts.predict_readout(fit,data,arrays,b)
        errors={k:score(data.target_eV,v,data.fit_group)['group_balanced_mae_eV'] for k,v in oof.items()};xgb=pick(errors,names);nn=pick(errors,heads)
        for name,value in errors.items():selections.append(dict(task=task,candidate=name,inner_group_MAE_eV=value,selected_XGB=name==xgb,selected_AIGINN=name==nn,selection='all-data inner3fold;not outer-performance selection'))
        xf=fit_classical(r[xgb],data,f'{task}:deployment:full:{xgb}',folder);nf=fit_nn(task,nn,data,arrays,allindices,seed,f'{task}:deployment:full:{nn}',folder)
        dest=OUT/'models'/('Task'+task);learning.export_xgb(xf,dest/'XGBoost','model');readouts.export_readout(nf,dest/'AIGINN',dict(task=task,selected_kind=nn,seed=seed,target='original DFT profile range,eV',all_data_refit_not_OOF=True,source_encoder_sha256=json.loads((CP21/'IonPath_ALIGNN/embedding_manifest_v1.json').read_text())['source_tensor_sha256']))
        assert np.array_equal(xf.predict(data.iloc[:5]),learning.predict_export(data.iloc[:5],dest/'XGBoost','model'))
        dump(dest/'inference_manifest.json',dict(task=task,records=len(data),groups=data.fit_group.nunique(),XGB_recipe=xgb,AIGINN_readout=nn,selection='all-data inner-group validation only;never all-data fit scores or outer results',status='exploratory inference refit;promotion assessed separately',uses_target_path=False,backbone_updates=0,model_contract_sha256=sha(OUT/'task_contracts_original_v1.json')))
    pd.DataFrame(selections).to_csv(folder/'model_selection.csv',index=False)
    return dict(mode='all_data_inference_refits',seconds=time.monotonic()-start,estimator_fit_calls=COUNTS,not_OOF=True,seed=seed)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--task',required=True);parser.add_argument('--fold',type=int);parser.add_argument('--seed',type=int);parser.add_argument('--sensitivity');parser.add_argument('--deployment',action='store_true');parser.add_argument('--folder',required=True);args=parser.parse_args();folder=OUT/args.folder;folder.mkdir(parents=True,exist_ok=True)
    assert json.loads((OUT/'baseline_reproduction.json').read_text())['successful']
    protocol=json.loads((OUT/'experimental_protocol_v1.json').read_text())
    implementation_hashes={name:sha(OUT/name) for name in ['model_worker.py','common.py','feature_rules.py','preflight.py']}
    for file,digest in protocol['frozen_file_hashes'].items():assert sha(OUT/file)==digest
    with threadpool_limits(limits=1):result=run_deployment(folder,args.task if args.task in ['B','C'] else None) if args.deployment else run_sensitivity(args.task,args.sensitivity,folder) if args.sensitivity else run_primary(args.task,args.fold,folder,args.seed)
    pd.DataFrame(learning.FIT_LOG).to_csv(folder/'classical_fit_lineage.csv',index=False);dump(folder/'classical_training_partitions.json',learning.PARTITIONS);dump(folder/'neural_fit_lineage.json',NN_LOG);pd.DataFrame(learning.WARNINGS,columns=['context','message']).to_csv(folder/'warnings.csv',index=False)
    result.update(status='completed',peak_RSS_bytes=int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)*(1 if sys.platform=='darwin' else 1024),CPU_user_seconds=resource.getrusage(resource.RUSAGE_SELF).ru_utime,CPU_system_seconds=resource.getrusage(resource.RUSAGE_SELF).ru_stime,model_protocol_sha256=sha(OUT/'experimental_protocol_v1.json'),implementation_hashes_at_start=implementation_hashes)
    dump(folder/'job_result.json',result);print(json.dumps({k:v for k,v in result.items() if 'ids' not in k and 'groups' not in k},indent=2))
if __name__=='__main__':main()
