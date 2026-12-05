"""Bounded nested grouped training, new posterior exports and replay checks."""
import argparse,gc
import numpy as np,pandas as pd
from sklearn.model_selection import GroupKFold
from common import *
environment()
import models
def train_job(scheme,fold,task):
    data=pd.read_csv(OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv');protocol=js(OUT/'training_protocol_v1.json');blocks=js(OUT/'feature_blocks.json')
    assert sha(OUT/'locked_outer_splits.csv')==protocol['outer_sha256'] and sha(OUT/'locked_inner_splits.csv')==protocol['inner_sha256']
    assert sha(OUT/'locked_external_evidence.csv')==protocol['external_lock_sha256']
    with np.load(OUT/'data/frozen_endpoint_embeddings_v1.npz') as a:Z=a['combined']
    names=blocks['structural']+(['BVSE_input_eV'] if task!='P_structural' else [])
    registry=pd.read_csv(OUT/'group_registry.csv');gcol='framework_group' if scheme=='framework' else 'host_component';groups=registry[gcol].to_numpy()
    if scheme=='deployment':tr=np.arange(len(data));te=np.arange(min(7,len(data)))
    else:
        splits=pd.read_csv(OUT/'locked_outer_splits.csv');q=splits[(splits.scheme==scheme)&(splits.outer_fold==fold)].set_index('source_record_id')
        roles=data.source_record_id.map(q.role).to_numpy();tr=np.flatnonzero(roles=='train');te=np.flatnonzero(roles=='test')
        assert not set(groups[tr])&set(groups[te])
    inside=pd.read_csv(OUT/'locked_inner_splits.csv');inside=inside[(inside.scheme==scheme)&(inside.outer_fold==fold)].set_index('source_record_id')
    infolds=data.iloc[tr].source_record_id.map(inside.inner_fold).to_numpy();assert np.isfinite(infolds).all()
    folder=OUT/'jobs'/f'{scheme}_{fold}_{task}';folder.mkdir(parents=True,exist_ok=True)
    allrows=[];tuning=[];replays=[];importance=[];selections=[];models.FIT_LOG.clear()
    def fit(family,config,ix,label,seed=22101,features=None,graph_only=False,table=None):
        return models.Fitted(family,task,features or names,config,seed,graph_only).fit(data if table is None else table,Z,ix,groups,f'{scheme}/{fold}/{task}/{label}')
    def rows(model,values,sd=None,seed=22101):
        for j,ix in enumerate(te):
            r=data.iloc[ix];allrows.append(dict(scheme=scheme,outer_fold=fold,task=task,model=model,seed=seed,source_record_id=r.source_record_id,
                validation_group=groups[ix],framework_group=r.structure_group,host_component=registry.host_component.iloc[ix],candidate_id=r.candidate_id,
                family_annotation=r.family,actual_eV=r.target_eV,prediction_eV=float(values[j]),GP_SD_eV=float(sd[j]) if sd is not None else None,
                evaluation_kind='all-data seen-record smoke' if scheme=='deployment' else 'nested grouped outer test',target=data.target_definition.iloc[0]))
    def export(family,label,fitted,seed):
        path=folder/'models'/f'{label}_seed{seed}'
        fitted.save(path,dict(scheme=scheme,outer_fold=fold,task=task,fit_scope='all-data deployment' if scheme=='deployment' else 'outer training only',
            external_lock_sha256=protocol['external_lock_sha256'],dataset_sha256=protocol['dataset_sha256'],protocol_sha256=sha(OUT/'training_protocol_v1.json')))
        p,sd=fitted.predict(data.iloc[te],Z[te],return_std=True);saved,saved_sd=models.predict_saved(path,data.iloc[te],Z[te],return_std=True)
        err=float(abs(p-saved).max());assert err<2e-5,(label,err)
        sd_err=float(abs(sd-saved_sd).max()) if sd is not None else None
        if sd_err is not None:assert sd_err<2e-8
        replays.append(dict(model=label,seed=seed,max_prediction_change_eV=err,max_SD_change_eV=sd_err,passed=True,model_path=str(path.relative_to(OUT))))
        rows(label,p,sd,seed)
    for family in ['Median','Mean']:
        fitted=fit(family,{},tr,f'outer/{family}');export(family,family,fitted,22101)
    for family in ['Ridge','XGBoost','GP','AIGINN']:
        configs=[dict(alpha=a) for a in protocol['simple']['Ridge']] if family=='Ridge' else protocol[family]
        errors=[]
        for ci,config in enumerate(configs):
            e=[]
            for infold in range(2):
                a,b=tr[infolds!=infold],tr[infolds==infold];assert not set(groups[a])&set(groups[b])
                fitted=fit(family,config,a,f'inner{infold}/{family}/config{ci}')
                p=fitted.predict(data.iloc[b],Z[b]);value=models.macro(data.target_eV.to_numpy()[b],p,groups[b]);e.append(value)
                tuning.append(dict(family=family,configuration=ci,inner_fold=infold,group_MAE_eV=value,training_records=len(a),validation_records=len(b),outer_targets_used=False))
                del fitted;gc.collect()
            errors.append(float(np.mean(e)))
        selected=int(np.argmin(errors));config=configs[selected]
        selections.append(dict(family=family,selected_configuration=selected,inner_group_MAE_eV=errors[selected],config=json.dumps(config),outer_test_used=False))
        for seed in (SEEDS if family=='AIGINN' else [SEEDS[0]]):
            fitted=fit(family,config,tr,f'outer/{family}',seed=seed);export(family,family,fitted,seed)
            if family=='XGBoost':
                from xgboost import DMatrix
                vals=fitted.est.get_booster().predict(DMatrix(data.iloc[tr][names]),pred_contribs=True)
                for name,value in zip(names,np.mean(abs(vals[:,:-1]),axis=0)):importance.append(dict(model=family,feature=name,mean_abs_training_SHAP_eV=float(value),interpretation='residual correction contribution' if task=='P_delta' else 'direct target contribution'))
            del fitted;gc.collect()
        print(json.dumps(dict(scheme=scheme,fold=fold,task=task,trained=family,selected=selected,fit_calls=len(models.FIT_LOG))),flush=True)
    if task=='P_structural':
        for family,label,features,graph_only in [('XGBoost','XGBoost_geometry_only',blocks['geometry'],False),('AIGINN','AIGINN_graph_only',names,True)]:
            config=protocol[family][0];fitted=fit(family,config,tr,f'outer/{label}',features=features,graph_only=graph_only);export(family,label,fitted,22101)
        # Two-stage paired fidelity: low-fidelity OOF values construct honest high-fidelity residual targets.
        low_data=data.copy();low_data['target_eV']=data.BVSE_input_eV
        low_oof=np.full(len(data),np.nan)
        for inner in range(2):
            a,b=tr[infolds!=inner],tr[infolds==inner]
            low=fit('XGBoost',protocol['XGBoost'][0],a,f'low_fidelity_crossfit/{inner}',table=low_data)
            low_oof[b]=low.predict(low_data.iloc[b],Z[b])
        low=fit('XGBoost',protocol['XGBoost'][0],tr,'low_fidelity_full',table=low_data)
        low_test=low.predict(data.iloc[te],Z[te]);residual_data=data.copy();residual_data.loc[tr,'target_eV']=data.target_eV.to_numpy()[tr]-low_oof[tr]
        high=fit('XGBoost',protocol['XGBoost'][0],tr,'high_fidelity_crossfit_residual',table=residual_data)
        pred=low_test+high.predict(data.iloc[te],Z[te]);rows('Paired_two_stage_XGBoost',pred)
        # Both stages are saved independently; the stage sum is fixed by the protocol.
        low.save(folder/'models/Paired_low',dict(stage='predict BVSE range from structure',source_target='independent original BVSE preconditioner range'))
        high.save(folder/'models/Paired_correction',dict(stage='DFT minus out-of-fold predicted BVSE',source_target='DFT profile range minus cross-fitted predicted BVSE range, eV',low_fit_training_only=True))
        np.testing.assert_allclose(models.predict_saved(folder/'models/Paired_low',data.iloc[te],Z[te])+models.predict_saved(folder/'models/Paired_correction',data.iloc[te],Z[te]),pred,atol=2e-5,rtol=0)
        pd.DataFrame(dict(source_record_id=data.iloc[te].source_record_id,actual_BVSE_eV=data.BVSE_input_eV.to_numpy()[te],predicted_BVSE_eV=low_test)).to_csv(folder/'separate_BVSE_task_predictions.csv',index=False)
    if task=='P_BVSE_aux':rows('Raw_BVSE',data.BVSE_input_eV.to_numpy()[te])
    pd.DataFrame(allrows).to_csv(folder/'predictions.csv',index=False)
    pd.DataFrame(tuning).to_csv(folder/'inner_tuning.csv',index=False)
    pd.DataFrame(selections).to_csv(folder/'selections.csv',index=False)
    pd.DataFrame(replays).to_csv(folder/'persistence_replay.csv',index=False)
    pd.DataFrame(importance,columns=['model','feature','mean_abs_training_SHAP_eV','interpretation']).to_csv(folder/'training_SHAP_importance.csv',index=False)
    dump(str(folder.relative_to(OUT))+'/fit_lineage.json',models.FIT_LOG)
    dump(str(folder.relative_to(OUT))+'/job_result.json',dict(scheme=scheme,outer_fold=fold,task=task,completed_UTC=now(),fit_calls=len(models.FIT_LOG),
        train_records=len(tr),test_records=len(te),training_groups=len(set(groups[tr])),test_groups=len(set(groups[te])),models_persisted=True,new_physical_calculations=0))
    models.TRANSFORM_CACHE.clear();gc.collect()

def main():
    a=argparse.ArgumentParser();a.add_argument('--scheme',choices=['framework','host_chemistry','deployment']);a.add_argument('--fold',type=int);a.add_argument('--task');args=a.parse_args()
    jobs=[(args.scheme,args.fold,args.task)] if args.scheme else [(s,f,t) for s in ['framework','host_chemistry'] for f in range(3) for t in ['P_structural','P_BVSE_aux','P_delta']]+[('deployment',-1,t) for t in ['P_structural','P_BVSE_aux','P_delta']]
    for scheme,fold,task in jobs:
        folder=OUT/'jobs'/f'{scheme}_{fold}_{task}'
        def outputs():return sorted(str(p.relative_to(OUT)) for p in folder.rglob('*') if p.is_file())
        inputs=[OUT/n for n in ['data/Dataset_P_Qualified_Profile_Ranges_v1.csv','data/frozen_endpoint_embeddings_v1.npz','training_protocol_v1.json','feature_blocks.json','locked_outer_splits.csv','locked_inner_splits.csv','locked_external_evidence.csv','group_registry.csv','models.py','common.py']]+[Path(__file__)]
        stage(f'03_training_{scheme}_{fold}_{task}',inputs,outputs,lambda:train_job(scheme,fold,task))
if __name__=='__main__':main()
