"""New-model inference on verified existing B/C paths and four CP22I proposals."""
import importlib.util
import numpy as np,pandas as pd
from common import *
environment()
from models import predict_saved
def work():
    d=pd.read_csv(OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv');index={sid:i for i,sid in enumerate(d.source_record_id)}
    with np.load(OUT/'data/frozen_endpoint_embeddings_v1.npz') as a:Z=a['combined']
    q0=pd.read_csv(L/'path_prediction_input_registry.csv');known=q0[q0.population.eq('frozen_BC_source_path')]
    proposal=q0[q0.population.eq('22I_prospective_LMSO')]
    spec=importlib.util.spec_from_file_location('cp22m_input_symmetry',D/'feature_rules.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    pf=mod.add_symmetry(pd.read_csv(I/'candidate_physical_features.csv')).set_index('candidate_id')
    with np.load(I/'candidate_frozen_embeddings.npz') as a:pz={k:a[k] for k in a.files}
    ordered=pd.read_csv(I/'endpoint_manifest.csv').candidate_id.tolist();pmap={key:i for i,key in enumerate(ordered)}
    rows=[];lineage=[]
    for r in pd.concat([known,proposal],ignore_index=True).itertuples():
        prospective=r.population=='22I_prospective_LMSO'
        frame=pf.loc[[r.path_id]].reset_index(drop=True) if prospective else d.iloc[[index[r.path_id]]]
        z=pz[r.path_id+'::combined'] if prospective else Z[[index[r.path_id]]]
        tasks=['P_structural'] if prospective else ['P_structural','P_BVSE_aux','P_delta']
        for task in tasks:
          for family,seeds in [('XGBoost',[22101]),('GP',[22101]),('AIGINN',SEEDS)]:
            for seed in seeds:
                folder=OUT/'jobs'/f'deployment_-1_{task}'/'models'/f'{family}_seed{seed}'
                state=js(folder/'model.json');names=state['names'];x=frame[names].to_numpy(float);assert np.isfinite(x).all()
                low=d[names].min().to_numpy();high=d[names].max().to_numpy();outside=int(((x<low-1e-8)|(x>high+1e-8)).sum())
                pred,sd=predict_saved(folder,frame,z,return_std=True)
                rows.append(dict(candidate_id=r.candidate_id,formula=r.formula,polymorph=r.polymorph,framework_id=r.framework_id,path_id=r.path_id,
                    task=task,model=family,seed=seed,prediction_eV=float(pred[0]),GP_SD_eV=float(sd[0]) if sd is not None else None,
                    target='nonspin-PBE sampled-profile max-minus-min range',units='eV',all_required_inputs_complete=True,
                    training_path_seen=not prospective,training_parent_framework_seen=True,training_nominal_material_seen=True,
                    encoder_pretraining_overlap_unresolved=family=='AIGINN',prospective_new_geometry=prospective,
                    independently_relaxed_minimum_verified=False if prospective else None,
                    applicability='OUT_OF_DOMAIN' if outside else ('LIMITED_DOMAIN' if prospective else 'IN_DOMAIN'),
                    applicability_reason='Unrelaxed known-parent proposal; no TS/directional barrier; scalar envelope diagnostic only' if prospective else 'All-data training-overlap inference; use outer OOF table to assess error',
                    outside_training_scalar_ranges=outside,uncertainty='Conditional GP observation SD; nominal, not externally calibrated' if family=='GP' else ('Three-seed variation separately, not a confidence interval' if family=='AIGINN' else 'No calibrated interval'),
                    independent_external_validation=False,model_directory=str(folder.relative_to(OUT)),model_state_sha256=sha(folder/'model.json')))
                lineage.append(dict(model_directory=str(folder.relative_to(OUT)),state_sha256=sha(folder/'model.json')))
        folder=OUT/'jobs/deployment_-1_P_structural/models'
        val=float((predict_saved(folder/'Paired_low',frame,z)+predict_saved(folder/'Paired_correction',frame,z))[0])
        rows.append(dict(candidate_id=r.candidate_id,formula=r.formula,polymorph=r.polymorph,framework_id=r.framework_id,path_id=r.path_id,task='P_two_stage',model='Paired_two_stage_XGBoost',seed=22101,
            prediction_eV=val,target='nonspin-PBE sampled-profile max-minus-min range',units='eV',all_required_inputs_complete=True,training_path_seen=not prospective,
            training_parent_framework_seen=True,training_nominal_material_seen=True,encoder_pretraining_overlap_unresolved=False,prospective_new_geometry=prospective,
            applicability='LIMITED_DOMAIN' if prospective else 'IN_DOMAIN',applicability_reason='Cross-fitted paired fidelity model; no measured BVSE required at query; all-data seen parent',
            independent_external_validation=False,model_directory=str(folder.relative_to(OUT)),model_state_sha256=sha(folder/'Paired_correction/model.json'),uncertainty='No calibrated interval'))
    p=pd.DataFrame(rows);assert len(p)==136 and np.isfinite(p.prediction_eV).all()
    p.to_csv(OUT/'candidate_predictions_per_seed.csv',index=False)
    s=p.groupby(['candidate_id','path_id','task','model']).agg(mean_prediction_eV=('prediction_eV','mean'),seed_SD_eV=('prediction_eV','std'),
        GP_SD_eV=('GP_SD_eV','first'),seeds=('prediction_eV','size'),prospective=('prospective_new_geometry','first'),training_path_seen=('training_path_seen','first'),
        applicability=('applicability',lambda x:'OUT_OF_DOMAIN' if 'OUT_OF_DOMAIN' in set(x) else ('LIMITED_DOMAIN' if 'LIMITED_DOMAIN' in set(x) else 'IN_DOMAIN'))).reset_index()
    s.to_csv(OUT/'candidate_prediction_summary.csv',index=False)
    pd.DataFrame(lineage).drop_duplicates().to_csv(OUT/'candidate_model_lineage.csv',index=False)
    short=pd.read_csv(L/'fifteen_material_shortlist.csv');av=[]
    for r in short.itertuples():
        query=s[s.candidate_id.eq(r.candidate_id)]
        av.append(dict(candidate_id=r.candidate_id,formula=r.formula,mobile_ion=r.mobile_ion,new_model_predicted_paths=query.path_id.nunique(),
            new_model_available=bool(len(query)),status='AVAILABLE_EXPLORATORY' if len(query) else 'UNSUPPORTED',
            reason='Qualified original profile inputs and/or existing limited LMSO proposals' if len(query) else 'No exact path/input for new Li-only profile model; legacy Em/crystal/formula evidence is a different contract',
            old_22L_predictions_preserved=True,new_independent_external_validation=False))
    pd.DataFrame(av).to_csv(OUT/'candidate_model_availability.csv',index=False)
    dump('candidate_inference_summary.json',dict(actual_scalar_outputs=len(p),existing_paths_or_proposals=p.path_id.nunique(),nominal_systems=p.candidate_id.nunique(),
        shortlisted_systems_with_new_model_predictions=2,control_systems=['LNP'],prospective_LMSO_paths=4,source_development_paths=7,
        all_data_training_overlap_explicit=True,new_external_validation=0,physical_simulations=0,new_paths_generated=0,
        negative_outputs=int((p.prediction_eV<0).sum()),range_prediction_is_directional_barrier=False))
INPUTS=[OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv',OUT/'data/frozen_endpoint_embeddings_v1.npz',L/'path_prediction_input_registry.csv',L/'fifteen_material_shortlist.csv',I/'candidate_physical_features.csv',I/'candidate_frozen_embeddings.npz',I/'endpoint_manifest.csv',D/'feature_rules.py',OUT/'models.py',Path(__file__),OUT/'common.py']
INPUTS+=sorted(p for p in (OUT/'jobs').glob('deployment_*/models/**/*') if p.is_file())
OUTPUTS=['candidate_predictions_per_seed.csv','candidate_prediction_summary.csv','candidate_model_lineage.csv','candidate_model_availability.csv','candidate_inference_summary.json']
if __name__=='__main__':stage('06_new_model_candidate_inference',INPUTS,OUTPUTS,work)
