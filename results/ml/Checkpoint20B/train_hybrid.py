"""Prespecified frozen-encoder controls and training-only cooperative ensemble."""
from pathlib import Path
import json,sys,time
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from threadpoolctl import threadpool_limits
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from preflight import initialize,verify,sha,log
from learning import Fitted,weights,metrics,export_fit,predict_export,FIT_LOG
TRANSFORM_LOG=[]

class EmbeddingTransform:
    def fit(self,z,ids,context):
        z=np.asarray(z,dtype=np.float64)
        self.scaler=StandardScaler().fit(z);self.pca=PCA(n_components=min(8,len(z)-1),svd_solver='full').fit(self.scaler.transform(z));self.ids=list(ids)
        TRANSFORM_LOG.append(dict(context=context,fit_ids=';'.join(ids),n_train=len(z),n_components=self.pca.n_components_,input_dims=z.shape[1],target_used=False))
        return self
    def transform(self,z):return self.pca.transform(self.scaler.transform(np.asarray(z,dtype=np.float64)))
    def state(self):return dict(scale_mean=self.scaler.mean_.tolist(),scale_std=self.scaler.scale_.tolist(),pca_mean=self.pca.mean_.tolist(),pca_components=self.pca.components_.tolist(),fit_ids=self.ids)

def transform_from_state(z,state):
    return ((np.asarray(z)-np.array(state['scale_mean']))/np.array(state['scale_std'])-np.array(state['pca_mean']))@np.array(state['pca_components']).T

def fit_bundle(train,z,recipe,physical_names,context,controls=True):
    transform=EmbeddingTransform().fit(z,train.source_record_id,context);pcs=transform.transform(z);names=[f'MPT_PC{i+1}' for i in range(pcs.shape[1])]
    frame=train.copy()
    for i,name in enumerate(names):frame[name]=pcs[:,i]
    probe=Ridge(alpha=10.).fit(pcs,train.migration_barrier_eV,sample_weight=weights(train,'equal_group'))
    physical=Fitted(recipe,physical_names,context+':physical').fit(train)
    result=dict(transform=transform,probe=probe,physical=physical,PC_names=names)
    if controls:
        result['embedding']=Fitted(recipe,names,context+':embedding').fit(frame)
        result['hybrid']=Fitted(recipe,physical_names+names,context+':hybrid').fit(frame)
    return result

def predict_bundle(bundle,test,z):
    pc=bundle['transform'].transform(z);frame=test.copy()
    for i,name in enumerate(bundle['PC_names']):frame[name]=pc[:,i]
    predictions=dict(MPT_frozen_probe=bundle['probe'].predict(pc),Physical_X2=bundle['physical'].predict(test)[0])
    if 'embedding' in bundle:predictions.update(Embedding_XGB=bundle['embedding'].predict(frame)[0],Hybrid_XGB=bundle['hybrid'].predict(frame)[0])
    return predictions

def select_alpha(train,z,recipe,names,context):
    neural=np.empty(len(train));physical=np.empty(len(train));lineage=[]
    for i,(a,b) in enumerate(GroupKFold(3).split(train,groups=train.fit_group)):
        bundle=fit_bundle(train.iloc[a],z[a],recipe,names,context+f':ensemble_inner{i}',controls=False)
        pred=predict_bundle(bundle,train.iloc[b],z[b]);neural[b]=pred['MPT_frozen_probe'];physical[b]=pred['Physical_X2']
        lineage.append(dict(context=context,inner_fold=i,train_ids=';'.join(train.iloc[a].source_record_id),validation_ids=';'.join(train.iloc[b].source_record_id)))
    trials=[]
    for alpha in [0.,.25,.5,.75,1.]:
        score=metrics(train.migration_barrier_eV,(1-alpha)*physical+alpha*neural,train.fit_group)
        trials.append(dict(alpha_neural=alpha,**score))
    selected=min(trials,key=lambda x:(x['group_balanced_mae_eV'],x['alpha_neural']))['alpha_neural']
    return selected,trials,lineage

def main():
    initialize();started=time.monotonic();folder=OUT/'Hybrid'
    if (folder/'evaluation_manifest.json').exists():raise FileExistsError('Preserve completed hybrid experiment')
    protocol=json.loads((OUT/'XGBoost/training_protocol.json').read_text());recipe=protocol['recipes']['X2_endpoint_depth2'];names=protocol['feature_blocks']['Endpoint_compact']
    table=pd.read_csv(OUT/'Validation/cathode_modeling_table.csv').set_index('source_record_id',drop=False)
    embeddings=np.load(folder/'frozen_endpoint_path_embeddings_v1.npz');z=dict(zip(embeddings['source_record_ids'],embeddings['endpoint']));zp=dict(zip(embeddings['ordered_source_record_ids'],embeddings['ordered']))
    splits=pd.read_csv(OUT/'Validation/split_manifest.csv');predictions=[];alphas=[];inner=[];ordered_splits=[]
    for i,split in enumerate(splits.itertuples(),1):
        train=table.loc[split.train_ids.split(';')].copy();test=table.loc[split.test_ids.split(';')].copy();train['fit_group']=train[split.grouping_field];test['fit_group']=test[split.grouping_field]
        x=np.stack([z[k] for k in train.source_record_id]);xt=np.stack([z[k] for k in test.source_record_id]);context=split.protocol+':'+split.validation+':'+split.split_id
        alpha,trials,lineage=select_alpha(train,x,recipe,names,context);inner.extend(lineage)
        alphas.extend(dict(protocol=split.protocol,validation=split.validation,split_id=split.split_id,selected=t['alpha_neural']==alpha,**t) for t in trials)
        bundle=fit_bundle(train,x,recipe,names,context);pred=predict_bundle(bundle,test,xt)
        pred['Ensemble_inner_alpha']=(1-alpha)*pred['Physical_X2']+alpha*pred['MPT_frozen_probe']
        disagreement=abs(pred['Physical_X2']-pred['MPT_frozen_probe'])
        for model,values in pred.items():
            for j,row in enumerate(test.itertuples()):
                predictions.append(dict(population='B61_endpoint',protocol=split.protocol,validation=split.validation,split_id=split.split_id,model_id=model,source_record_id=row.source_record_id,
                  mobile_ion=row.mobile_ion,evaluation_group=getattr(row,split.grouping_field),CP19_connected_group=row.connected_group,
                  actual_barrier_eV=row.migration_barrier_eV,prediction_eV=float(values[j]),residual_eV=float(row.migration_barrier_eV-values[j]),absolute_error_eV=float(abs(row.migration_barrier_eV-values[j])),
                  alpha_neural=alpha if model=='Ensemble_inner_alpha' else np.nan,disagreement_eV=float(disagreement[j]),n_train=len(train),negative_raw_prediction=values[j]<0,uncertainty_calibrated=False))
        # Separate matched-subset sensitivity: endpoint and ordered representations
        # receive exactly the same records. No alpha search in this sensitivity.
        tr=train[train.source_record_id.isin(zp)];te=test[test.source_record_id.isin(zp)]
        ordered_splits.append(dict(protocol=split.protocol,validation=split.validation,split_id=split.split_id,n_train=len(tr),n_test=len(te),n_training_groups=tr.fit_group.nunique(),eligible=bool(len(te)>0 and len(tr)>=3 and tr.fit_group.nunique()>=2)))
        if len(te)>0 and len(tr)>=3 and tr.fit_group.nunique()>=2:
            for representation,mapping in [('Endpoint_matched',z),('Ordered_path',zp)]:
                fit=fit_bundle(tr,np.stack([mapping[k] for k in tr.source_record_id]),recipe,names,context+':'+representation)
                values=predict_bundle(fit,te,np.stack([mapping[k] for k in te.source_record_id]))
                for model,pp in values.items():
                    if model=='Physical_X2' and representation=='Ordered_path':continue
                    for j,row in enumerate(te.itertuples()):
                        predictions.append(dict(population='B44_matched_interpolation',protocol=split.protocol,validation=split.validation,split_id=split.split_id,model_id=representation+'_'+model,
                          source_record_id=row.source_record_id,mobile_ion=row.mobile_ion,evaluation_group=getattr(row,split.grouping_field),CP19_connected_group=row.connected_group,
                          actual_barrier_eV=row.migration_barrier_eV,prediction_eV=float(pp[j]),residual_eV=float(row.migration_barrier_eV-pp[j]),absolute_error_eV=float(abs(row.migration_barrier_eV-pp[j])),n_train=len(tr),negative_raw_prediction=pp[j]<0,uncertainty_calibrated=False))
        if i%10==0:print('Hybrid splits',i,'/',len(splits),flush=True)
    frame=pd.DataFrame(predictions);frame.to_csv(folder/'fold_predictions.csv',index=False);overall=[];groups=[]
    for (pop,p,v,m),part in frame.groupby(['population','protocol','validation','model_id']):
        base=dict(population=pop,protocol=p,validation=v,model_id=m)
        overall.append(base|metrics(part.actual_barrier_eV,part.prediction_eV,part.evaluation_group)|dict(bias_eV=part.residual_eV.mean(),negative_predictions=int(part.negative_raw_prediction.sum())))
        for group,g in part.groupby('evaluation_group'):groups.append(base|dict(evaluation_group=group)|metrics(g.actual_barrier_eV,g.prediction_eV,g.evaluation_group))
    pd.DataFrame(overall).to_csv(folder/'hybrid_model_comparison.csv',index=False);pd.DataFrame(groups).to_csv(folder/'group_metrics.csv',index=False)
    pd.DataFrame(alphas).to_csv(folder/'ensemble_inner_selection.csv',index=False);pd.DataFrame(inner).to_csv(folder/'ensemble_crossfit_lineage.csv',index=False);pd.DataFrame(ordered_splits).to_csv(folder/'ordered_subset_splits.csv',index=False)
    # Training-only final alpha/readout; no outer metrics enter these fits.
    full=table.copy();full['fit_group']=full.connected_group;x=np.stack([z[k] for k in full.source_record_id]);alpha,trials,lineage=select_alpha(full,x,recipe,names,'final_all_B')
    bundle=fit_bundle(full,x,recipe,names,'final_all_B');models=folder/'models';models.mkdir(exist_ok=True)
    state=dict(schema='frozen_mpt_probe_v1',transform=bundle['transform'].state(),coef=bundle['probe'].coef_.tolist(),intercept=float(bundle['probe'].intercept_),alpha_neural=alpha,PC_names=bundle['PC_names'],encoder_sha256=sha(OUT/'IonPath_ALIGNN/weights/bulk_mpt_tensor_state.pt'),training_ids=list(full.source_record_id),units='eV',scope='exploratory known-path endpoint-conditioned barrier')
    (models/'frozen_mpt_probe_v1.json').write_text(json.dumps(state,indent=2)+'\n')
    for name in ['physical','embedding','hybrid']:export_fit(bundle[name],models,name+'_v1')
    restored_pc=transform_from_state(x,state['transform']);original_pc=bundle['transform'].transform(x)
    if not np.allclose(restored_pc,original_pc,rtol=1e-12,atol=1e-12):raise RuntimeError('PCA export differs')
    rebuilt=restored_pc@np.array(state['coef'])+state['intercept'];original=bundle['probe'].predict(original_pc)
    if not np.allclose(rebuilt,original,rtol=1e-12,atol=1e-12):raise RuntimeError('Probe export differs')
    tf=full.copy()
    for j,name in enumerate(bundle['PC_names']):tf[name]=restored_pc[:,j]
    for name in ['physical','embedding','hybrid']:
        if not np.array_equal(bundle[name].predict(tf)[0],predict_export(tf,models,name+'_v1')):raise RuntimeError('Native model roundtrip differs: '+name)
    pd.DataFrame(TRANSFORM_LOG).to_csv(folder/'transform_lineage.csv',index=False);pd.DataFrame(FIT_LOG).to_csv(folder/'fit_lineage.csv',index=False)
    pd.DataFrame(trials).to_csv(folder/'final_training_only_ensemble_selection.csv',index=False)
    result=dict(status='complete',elapsed_seconds=time.monotonic()-started,outer_splits=len(splits),train_only_transform_fits=len(TRANSFORM_LOG),estimator_fits=len(FIT_LOG),
      neural_backbone_supervised_updates=0,final_neural_alpha=alpha,roundtrip_passed=True,protocol_sha256=sha(OUT/'XGBoost/training_protocol.json'),embedding_manifest_sha256=sha(folder/'embedding_dataset_manifest.json'),
      encoder_independent_of_barrier_labels=True,neural_result_kind='frozen published neural encoder + linear Ridge barrier readout; not full published migration-model reproduction',
      output_sha256={p.name:sha(p) for p in folder.glob('*.csv')})
    (folder/'evaluation_manifest.json').write_text(json.dumps(result,indent=2)+'\n');log('hybrid_evaluation_complete',command=' '.join(sys.argv),**result);verify();print(json.dumps(result,indent=2))

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
