"""Frozen inference only; training calls are disabled in the loaded adapters."""
import importlib.util
import numpy as np,pandas as pd
from scipy.spatial.distance import cdist
from common import *
from discovery import key as composition_key
environment()
def inference_module():
    sys.path[:0]=[str(D),str(ROOT)]
    spec=importlib.util.spec_from_file_location('cp22l_saved_model_adapter',D/'inference.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);mod.OUT=OUT
    import learning
    def no_fit(*args,**kwargs):raise RuntimeError('CP22L prohibits fitting; frozen inference only')
    learning.Fitted.fit=no_fit;learning.Transform.fit=no_fit
    return mod,learning
def work():
    module,learning=inference_module();import torch
    torch.set_num_threads(1)
    def no_step(*args,**kwargs):raise RuntimeError('Optimizer steps prohibited in CP22L')
    torch.optim.Optimizer.step=no_step
    from feature_rules import add_symmetry
    registry=pd.read_csv(OUT/'frozen_model_registry.csv').set_index('model_id')
    inputs=pd.read_csv(OUT/'path_prediction_input_registry.csv');inputs=inputs[inputs.input_status.eq('AVAILABLE')]
    A=pd.read_csv(C21/'Data/Cathode_Physics_Features_v1.csv').set_index('source_record_id')
    af=pd.read_csv(OUT/'legacy_A_candidate_physical_features.csv').set_index('path_id')
    B=add_symmetry(pd.read_csv(C21/'Data/LiTraj_Physics_Features_v1.csv'))
    folds=pd.read_csv(D/'validation_assignments.csv').set_index('source_record_id')
    assert list(B.source_record_id)==list(folds.index)
    bid={sid:i for i,sid in enumerate(B.source_record_id)};B=B.set_index('source_record_id',drop=False)
    members=pd.read_csv(OUT/'frozen_model_training_membership.csv.gz').groupby('model_id').source_record_id.agg(list).to_dict()
    source_inventory=pd.read_csv(OUT/'DFT_LiNa_path_inventory.csv').set_index('source_record_id')
    candidate_membership=pd.read_csv(OUT/'candidate_path_membership.csv')
    candidate_families=pd.read_csv(OUT/'expanded_candidate_discovery.csv').set_index('candidate_id').family.to_dict()
    old=pd.read_csv(D/'cross_validated_predictions.csv.gz')
    prior_proposals=pd.read_csv(I/'prospective_predictions_per_seed.csv')
    qfeatures=pd.read_csv(I/'candidate_physical_features.csv').set_index('candidate_id')
    good_ids=inputs[inputs.population.eq('frozen_BC_source_path')].path_id.tolist()
    with np.load(D/'runtime/population_arrays.npz',allow_pickle=False) as z:
        b_arrays={k:z[k] for k in z.files}
    with np.load(OUT/'legacy_A_frozen_embeddings.npz',allow_pickle=False) as z:az={k:z[k][None,:] for k in z.files}
    with np.load(I/'candidate_frozen_embeddings.npz',allow_pickle=False) as z:qz={k:z[k] for k in z.files}
    with np.load(R/'Checkpoint20B/Hybrid/frozen_endpoint_path_embeddings_v1.npz',allow_pickle=False) as z:
        atrain_z={sid:z['endpoint'][i] for i,sid in enumerate(z['source_record_ids'].tolist())}
    output=[];failures=[];reproduction=[];domain=[];artifact_rows=[];seen_model={};domain_cache={}
    # Output targets never enter the feature frames supplied to a predictor.
    forbidden={'target','target_eV','em_dft','migration_barrier_eV','actual_eV','energy','forces'}
    def artifact(mid):
        row=registry.loc[mid];folder=ROOT/row.folder
        key=folder/(row.stem+'.state.json' if row.family=='XGBoost' else 'readout_v1.json')
        if mid not in seen_model:
            state=js(key);seen_model[mid]=state;artifact_rows.append(dict(model_id=mid,state_file=str(key.relative_to(ROOT)),state_sha256=sha(key),
                predictor_file=str((folder/state.get('native_model',state.get('weight_file','readout_v1.json'))).relative_to(ROOT)),
                predictor_sha256=sha(folder/state.get('native_model',state.get('weight_file','readout_v1.json')))))
        return row,folder,seen_model[mid]
    def predict(row,mid,frame,arrays,stage):
        meta,folder,state=artifact(mid);family=meta.family;task=meta.task
        names=state['transform']['names' if family=='XGBoost' else 'phys_names']
        # Only an explicit pre-target feature whitelist is passed onward.
        required=set(names)
        if family=='XGBoost' and task!='A':
            # Existing add_symmetry expects these original counterparts as well.
            required.update(['x20_initial_radial_distortion','x20_final_radial_distortion','x20_initial_Q4','x20_final_Q4',
                'e21_initial_voronoi_A3','e21_final_voronoi_A3','e21_initial_face_effective_CN','e21_final_face_effective_CN',
                'e21_initial_anion_proxy_CN_3p0','e21_final_anion_proxy_CN_3p0'])
        if task=='C':required.add('BVSE_input_eV')
        if not required<=set(frame):raise ValueError('Required frozen inputs absent: '+str(required-set(frame)))
        query=frame[sorted(required)].copy();assert not forbidden & set(query)
        if not np.isfinite(query.to_numpy(float)).all():raise ValueError('Nonfinite required feature; no imputation')
        if family=='XGBoost':values=learning.predict_export(query,folder,meta.stem)
        else:values=module.neural_from_features(query,arrays,folder)
        value=float(values[0]);assert np.isfinite(value)
        train_ids=members[mid];seen_record=str(row.source_record_id) in set(train_ids)
        population=A if task=='A' else B
        train=population.loc[train_ids]
        groups=set(train.conservative_component if task=='A' else train.structure_group)
        seen_framework=row.framework_id in set(source_inventory.loc[train_ids,'coordinate_framework_group'])
        classified=candidate_membership[candidate_membership.source_record_id.isin(train_ids)]
        seen_material=row.candidate_id in set(classified.candidate_id)
        family_seen=candidate_families.get(row.candidate_id) in {candidate_families[c] for c in classified.candidate_id}
        source_train=source_inventory.loc[train_ids]
        host_keys={composition_key(f,ion) for f,ion in zip(source_train.reported_formula,source_train.mobile_ion)}
        query_ion='Na' if str(row.formula).startswith('Na') else 'Li'
        same_host=composition_key(row.formula,query_ion) in host_keys
        paper=getattr(row,'source_paper_key',None)
        paper_available=pd.notna(paper)
        same_paper=bool(paper_available and paper in set(source_train.source_paper_key.dropna()))
        elements_unseen=[]
        # A strict saved-transform/range check is a support diagnostic, not calibration.
        if mid not in domain_cache:
            if family=='AIGINN':
                train_z=np.array([atrain_z[sid] for sid in train_ids]) if task=='A' else b_arrays['combined'][[bid[sid] for sid in train_ids]]
                projected=module.project(train_z,state['transform'])
            else:projected=None
            envelope=train[names].to_numpy(float) if names else np.empty((len(train),0))
            domain_cache[mid]=(np.nanmin(envelope,axis=0) if names else np.array([]),np.nanmax(envelope,axis=0) if names else np.array([]),projected)
        low,high,train_projection=domain_cache[mid];v=query[names].to_numpy(float)[0] if names else np.array([])
        outside=int(((v<low-1e-8)|(v>high+1e-8)).sum());latent_outside=0;near_distance=None
        if family=='AIGINN':
            projected=module.project(arrays['combined'],state['transform'])
            latent_outside=int(((projected[0]<train_projection.min(0)-1e-8)|(projected[0]>train_projection.max(0)+1e-8)).sum())
            near_distance=float(cdist(projected,train_projection).min()/np.sqrt(projected.shape[1]))
        status='OUT_OF_DOMAIN' if outside or latent_outside else 'IN_DOMAIN_EXPLORATORY'
        reasons=[]
        if outside:reasons.append(f'{outside} scalar inputs outside observed training ranges')
        if latent_outside:reasons.append(f'{latent_outside} saved projected coordinates outside observed training ranges')
        if task=='A':
            if status!='OUT_OF_DOMAIN':status='LIMITED_DOMAIN'
            reasons.append('legacy mixed-protocol A model; training includes three historically flagged NAMP geometries')
        if row.population=='22I_prospective_LMSO':
            if status!='OUT_OF_DOMAIN':status='LIMITED_DOMAIN'
            reasons.append('unrelaxed candidate endpoints; qualified with limitations, not stable minima or NEB-ready')
        if seen_record:reasons.append('training-record overlap; no independent validation')
        if value<0:reasons.append('negative energy-range/Em prediction: inadmissible model failure; retained, not ranked favorably')
        definition=meta.target_definition
        out=dict(candidate_id=row.candidate_id,path_id=row.path_id,source_record_id=row.source_record_id,
            formula=row.formula,polymorph=row.polymorph,framework_id=row.framework_id,population=row.population,
            task=task,family=family,model_id=mid,seed=meta.seed,outer_fold=meta.outer_fold,prediction_eV=value,units='eV',
            target_definition=definition,all_required_features_complete=True,required_scalars=len(names),
            source_target_or_peak_used_as_input=False,new_training_or_calibration=False,
            training_record_seen=seen_record,training_framework_seen=seen_framework,
            framework_overlap_scope='migration readout training only; source-qualified coordinate blocks',
            encoder_pretraining_overlap_unresolved=family=='AIGINN',
            nominal_material_seen_in_classified_training=seen_material,
            host_composition_seen_in_training=same_host,
            family_coverage_status='SEEN_IN_CLASSIFIED_TRAINING_RECORDS' if family_seen else 'UNRESOLVED_TRAINING_FAMILY_LABEL_COVERAGE',
            training_publication_seen=same_paper,query_publication_available=paper_available,
            material_transfer_status='same nominal material represented' if seen_material else 'nominal material absent from exact composition/name mapping; complete polymorph/SOC alias independence unverified',
            independent_external_validation=False,applicability=status,applicability_reasons='; '.join(reasons),
            uncertainty_kind='none calibrated; retained multiseed spread reported separately',prediction_SD_eV=None,
            negative_prediction=value<0,training_contains_NAMP_anomaly=task=='A',execution_kind='ACTUAL_FROZEN_INFERENCE',
            model_state_sha256=sha(folder/(meta.stem+'.state.json' if family=='XGBoost' else 'readout_v1.json')))
        output.append(out)
        domain.append(dict(path_id=row.path_id,model_id=mid,task=task,family=family,seed=meta.seed,
            scalar_range_violations=outside,projected_coordinate_range_violations=latent_outside,
            nearest_saved_projected_training_distance=near_distance,range_diagnostic_is_calibrated_uncertainty=False,
            no_new_domain_threshold_fitted=True,applicability=status))
        if stage=='OOF_replay':
            alias='XGB_selected' if family=='XGBoost' else 'AIGINN_selected'
            saved=old[(old.task==task)&(old.model_id==alias)&(old.source_record_id==row.path_id)&(old.seed==int(meta.seed))]
            assert len(saved)==1
            difference=abs(value-saved.prediction_eV.item());reproduction.append(dict(path_id=row.path_id,model_id=mid,
                saved_prediction_eV=saved.prediction_eV.item(),new_prediction_eV=value,absolute_difference_eV=difference,passed=difference<2e-5))
        if row.population=='22I_prospective_LMSO':
            saved=prior_proposals[(prior_proposals.candidate_id==row.path_id)&(prior_proposals.family==family)&(prior_proposals.seed==int(meta.seed))]
            assert len(saved)==1;difference=abs(value-saved.prediction_eV.item())
            reproduction.append(dict(path_id=row.path_id,model_id=mid,saved_prediction_eV=saved.prediction_eV.item(),new_prediction_eV=value,
                absolute_difference_eV=difference,passed=difference<2e-5))
        return value
    for row in inputs.itertuples():
        sid=row.path_id
        if row.population=='legacy_A_source_endpoints':
            for family in ['XGBoost','AIGINN']:
                mid='C21_A_ALL_'+family
                try:predict(row,mid,af.loc[[sid]],{'combined':az[sid]},'legacy_source_query')
                except Exception as exc:failures.append(dict(path_id=sid,model_id=mid,error=type(exc).__name__+': '+str(exc)))
        else:
            if row.population=='22I_prospective_LMSO':
                fold=2;frame=qfeatures.loc[[sid]];arrays={k:qz[sid+'::'+k] for k in ['combined','bank','bank_distance','bank_mask']};tasks=['B']
            else:
                fold=int(folds.loc[sid,'outer_fold']);frame=B.loc[[sid]];arrays={k:a[[bid[sid]]] for k,a in b_arrays.items()};tasks=['B','C']
            for task in tasks:
                for seed in SEEDS:
                    for family in ['XGBoost','AIGINN']:
                        mid=f'D_{task}_fold{fold}_seed{seed}_{family}'
                        try:predict(row,mid,frame,arrays,'OOF_replay' if row.population=='frozen_BC_source_path' else 'prospective_query')
                        except Exception as exc:failures.append(dict(path_id=sid,model_id=mid,error=type(exc).__name__+': '+str(exc)))
            if row.population=='frozen_BC_source_path':
                try:predict(row,'C21_C_ALL_AIGINN',frame,arrays,'seen_training_baseline')
                except Exception as exc:failures.append(dict(path_id=sid,model_id='C21_C_ALL_AIGINN',error=str(exc)))
    predictions=pd.DataFrame(output);predictions.to_csv(OUT/'candidate_predictions_per_model_seed.csv',index=False)
    pd.DataFrame(domain).to_csv(OUT/'prediction_applicability.csv',index=False)
    pd.DataFrame(reproduction).to_csv(OUT/'frozen_prediction_reproduction.csv',index=False)
    pd.DataFrame(artifact_rows).to_csv(OUT/'inference_model_artifact_lineage.csv',index=False)
    dump('prediction_failures.json',failures)
    # The GP/median rows below remain archived reference outputs, not new GP inference.
    refs=old[old.source_record_id.isin(good_ids)&old.model_id.isin(['GP','Median'])].copy()
    refs['execution_kind']='ARCHIVED_OOF_REFERENCE';refs['new_model_inference_executed']=False
    refs.to_csv(OUT/'archived_GP_and_median_candidate_references.csv',index=False)
    summary=[]
    for keys,g in predictions.groupby(['candidate_id','path_id','population','task','family'],dropna=False):
        # The independent CP21 C all-data baseline is kept separate from CP22D OOF.
        for baseline,data in g.groupby(g.model_id.str.startswith('C21_C_ALL')):
            summary.append(dict(zip(['candidate_id','path_id','population','task','family'],keys),
                model_series='CP21_C_all_data_seen' if baseline else 'CP21_A_legacy' if keys[3]=='A' else 'CP22D_frozen_outer',
                n_predictions=len(data),mean_prediction_eV=data.prediction_eV.mean(),seed_SD_eV=data.prediction_eV.std(ddof=1) if len(data)>1 else None,
                seed_min_eV=data.prediction_eV.min(),seed_max_eV=data.prediction_eV.max(),
                applicability='OUT_OF_DOMAIN' if data.applicability.eq('OUT_OF_DOMAIN').any() else 'LIMITED_DOMAIN' if data.applicability.eq('LIMITED_DOMAIN').any() else 'IN_DOMAIN_EXPLORATORY',
                seed_spread_is_confidence_interval=False,any_negative=bool(data.negative_prediction.any()),independent_external_validation=False))
    pd.DataFrame(summary).to_csv(OUT/'candidate_prediction_summary.csv',index=False)
    assert not learning.FIT_LOG,'A fitting call was recorded'
    assert all(r['passed'] for r in reproduction),'Frozen replay differs from saved output'
    dump('inference_execution.json',dict(finished_UTC=now(),actual_scalar_predictions=len(predictions),
        unique_paths=predictions.path_id.nunique(),candidate_systems=predictions.candidate_id.nunique(),
        model_fits=0,optimizer_steps=0,backbone_updates=0,physical_simulations=0,GP_new_inference=0,
        archived_GP_reference_rows=int(refs.model_id.eq('GP').sum()),replayed_predictions_verified=len(reproduction),
        failed_calls=len(failures),negative_predictions=int(predictions.negative_prediction.sum()),
        no_incompatible_targets_averaged=True,no_new_ensemble_weights=True,NAMP_queries=0,
        legacy_A_quality_caveat='Historical model training included NAMP anomalies; outputs diagnostic only. Quarantined structures are never new inputs.'))
    print(json.dumps(dict(predictions=len(predictions),paths=predictions.path_id.nunique(),systems=predictions.candidate_id.nunique(),failures=len(failures),reproductions=len(reproduction))),flush=True)
INPUTS=[OUT/n for n in ['path_prediction_input_registry.csv','legacy_A_candidate_physical_features.csv','legacy_A_frozen_embeddings.npz','frozen_model_registry.csv','frozen_model_training_membership.csv.gz','frozen_model_artifacts.csv','DFT_LiNa_path_inventory.csv','candidate_path_membership.csv','expanded_candidate_discovery.csv']]
INPUTS += [OUT/'discovery.py']
INPUTS += [C21/'Data/Cathode_Physics_Features_v1.csv',C21/'Data/LiTraj_Physics_Features_v1.csv',D/'validation_assignments.csv',D/'runtime/population_arrays.npz',
    D/'inference.py',C21/'XGBoost/learning.py',D/'cross_validated_predictions.csv.gz',I/'prospective_predictions_per_seed.csv',I/'candidate_physical_features.csv',
    I/'candidate_frozen_embeddings.npz',R/'Checkpoint20B/Hybrid/frozen_endpoint_path_embeddings_v1.npz',Path(__file__),OUT/'common.py']
OUTPUTS=['candidate_predictions_per_model_seed.csv','prediction_applicability.csv','frozen_prediction_reproduction.csv','inference_model_artifact_lineage.csv',
    'prediction_failures.json','archived_GP_and_median_candidate_references.csv','candidate_prediction_summary.csv','inference_execution.json']
if __name__=='__main__':stage('05c_frozen_candidate_predictions',INPUTS,OUTPUTS,work)
