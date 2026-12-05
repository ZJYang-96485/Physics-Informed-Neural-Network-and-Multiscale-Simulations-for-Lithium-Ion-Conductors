"""Inventory frozen artifacts and their exact targets; never reconstruct a fit."""
import re
import pandas as pd,numpy as np
from common import *
environment()
def work():
    registry=[];artifacts=[];members=[]
    A=pd.read_csv(C21/'Data/Cathode_Physics_Features_v1.csv');B=pd.read_csv(C21/'Data/LiTraj_Physics_Features_v1.csv')
    folds=pd.read_csv(D/'validation_assignments.csv').set_index('source_record_id')
    def add(mid,task,family,folder,stem,scope,seed,fold,training_ids,origin):
        folder=Path(folder);statepath=folder/(stem+'.state.json' if family=='XGBoost' else 'readout_v1.json')
        state=js(statepath);files=[statepath]
        if family=='XGBoost':files.append(folder/state['native_model']);names=state['transform']['names']
        else:
            if 'weight_file' in state:files.append(folder/state['weight_file'])
            names=state['transform']['phys_names']
        assert all(p.is_file() for p in files)
        for p in files:artifacts.append(dict(model_id=mid,path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size))
        for sid in training_ids:members.append(dict(model_id=mid,source_record_id=sid))
        registry.append(dict(model_id=mid,checkpoint=origin,task=task,family=family,folder=str(folder.relative_to(ROOT)),stem=stem,
            seed=seed,outer_fold=fold,training_scope=scope,n_training_records=len(training_ids),
            target_definition='reported heterogeneous literature Em; directional convention unverified' if task=='A' else 'LiTraj nonspin PBE sampled-profile max-minus-min energy range',
            units='eV',required_scalar_names=';'.join(names),scalar_count=len(names),
            encoder_required=family!='XGBoost',embedding_convention='signed endpoint difference, N1 1024' if task=='A' and family!='XGBoost' else 'symmetric mean/absolute endpoint difference, N1 1024 and optional banks' if family!='XGBoost' else 'none',
            independent_paired_BVSE_required=task=='C',preprocessing='saved feature list/medians/scalers/PCA/readout; no refit',
            uncertainty='seed variation only for retained multiseed models; not a calibrated candidate confidence interval',
            candidate_inference_available=True,model_load_status='artifact verified; execute frozen inference in stage05',
            training_contains_NAMP_anomaly=task=='A',limitations='legacy61 includes three flagged NAMP source structures; no contaminated query input admitted' if task=='A' else 'Li only; one source protocol; global electrode transport not predicted'))
    for task in ['B','C']:
        for fold in range(5):
            for seed in SEEDS:
                job=D/'jobs'/f'{task}_outer{fold}_seed{seed}'
                if not job.exists():job=D/'jobs'/f'{task}_outer{fold}'
                folder=job/f'models_seed{seed}'
                if not folder.exists():continue
                for family in ['XGBoost','AIGINN']:
                    state=js(folder/'XGBoost/model.state.json');ids=state['training_ids']
                    assert all(folds.loc[s,'outer_fold']!=fold for s in ids)
                    if family=='AIGINN':
                        meta=js(folder/family/'readout_v1.json')['metadata']
                        assert set(meta['fit_groups'])==set(folds.loc[ids,'fit_group'])
                    add(f'D_{task}_fold{fold}_seed{seed}_{family}',task,family,folder/family,'model','outer-training only',seed,fold,ids,'22D')
        for family in ['XGBoost','AIGINN']:
            folder=D/'models'/('Task'+task)/family
            add(f'D_{task}_ALL_{family}',task,family,folder,'model','all-data deployment; every existing B path seen',22041,None,B.source_record_id.tolist(),'22D')
    for family in ['XGBoost','AIGINN']:
        folder=C21/('XGBoost' if family=='XGBoost' else 'IonPath_ALIGNN')/'TaskA/models'
        add('C21_A_ALL_'+family,'A',family,folder,'xgboost_v1','all61 legacy cathode records; no independent validation',2101,None,A.source_record_id.tolist(),'21')
    # Preserve the exact CP21 BVSE-assisted neural baseline as a separate model.
    add('C21_C_ALL_AIGINN','C','AIGINN',C21/'IonPath_ALIGNN/TaskC/models','model','all1681 paths; training overlap',2101,None,B.source_record_id.tolist(),'21')
    # A saved ensemble weight of zero remains zero; no new fusion is fitted.
    old_ensemble=js(C21/'Hybrid/TaskC/models/ensemble_v1.json')
    dump('existing_fusion_weight_audit.json',dict(source=str((C21/'Hybrid/TaskC/models/ensemble_v1.json').relative_to(ROOT)),
        sha256=sha(C21/'Hybrid/TaskC/models/ensemble_v1.json'),neural_weight=old_ensemble['neural_weight'],
        interpretation='Retain the archived selected weight; do not call a zero-neural-weight blend neural improvement.',new_weights_fitted=False))
    # GP models were fit historically but only prediction/interval CSVs were retained.
    candidates=[]
    for base in [D,C21/'XGBoost',C21/'IonPath_ALIGNN',R/'Checkpoint20B']:
        for p in base.rglob('*'):
            if not p.is_file() or any(x in p.parts for x in ['.venv','third_party','runtime','.cache','.dgl_cache']):continue
            if p.suffix in ['.pkl','.pickle','.joblib'] or ('gp' in p.name.lower() and p.suffix in ['.npz','.pt','.json']):candidates.append(str(p.relative_to(ROOT)))
    metrics=pd.read_csv(D/'model_metrics_summary.csv');metrics[metrics.model_id=='GP'].to_csv(OUT/'archived_GP_validation_results.csv',index=False)
    dump('GP_artifact_search.json',dict(search_roots=[str(x.relative_to(ROOT)) for x in [D,C21/'XGBoost',C21/'IonPath_ALIGNN',R/'Checkpoint20B']],
        posterior_or_serialized_candidate_files=candidates,posterior_found=False,
        evidence='Worker writes GP prediction/interval CSVs; permanent exports contain XGBoost and neural readouts only. No X_train/alpha/Cholesky posterior or serialized GP was found.',
        new_GP_inference='UNSUPPORTED: no retained frozen posterior; reconstructing it would require prohibited fitting',
        archived_predictions_are_new_inference=False,new_GP_fit_performed=False))
    registry.append(dict(model_id='D_GP_archived_only',checkpoint='22D',task='B/C',family='GP',candidate_inference_available=False,
        target_definition='separate B and C profile-range tasks',units='eV',model_load_status='UNSUPPORTED: frozen posterior not retained',
        uncertainty='archived GP_SD/intervals belong only to saved evaluation records',limitations='No refit or posterior reconstruction permitted'))
    pd.DataFrame(registry).to_csv(OUT/'frozen_model_registry.csv',index=False)
    pd.DataFrame(artifacts).to_csv(OUT/'frozen_model_artifacts.csv',index=False)
    pd.DataFrame(members).to_csv(OUT/'frozen_model_training_membership.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    dump('model_audit_summary.json',dict(verified_model_bundles=len(registry)-1,frozen_artifact_files=len(artifacts),
        GP_new_candidate_inference_available=False,fitting_performed=0,weights_modified=False,
        targets_kept_separate=['source-reported literature Em','PBE DFT sampled-profile range'],
        legacy_A_training_quality_caveat=True,all_data_predictions_not_external_validation=True))
INPUTS=[D/'validation_assignments.csv',D/'model_metrics_summary.csv',D/'model_worker.py',D/'inference.py',
    C21/'Data/Cathode_Physics_Features_v1.csv',C21/'Data/LiTraj_Physics_Features_v1.csv',C21/'Hybrid/TaskC/models/ensemble_v1.json',Path(__file__),OUT/'common.py']
# Every saved model file enters the stage input hash, without importing training mains.
INPUTS += sorted([p for base in [D/'models',D/'jobs'] for p in base.rglob('*') if p.is_file() and ('models_seed' in str(p) or base.name=='models') and p.suffix in ['.json','.pt']])
INPUTS += [p for base in [C21/'XGBoost/TaskA/models',C21/'IonPath_ALIGNN/TaskA/models',C21/'IonPath_ALIGNN/TaskC/models'] for p in base.glob('*') if p.is_file()]
OUTPUTS=['frozen_model_registry.csv','frozen_model_artifacts.csv','frozen_model_training_membership.csv.gz','GP_artifact_search.json','archived_GP_validation_results.csv','existing_fusion_weight_audit.json','model_audit_summary.json']
if __name__=='__main__':stage('04_frozen_model_audit',INPUTS,OUTPUTS,work)
