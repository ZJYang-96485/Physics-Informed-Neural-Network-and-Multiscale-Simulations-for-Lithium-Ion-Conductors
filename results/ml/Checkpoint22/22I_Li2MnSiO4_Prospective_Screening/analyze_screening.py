"""Summarize frozen predictions and separate energy order from acquisition value."""
import numpy as np,pandas as pd
from cp22i_common import *
environment()
from prepare_screening import table
from audit_domain import normalize

def main():
    pred=pd.read_csv(OUT/'prospective_predictions_per_seed.csv')
    summary=pred.groupby(['candidate_id','family']).agg(mean_prediction_eV=('prediction_eV','mean'),
       seed_SD_eV=('prediction_eV','std'),minimum_eV=('prediction_eV','min'),maximum_eV=('prediction_eV','max'),
       seeds=('seed','nunique'),negative_predictions=('negative_model_failure','sum')).reset_index()
    summary['seed_range_eV']=summary.maximum_eV-summary.minimum_eV
    stability=[]
    for row in summary.itertuples():
        errors=[]
        for seed in SEEDS:
            job=D/'jobs'/f'B_outer2_seed{seed}';selection=pd.read_csv(job/'model_selection.csv')
            selected=selection.loc[selection['selected_XGB' if row.family=='XGBoost' else 'selected_AIGINN'],'candidate'].item()
            inner=pd.read_csv(job/'inner_predictions.csv.gz');errors.extend(inner.loc[inner.model_id.eq(selected),'absolute_error_eV'])
        threshold=float(np.median(errors));stability.append(dict(candidate_id=row.candidate_id,family=row.family,
            training_only_inner_OOF_median_abs_error_eV=threshold,seed_range_eV=row.seed_range_eV,
            seed_instability_flag=row.seed_range_eV>threshold,
            threshold_labels='Only fold-2 training labels via saved inner OOF predictions',confidence_interval=False))
    stable=pd.DataFrame(stability);summary=summary.merge(stable,on=['candidate_id','family','seed_range_eV'],validate='one_to_one')
    summary['prediction_rank_within_family']=summary.groupby('family').mean_prediction_eV.rank(method='min').astype(int)
    summary.to_csv(OUT/'prospective_prediction_summary.csv',index=False)
    stable.to_csv(OUT/'prediction_seed_stability.csv',index=False)
    wide=summary.pivot(index='candidate_id',columns='family',values='mean_prediction_eV')
    wide['XGB_minus_AIGINN_eV']=wide.XGBoost-wide.AIGINN
    wide['absolute_disagreement_eV']=abs(wide.XGB_minus_AIGINN_eV)
    wide.reset_index().to_csv(OUT/'model_disagreement.csv',index=False)
    # Per-seed disagreements are not synthetic ensemble labels or uncertainty.
    paired=pred.pivot(index=['candidate_id','seed'],columns='family',values='prediction_eV')
    paired.assign(XGB_minus_AIGINN_eV=paired.XGBoost-paired.AIGINN).reset_index().to_csv(OUT/'model_disagreement_per_seed.csv',index=False)
    eligibility=pd.read_csv(OUT/'input_domain_eligibility.csv')
    output=[]
    for (cid,family),g in eligibility.groupby(['candidate_id','family']):
        s=summary[(summary.candidate_id==cid)&(summary.family==family)].iloc[0]
        status='No-go' if s.seeds!=3 or s.negative_predictions or g.input_status.eq('No-go').any() else 'Conditional screening only'
        output.append(dict(candidate_id=cid,family=family,seeds=int(s.seeds),feature_completeness=True,
            input_domain_status=g.input_status.iloc[0],model_eligibility=status,
            negative_model_failure=bool(s.negative_predictions),seed_instability_flag=bool(s.seed_instability_flag),
            endpoint_provenance_mismatch=True,unconditional_applicability=False,
            rationale='Unrelaxed proposed defect endpoints; domain distances do not verify basins or target accuracy'))
    pd.DataFrame(output).to_csv(OUT/'prediction_eligibility_registry.csv',index=False)
    network=pd.read_csv(OUT/'network_acquisition_value.csv')
    manifest=pd.read_csv(OUT/'endpoint_manifest.csv').set_index('candidate_id')
    features=pd.read_csv(OUT/'candidate_physical_features.csv').set_index('candidate_id')
    domain=pd.read_csv(OUT/'XGB_multivariate_domain.csv').groupby('candidate_id').ratio_to_q95.max()
    queue=network[network.reference_scope.eq('exact_archived_only')].copy().set_index('candidate_id')
    orbit=network[network.reference_scope.eq('archived_orbits_geometry_only')].set_index('candidate_id')
    queue['orbit_coverage_winding_gain']=orbit.winding_rank_gain
    queue['orbit_coverage_components_reduced']=orbit.component_reduction
    queue['absolute_model_disagreement_eV']=wide.absolute_disagreement_eV
    queue['feature_distance_ratio_q95']=domain
    queue['edge_length_A']=manifest.edge_length_A
    queue['segment_covalent_clearance_A']=features.segment_covalent_clearance_A
    queue['prediction_status']='Conditional screening only'
    queue['physical_execution_authorized']=False
    queue['computational_feasibility']='127 atoms each; identical conditional electron count 781; no timing/build/VRAM proof; CP22H pending'
    queue=queue.sort_values(['winding_rank_gain','component_reduction','added_orbit_directed_events',
        'absolute_model_disagreement_eV'],ascending=[False,False,False,False])
    queue['DFT_acquisition_rank']=np.arange(1,len(queue)+1)
    # Expose the alternative geometric assumption rather than hiding its
    # materially different priorities behind an arbitrary weighted sum.
    alternative=queue.sort_values(['orbit_coverage_winding_gain','orbit_coverage_components_reduced',
        'added_orbit_directed_events','absolute_model_disagreement_eV'],ascending=[False,False,False,False])
    alternative_ranks=pd.Series(np.arange(1,len(alternative)+1),index=alternative.index)
    queue['rank_if_archived_orbits_expanded_geometrically']=alternative_ranks
    queue['primary_network_priority_tier']=queue[['winding_rank_gain','component_reduction','added_orbit_directed_events']].apply(lambda r:f"gain{r.iloc[0]}_components{r.iloc[1]}_events{r.iloc[2]}",axis=1)
    queue['acquisition_interpretation']=['Near-tied in network tier; disagreement tie-break is heuristic' if i in ['CP22I_P16','CP22I_P18'] else
       'Critical third-axis/one-component geometric closure under archived-orbit coverage; no rate transfer established' if i=='CP22I_P25' else
       'Short local alternative; no winding-rank gain at this cutoff' for i in queue.index]
    queue.reset_index().to_csv(OUT/'DFT_acquisition_priority_queue.csv',index=False)
    # Compare only cached input features/embeddings with the two known paths;
    # their target values are not used for distances, thresholds or correction.
    data=table();assignment=pd.read_csv(D/'validation_assignments.csv');train=data[assignment.outer_fold.ne(2)]
    known=data[data.source_record_id.isin(KNOWN)]
    names=js(model_folder(SEEDS[0],'XGBoost')/'model.state.json')['transform']['names']
    a,b,_=normalize(train[names].to_numpy(float),pd.concat([features[names],known[names]],ignore_index=True).to_numpy(float))
    from scipy.spatial.distance import cdist
    distances=cdist(b[:len(features)],b[len(features):])/np.sqrt(a.shape[1]);similar=[]
    for i,cid in enumerate(features.index):
        for j,rid in enumerate(known.source_record_id):similar.append(dict(candidate_id=cid,known_source_record_id=rid,
            space='Training-scaled selected XGB inputs',distance=float(distances[i,j]),uses_known_target=False))
    with np.load(D/'runtime/population_arrays.npz') as a:fullz=a['combined']
    with np.load(OUT/'candidate_frozen_embeddings.npz') as a:cz=np.concatenate([a[c+'::combined'] for c in features.index])
    module=inference_module();mask=assignment.outer_fold.ne(2);knownix=np.flatnonzero(data.source_record_id.isin(KNOWN))
    # Coordinate-wise distributions document global and moving-ion local
    # support, complementing the multivariate nearest-neighbor audit.
    training_z=fullz[mask].astype(float)
    quantiles=np.quantile(training_z,[0,.01,.25,.5,.75,.99,1],axis=0)
    coordinate_rows=[]
    block_names=['global_endpoint_mean','global_endpoint_abs_difference','moving_Li_local_mean','moving_Li_local_abs_difference']
    for cid,vector in zip(features.index,cz):
        for k,value in enumerate(vector):
            coordinate_rows.append(dict(candidate_id=cid,space=block_names[k//256],coordinate=k%256,candidate_value=float(value),
              training_min=quantiles[0,k],training_q01=quantiles[1,k],training_q25=quantiles[2,k],
              training_median=quantiles[3,k],training_q75=quantiles[4,k],training_q99=quantiles[5,k],training_max=quantiles[6,k],
              outside_training_range=bool(value<quantiles[0,k]-1e-8 or value>quantiles[6,k]+1e-8)))
    coordinate_frame=pd.DataFrame(coordinate_rows)
    coordinate_frame.to_csv(OUT/'AIGINN_embedding_coordinate_domain.csv',index=False)
    coordinate_frame.groupby(['candidate_id','space']).agg(coordinates=('coordinate','size'),
       outside_training_range=('outside_training_range','sum'),candidate_coordinate_mean=('candidate_value','mean'),
       candidate_coordinate_SD=('candidate_value','std')).reset_index().to_csv(OUT/'AIGINN_embedding_distribution_summary.csv',index=False)
    for seed in SEEDS:
        tr=js(model_folder(seed,'AIGINN')/'readout_v1.json')['transform']
        tz=module.project(fullz[mask],tr);testz=module.project(np.r_[cz,fullz[knownix]],tr)
        a,b,_=normalize(tz,testz);distances=cdist(b[:len(features)],b[len(features):])/np.sqrt(a.shape[1])
        for i,cid in enumerate(features.index):
            for j,rid in enumerate(known.source_record_id):similar.append(dict(candidate_id=cid,known_source_record_id=rid,
                seed=seed,space='Saved graph PCs',distance=float(distances[i,j]),uses_known_target=False))
    pd.DataFrame(similar).to_csv(OUT/'candidate_to_known_environment_similarity.csv',index=False)
    # Graph/global representations can almost coincide while local/path inputs
    # differ. Report actual pairwise norms rather than assuming separability.
    pairwise=[]
    for i,cid in enumerate(features.index):
        for j in range(i+1,len(features)):
            other=features.index[j]
            for k,space in enumerate(['global_mean','global_abs_difference','local_mean','local_abs_difference']):
                pairwise.append(dict(candidate_A=cid,candidate_B=other,space=space,
                    raw_L2_difference=float(np.linalg.norm(cz[i,k*256:(k+1)*256]-cz[j,k*256:(k+1)*256]))))
    pd.DataFrame(pairwise).to_csv(OUT/'candidate_representation_separability.csv',index=False)
    dump('screening_scientific_summary.json',dict(status='CONDITIONAL',candidate_paths=4,
       prospective_predictions=len(pred),all_features_complete=True,negative_predictions=int(pred.negative_model_failure.sum()),
       unconditional_candidates=0,domain_distances_within_registered_q95=True,
       not_calibrated_uncertainty=True,known_parent_group_count=1,known_path_count=2,
       broad_generalization_established=False,primary_acquisition_order=queue.index.tolist(),
       alternate_geometric_coverage_order=alternative.index.tolist(),
       ranking_sensitivity_to_network_assumptions=True,no_DFT_kinetic_rate_network_closed=True,
       predicted_quantity='max sampled DFT profile energy minus min; not directional barrier, rate, diffusion or mobility',
       physical_execution_authorized=False,matched_candidate_microstructure_available=False))
    print(summary[['candidate_id','family','mean_prediction_eV','seed_SD_eV','prediction_rank_within_family']].to_string(index=False))
    print(queue[['DFT_acquisition_rank','rank_if_archived_orbits_expanded_geometrically','winding_rank_gain','orbit_coverage_winding_gain']].to_string())
if __name__=='__main__':main()
