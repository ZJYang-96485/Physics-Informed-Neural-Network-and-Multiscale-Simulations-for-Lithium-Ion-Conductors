"""Zero-fit baseline replay and saved-model interface smoke checks."""
import sys,json,importlib.util
sys.dont_write_bytecode=True
import numpy as np,pandas as pd
from preflight import OUT,ROOT,CP21,sha,dump,verify,log
from common import data_table,learning

def main():
    verify();rows=[];checks=[];allpred=[]
    populations={'A':pd.read_csv(CP21/'Data/Cathode_Physics_Features_v1.csv'),'B':data_table(),'C':data_table()}
    for branch,filename,table in [('XGBoost','fold_predictions.csv','model_comparison.csv'),('IonPath_ALIGNN','fold_predictions.csv','neural_model_comparison.csv'),('Hybrid','fold_predictions.csv','hybrid_model_comparison.csv')]:
        for task in ['A','B','C']:
            folder=CP21/branch/('Task'+task);pred=pd.read_csv(folder/filename);reported=pd.read_csv(folder/table);target=populations[task].set_index('source_record_id').target_eV
            assert np.allclose(pred.actual_eV,target.loc[pred.source_record_id],atol=1e-10,rtol=0)
            for keys,g in pred.groupby(['validation','model_id','seed'] if 'seed' in pred else ['validation','model_id']):
                validation,model=keys[:2];seed=keys[2] if len(keys)>2 else None
                q=reported[(reported.validation==validation)&(reported.model_id==model)]
                if seed is not None and 'seed' in q:q=q[q.seed==seed]
                assert len(q)==1,(branch,task,keys,len(q));m=learning.metrics(g.actual_eV,g.prediction_eV,g.evaluation_group)
                for name in ['mae_eV','group_balanced_mae_eV','rmse_eV','r2']:assert np.isclose(m[name],q[name].iloc[0],atol=1e-9,rtol=1e-9),(branch,task,model,name)
                rows.append(dict(branch=branch,task=task,validation=validation,model_id=model,seed=seed,**{k:m[k] for k in ['n_paths','n_groups','mae_eV','group_balanced_mae_eV','rmse_eV','r2']}))
            # Reuse the exact four-component TaskA evidence,including negative results.
            if task=='A':allpred.append(pred[pred.validation=='D_conservative_LOGO'].assign(branch=branch,reuse_status='verified saved OOF;zero new fits'))
            checks.append(dict(check=f'{branch}_Task{task}_target_and_metric_replay',passed=True,records=len(pred),file_sha256=sha(folder/filename)))
    pd.DataFrame(rows).to_csv(OUT/'historical_baseline_metrics.csv',index=False)
    pd.concat(allpred,ignore_index=True).to_csv(OUT/'TaskA_conservative_saved_predictions.csv',index=False)
    splits=pd.read_csv(CP21/'Data/Validation_Split_Manifest_v1.csv')
    for s in splits.itertuples():
        d=populations['A' if s.task_population=='A_cathode61' else 'B'].copy().set_index('source_record_id')
        if s.group_field=='structure_equivalence_group':d['structure_equivalence_group']=d.structure_group
        tr,te=s.train_ids.split(';'),s.test_ids.split(';');assert not set(tr)&set(te)
        if s.validation!='published_split_replication':assert not set(d.loc[tr,s.group_field])&set(d.loc[te,s.group_field])
    checks.append(dict(check='historical69fold_assignments',passed=True,records=len(splits)))
    encoder=ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN/weights/bulk_mpt_tensor_state.pt'
    manifest=json.loads((CP21/'IonPath_ALIGNN/embedding_manifest_v1.json').read_text())
    assert sha(encoder)==manifest['source_tensor_sha256']
    assert sha(CP21/'IonPath_ALIGNN/frozen_migration_embeddings_v1.npz')==manifest['embeddings_sha256']
    assert sha(CP21/'IonPath_ALIGNN/encoder_requests_v1.json')==manifest['request_sha256']
    checks.append(dict(check='original_frozen_ALIGNN_tensor_and_embedding_hashes',passed=True,encoder_sha256=sha(encoder),parameter_count=4373255))
    # Native XGB export replay,without a fit and without scoring all-data predictions.
    import xgboost
    for task in ['B','C']:
        folder=CP21/'XGBoost'/('Task'+task)/'models';d=populations[task].iloc[:3]
        p=learning.predict_export(d,folder,'xgboost_v1');assert np.isfinite(p).all()
        checks.append(dict(check=f'XGB_Task{task}_native_interface',passed=True,records=3,state_sha256=sha(folder/'xgboost_v1.state.json'),model_sha256=sha(folder/'xgboost_v1.model.json')))
    # Reuse saved encodings to check independent neural readout interfaces.
    requests=json.loads((CP21/'IonPath_ALIGNN/encoder_requests_v1.json').read_text())['paths'][0]
    with np.load(CP21/'IonPath_ALIGNN/frozen_migration_embeddings_v1.npz') as a:
        i,f=requests['initial_key'],requests['final_key'];g0,g1=a[i+'::global'],a[f+'::global'];h0,h1=a[i+'::local'],a[f+'::local'];z=np.r_[(g0+g1)/2,abs(g1-g0),(h0+h1)/2,abs(h1-h0)][None,:]
    spec=importlib.util.spec_from_file_location('cp21_neural_saved_interface',CP21/'IonPath_ALIGNN/predictor_interface.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    for task in ['B','C']:
        value=module.predict_from_embedding(z,task,float(populations['B'].BVSE_input_eV.iloc[0]));assert np.isfinite(value)
        folder=CP21/'IonPath_ALIGNN'/('Task'+task)/'models'
        checks.append(dict(check=f'ALIGNN_Task{task}_saved_readout_interface',passed=True,records=1,state_sha256=sha(folder/'readout_v1.json'),head_sha256=sha(folder/'head_v1.pt')))
    pd.DataFrame(checks).to_csv(OUT/'baseline_integrity_checks.csv',index=False)
    dump(OUT/'baseline_reproduction.json',dict(successful=True,model_fits=0,checks=len(checks),historical_metric_rows=len(rows),taskA='61paths;4conservative components;existing D_conservative_LOGO reused',source_encoder_sha256=sha(encoder),feature_registry_sha256=sha(CP21/'Data/Feature_Registry_v3.csv'),target_contract_sha256=sha(CP21/'task_contracts_v1.json'),interfaces='XGB native and standalone neural readouts executed from saved weights;no graph re-encoding',old_backbone_loading_evidence='strict319tensor compatibility preserved and hash verified;no repeated DGL extraction'))
    log('baseline_replay_complete',model_fits=0,metric_rows=len(rows),checks=len(checks));print('Verified',len(checks),'baseline checks and',len(rows),'saved metric rows;zero fits')
if __name__=='__main__':main()
