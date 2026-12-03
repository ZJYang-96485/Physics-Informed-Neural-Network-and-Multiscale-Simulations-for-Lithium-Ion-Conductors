"""Training-only input/representation envelopes; no predictive-model fitting.

Group resampling excludes entire parents from nearest-neighbor references.
This diagnoses support; it is not an accuracy estimate or uncertainty interval.
"""
import sys,time,resource,json
import numpy as np,pandas as pd
from scipy.spatial.distance import cdist
from cp22i_common import *
environment()
from prepare_screening import table

def weighted_quantile(x,w,q):
    order=np.argsort(x,kind='stable');x=np.asarray(x)[order];w=np.asarray(w)[order]
    return float(x[min(np.searchsorted(np.cumsum(w),q*w.sum(),side='left'),len(x)-1)])

def normalize(train,candidate):
    train=np.asarray(train,float);candidate=np.asarray(candidate,float)
    assert np.isfinite(train).all() and np.isfinite(candidate).all()
    median=np.median(train,axis=0);iqr=np.quantile(train,.75,axis=0)-np.quantile(train,.25,axis=0)
    sd=train.std(0);vary=sd>1e-12;scale=np.where(iqr>1e-12,iqr,np.where(vary,sd,1.))
    return (train[:,vary]-median[vary])/scale[vary],(candidate[:,vary]-median[vary])/scale[vary],vary

def domain_space(train,candidate,groups,ids,cids,space,family,seed,policy):
    a,b,vary=normalize(train,candidate);assert a.shape[1]>0
    divisor=np.sqrt(a.shape[1]);dist=cdist(a,a)/divisor;external=cdist(b,a)/divisor
    rng=np.random.default_rng(policy['training_only_resampling']['random_seed']);unique=np.unique(groups)
    pooled=[];weights=[];resampling=[]
    for repeat in range(policy['training_only_resampling']['repeats']):
        shuffled=rng.permutation(unique);nref=int(np.floor(.8*len(unique)))
        reference=np.isin(groups,shuffled[:nref]);query=~reference
        assert not set(groups[reference])&set(groups[query])
        nearest=dist[np.ix_(query,reference)].min(1)
        counts=pd.Series(groups[query]).value_counts();w=np.array([1/counts[g] for g in groups[query]])/len(counts)
        pooled.extend(nearest);weights.extend(w)
        resampling.append(dict(space=space,family=family,seed=seed,repeat=repeat,
          reference_groups=nref,query_groups=len(unique)-nref,query_records=int(query.sum()),
          groups_disjoint=True,weighted_q50=weighted_quantile(nearest,w,.5),
          weighted_q95=weighted_quantile(nearest,w,.95),weighted_q99=weighted_quantile(nearest,w,.99)))
    q95=weighted_quantile(pooled,weights,.95);q99=weighted_quantile(pooled,weights,.99)
    rows=[]
    for cid,x,raw in zip(cids,external,candidate):
        near=int(np.argmin(x));distance=float(x[near]);status='Within training envelope' if distance<=q95 else ('Severe domain shift' if distance>q99 else 'Domain shift')
        outside_constant=bool(np.any(abs(np.asarray(raw)[~vary]-np.asarray(train)[0,~vary])>1e-8))
        if outside_constant:status='Severe domain shift'
        rows.append(dict(candidate_id=cid,family=family,seed=seed,space=space,
          original_dimensions=np.shape(train)[1],varying_dimensions=int(vary.sum()),
          distance=distance,training_group_q95=q95,training_group_q99=q99,
          ratio_to_q95=distance/q95 if q95>0 else None,
          nearest_training_record=ids[near],nearest_training_group=groups[near],
          domain_status=status,constant_feature_violation=outside_constant,
          normalization='Fold-2 training median/IQR, SD fallback; constant dimensions checked separately',
          heldout_parent_targets_used=False))
    return rows,resampling

def structural_domain(train,candidates):
    source=js(CP21/'IonPath_ALIGNN/encoder_requests_v1.json');assert source['target_labels_present'] is False
    wanted=set(train.source_record_id);records=[]
    for row in source['structures']:
        rid,endpoint=row['key'].rsplit(':',1)
        if rid not in wanted:continue
        s=row['structure'];elements=s['elements'];n=len(elements);volume=abs(float(np.linalg.det(s['lattice_mat'])))
        records.append(dict(source_record_id=rid,endpoint=endpoint,atoms=n,cell_volume_A3=volume,
          Li_atoms=elements.count('Li'),Li_atomic_fraction=elements.count('Li')/n,
          mobile_ion_density_1e22_cm3=100*elements.count('Li')/volume,volume_per_atom_A3=volume/n,
          composition=json.dumps({k:int(v) for k,v in pd.Series(elements).value_counts().sort_index().items()}),
          input_provenance='Original source DFT-workflow endpoint; independent stable-basin/convergence acceptance not established here'))
    structure=pd.DataFrame(records);assert len(structure)==2*len(train)
    structure.to_csv(OUT/'training_structural_domain.csv',index=False)
    rows=[]
    features=pd.read_csv(OUT/'candidate_physical_features.csv').set_index('candidate_id')
    for c in candidates.itertuples():
        comparisons=dict(atoms=c.atoms,cell_volume_A3=c.cell_volume_A3,Li_atoms=c.Li_atoms,
          Li_atomic_fraction=c.Li_atoms/c.atoms,mobile_ion_density_1e22_cm3=100*c.Li_atoms/c.cell_volume_A3,
          volume_per_atom_A3=c.cell_volume_A3/c.atoms)
        for name,value in comparisons.items():
            values=structure[name].to_numpy(float)
            rows.append(dict(candidate_id=c.candidate_id,variable=name,candidate_value=value,
              training_min=float(values.min()),training_q25=float(np.quantile(values,.25)),training_median=float(np.median(values)),
              training_q75=float(np.quantile(values,.75)),training_max=float(values.max()),
              outside_training_range=bool(value<values.min()-1e-8 or value>values.max()+1e-8),
              training_endpoint_count=len(values)))
        for name in ['e21_initial_anion_proxy_CN_3p0','e21_final_anion_proxy_CN_3p0']:
            v=train[name];value=features.loc[c.candidate_id,name]
            rows.append(dict(candidate_id=c.candidate_id,variable=name,candidate_value=value,training_min=v.min(),
                training_q25=v.quantile(.25),training_median=v.median(),training_q75=v.quantile(.75),training_max=v.max(),
                outside_training_range=bool(value<v.min() or value>v.max()),training_endpoint_count=len(v)))
    pd.DataFrame(rows).to_csv(OUT/'structural_domain_comparison.csv',index=False)
    dump('endpoint_provenance_comparison.json',dict(fold2_training_paths=len(train),training_endpoint_records=len(structure),
      training_provenance='Original DFT-workflow endpoint configurations; independent relaxation minima/force/magnetic acceptance is not assumed',
      candidate_paths=len(candidates),candidate_endpoint_records=2*len(candidates),candidate_DFT_relaxed=0,
      candidate_independently_accepted_stable_basins=0,candidate_host_atoms_displaced_from_MP_parent=0,
      matched_training_and_candidate_endpoint_preparation_protocols=0,
      mismatch_quantification='All candidate endpoint inputs are unrelaxed vacancy proposals; all training inputs have source DFT-workflow provenance. No per-record proof of independently converged defect minima is substituted.',
      source_to_candidate_relaxation_shift_estimate='Unavailable without independently relaxed candidate endpoints; no displacement or energy invented'))

def main():
    began=time.monotonic();module=inference_module();policy=js(OUT/'domain_policy_v1.json')
    full=table();assignment=pd.read_csv(D/'validation_assignments.csv');mask=assignment.outer_fold.ne(2).to_numpy()
    train=full[mask];groups=train.structure_group.to_numpy();ids=train.source_record_id.to_numpy()
    features=pd.read_csv(OUT/'candidate_physical_features.csv').set_index('candidate_id');cids=features.index.to_numpy()
    assert len(cids)>0 and GROUP not in groups
    candidates=pd.read_csv(OUT/'endpoint_manifest.csv');candidates=candidates[candidates.candidate_id.isin(cids)]
    structural_domain(train,candidates)
    requirements=set()
    for seed in SEEDS:
        requirements.update(js(model_folder(seed,'XGBoost')/'model.state.json')['transform']['names'])
        requirements.update(js(model_folder(seed,'AIGINN')/'readout_v1.json')['transform']['phys_names'])
    uni=[];correlations=[];metrics=[];resampling=[]
    for name in sorted(requirements):
        raw=train[name].to_numpy(float);v=raw[np.isfinite(raw)];quant=np.quantile(v,[0,.01,.05,.25,.5,.75,.95,.99,1])
        iqr=quant[5]-quant[3];sd=np.std(v);scale=iqr if iqr>1e-12 else sd if sd>1e-12 else None
        for cid in cids:
            value=float(features.loc[cid,name]);uni.append(dict(candidate_id=cid,feature=name,candidate_value=value,
              training_min=quant[0],training_q01=quant[1],training_q05=quant[2],training_q25=quant[3],
              training_median=quant[4],training_q75=quant[5],training_q95=quant[6],training_q99=quant[7],training_max=quant[8],
              training_IQR=iqr,training_SD=sd,robust_deviation=(value-quant[4])/scale if scale else None,
              scale_rule='IQR' if iqr>1e-12 else 'SD fallback' if scale else 'constant feature',
              outside_training_range=bool(value<quant[0]-1e-8 or value>quant[8]+1e-8),
              training_missing_count=int(len(raw)-len(v)),candidate_missing=not np.isfinite(value),training_n=len(raw)))
    pd.DataFrame(uni).to_csv(OUT/'feature_domain_comparison.csv',index=False)
    names=sorted(requirements)
    for method in ['pearson','spearman']:
        corr=train[names].corr(method=method)
        for i,a in enumerate(names):
            for b in names[i+1:]:
                r=corr.loc[a,b]
                if np.isfinite(r) and abs(r)>=.9:correlations.append(dict(method=method,feature_A=a,feature_B=b,training_r=r,used_for_selection=False))
    pd.DataFrame(correlations).to_csv(OUT/'training_feature_correlations.csv',index=False)
    for seed in SEEDS:
        n=js(model_folder(seed,'XGBoost')/'model.state.json')['transform']['names']
        rows,cal=domain_space(train[n].to_numpy(float),features[n].to_numpy(float),groups,ids,cids,'selected_XGB_physical','XGBoost',seed,policy)
        metrics+=rows;resampling+=cal
    with np.load(D/'runtime/population_arrays.npz') as a:training={k:a[k][mask] for k in a.files}
    with np.load(OUT/'candidate_frozen_embeddings.npz') as a:encoded={k:np.concatenate([a[cid+'::'+k] for cid in cids]) for k in training}
    z=training['combined'];zc=encoded['combined']
    for j,space in enumerate(['global_endpoint_mean','global_endpoint_abs_difference','moving_Li_local_mean','moving_Li_local_abs_difference']):
        rows,cal=domain_space(z[:,j*256:(j+1)*256],zc[:,j*256:(j+1)*256],groups,ids,cids,space,'AIGINN',0,policy)
        metrics+=rows;resampling+=cal
    latent_rows=[];latent_arrays={};latent_forward_records=0
    import torch
    sys.path.insert(0,str(CP21/'IonPath_ALIGNN'));from heads import Head
    torch.set_num_threads(1)
    for seed in SEEDS:
        folder=model_folder(seed,'AIGINN');state=js(folder/'readout_v1.json');tr=state['transform'];pn=tr['phys_names']
        a=np.c_[module.project(z,tr),module.scale(train[pn].to_numpy(float),tr['phys_scaler'])]
        b=np.c_[module.project(zc,tr),module.scale(features[pn].to_numpy(float),tr['phys_scaler'])]
        rows,cal=domain_space(a,b,groups,ids,cids,'saved_graph_PCs_and_physics','AIGINN',seed,policy)
        metrics+=rows;resampling+=cal
        weights=torch.load(folder/state['weight_file'],map_location='cpu',weights_only=True)
        model=Head(**weights['spec']);model.load_state_dict(weights['state_dict'],strict=True);model.eval()
        assert model.kind=='Regularized_MLP' and not tr['virtual'],'No substitute representation for an unexpected readout'
        # Existing selected Path_MLP is the saved regularized MLP with three
        # physical inputs. Evaluate through its penultimate layer, not output.
        with torch.no_grad():
            h=model.net[:-1](torch.tensor(a,dtype=torch.float32)).numpy()
            hc=model.net[:-1](torch.tensor(b,dtype=torch.float32)).numpy()
        latent_forward_records+=len(a)+len(b);latent_arrays[f'seed{seed}::candidate_hidden']=hc
        rows,cal=domain_space(h,hc,groups,ids,cids,'saved_readout_penultimate','AIGINN',seed,policy)
        metrics+=rows;resampling+=cal
        for cid,x in zip(cids,hc):latent_rows.append(dict(candidate_id=cid,seed=seed,hidden_dimensions=len(x),
            hidden_l2_norm=float(np.linalg.norm(x)),hidden_mean=float(x.mean()),hidden_SD=float(x.std()),
            readout_kind=state['metadata']['selected_kind'],model_weights_sha256=sha(folder/state['weight_file'])))
    np.savez_compressed(OUT/'candidate_readout_latents.npz',**latent_arrays)
    pd.DataFrame(latent_rows).to_csv(OUT/'AIGINN_latent_vectors_summary.csv',index=False)
    allmetrics=pd.DataFrame(metrics);allmetrics[allmetrics.family=='XGBoost'].to_csv(OUT/'XGB_multivariate_domain.csv',index=False)
    allmetrics[allmetrics.family=='AIGINN'].to_csv(OUT/'AIGINN_latent_domain_comparison.csv',index=False)
    pd.DataFrame(resampling).to_csv(OUT/'training_group_domain_resampling.csv',index=False)
    complete=pd.read_csv(OUT/'feature_completeness.csv').set_index('candidate_id')
    eligibility=[]
    for cid in cids:
        for family in ['XGBoost','AIGINN']:
            for seed in SEEDS:
                m=allmetrics[(allmetrics.candidate_id==cid)&(allmetrics.family==family)&allmetrics.seed.isin([0,seed])]
                shifted=m.domain_status.ne('Within training envelope').any()
                reasons=['Unrelaxed MP-derived vacancy endpoints differ from source DFT-workflow endpoint provenance']
                if shifted:reasons.append('Training-only distance envelope exceeded in '+', '.join(m.loc[m.domain_status.ne('Within training envelope'),'space']))
                status='Conditional screening only'
                if int(complete.loc[cid,'missing_count'])>0:status='No-go';reasons.append('Required features missing')
                eligibility.append(dict(candidate_id=cid,family=family,seed=seed,input_status=status,
                  all_required_features_complete=int(complete.loc[cid,'missing_count'])==0,
                  any_distance_domain_shift=bool(shifted),severe_distance_shift=bool(m.domain_status.eq('Severe domain shift').any()),
                  endpoint_provenance_mismatch=True,reasons='; '.join(reasons),heldout_targets_used_for_thresholds=False))
    pd.DataFrame(eligibility).to_csv(OUT/'input_domain_eligibility.csv',index=False)
    dump('domain_audit_summary.json',dict(finished_UTC=now(),seconds=time.monotonic()-began,training_only_thresholds=True,
       heldout_targets_used=False,policy_sha256=sha(OUT/'domain_policy_v1.json'),training_records=len(train),training_groups=len(np.unique(groups)),
       candidate_records=len(cids),required_physical_features=len(requirements),domain_comparisons=len(metrics),
       group_resampling_diagnostic_rows=len(resampling),AIGINN_penultimate_forward_records=latent_forward_records,
       AIGINN_scalar_predictions_in_domain_audit=0,supervised_model_fits=0,
       normalization_scope='All fold-2 training features only; held-out query groups excluded from each nearest-neighbor reference. This is a support diagnostic, not a CV prediction score.',
       scalar_prediction_stage_ready=True,unconditional_screening_eligible=0,
       peak_self_RSS_bytes=int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)*(1 if sys.platform=='darwin' else 1024)))
    print(allmetrics[['candidate_id','family','seed','space','distance','training_group_q95','domain_status']].to_string(index=False))
if __name__=='__main__':main()
