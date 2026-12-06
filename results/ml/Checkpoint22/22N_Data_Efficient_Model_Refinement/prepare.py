"""Read-only reconstruction, hierarchy diagnostics, and prospective protocol lock."""
import shutil, platform
import numpy as np,pandas as pd
from sklearn.model_selection import GroupKFold
from common import *
environment()
def run():
    for n in ['data/Dataset_P_Qualified_Profile_Ranges_v1.csv','data/frozen_endpoint_embeddings_v1.npz','group_registry.csv','locked_outer_splits.csv','locked_inner_splits.csv','feature_blocks.json']:
        p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(M/n,p)
    d=pd.read_csv(OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv');g=pd.read_csv(OUT/'group_registry.csv');b=js(OUT/'feature_blocks.json')
    import historical_replay as old
    z=np.load(OUT/'data/frozen_endpoint_embeddings_v1.npz')['combined'];pred=pd.read_csv(M/'outer_predictions_per_seed.csv.gz');replays=[];scores=[]
    for scheme in ['framework','host_chemistry']:
        for family in ['Median','XGBoost','GP','AIGINN']:
            q=pred[(pred.scheme==scheme)&(pred.task=='P_BVSE_aux')&(pred.model==family)]
            for (fold,seed),v in q.groupby(['outer_fold','seed']):
                ix=d.index[d.source_record_id.isin(v.source_record_id)];v=v.set_index('source_record_id').loc[d.iloc[ix].source_record_id]
                p=old.predict_saved(M/f'jobs/{scheme}_{fold}_P_BVSE_aux/models/{family}_seed{seed}',d.iloc[ix],z[ix]);err=float(np.max(abs(p-v.prediction_eV)))
                assert err<2e-5;replays.append(dict(scheme=scheme,fold=fold,model=family,seed=seed,max_difference_eV=err,records=len(ix)))
            q=q.groupby(['source_record_id','validation_group'],as_index=False).agg(actual_eV=('actual_eV','first'),prediction_eV=('prediction_eV','mean'))
            score=old.macro(q.actual_eV,q.prediction_eV,q.validation_group);scores.append(dict(scheme=scheme,model=family,records=len(q),groups=q.validation_group.nunique(),group_MAE_eV=score))
    pd.DataFrame(replays).to_csv(OUT/'22M_saved_model_replay.csv',index=False);s=pd.DataFrame(scores);s.to_csv(OUT/'22M_reproduced_scores.csv',index=False)
    assert abs(s.query("scheme=='host_chemistry' and model=='AIGINN'").group_MAE_eV.iloc[0]-.24410461455)<1e-8
    assert abs(s.query("scheme=='host_chemistry' and model=='Median'").group_MAE_eV.iloc[0]-.507852199586)<1e-8
    p=pd.read_csv(C21/'Data/LiTraj_Path_Manifest.csv').set_index('source_record_id').loc[d.source_record_id].reset_index()
    def edge(r,images=True):
        a=int(r.source_full_parent_index);v=int(r.target_full_parent_index);im=tuple(int(getattr(r,'periodic_'+k)) for k in 'abc') if images else ()
        return str((r.material_id,min((a,v,im),(v,a,tuple(-x for x in im)))))
    p['specified_edge_key']=[edge(r) for r in p.itertuples()];p['wrapped_endpoint_index_pair']=[edge(r,False) for r in p.itertuples()]
    p[['source_record_id','specified_edge_key','wrapped_endpoint_index_pair','initial_member_sha256','DFT_member_sha256','DFT_image_count','DFT_minimum_internal','DFT_forward_eV','DFT_reverse_eV','XC']].to_csv(OUT/'path_identity_registry.csv',index=False)
    hierarchy=dict(records=len(d),literal_parent_materials=d.material_id.nunique(),coordinate_groups=g.framework_group.nunique(),host_composition_components=g.host_component.nunique(),full_compositions=d.composition_group.nunique(),source_publications=d.publication_id.nunique(),protocol_labels=p.XC.nunique(),specified_edges_reversal_canonical=p.specified_edge_key.nunique(),wrapped_endpoint_index_pairs=p.wrapped_endpoint_index_pair.nunique(),initial_file_hashes=p.initial_member_sha256.nunique(),strict_directional_qualified=int(d.strict_directional_barrier_qualified.sum()),Li=int((d.mobile_ion=='Li').sum()),Na=int((d.mobile_ion=='Na').sum()),annotated_family_records=int(d.family.notna().sum()),annotated_family_names=d.family.dropna().nunique())
    diagnostics=[];sizes=[]
    for col in ['framework_group','host_component']:
        x=pd.DataFrame(dict(g=g[col],y=d.target_eV));stats=x.groupby('g').y.agg(['size','mean','var']);N=len(x);K=len(stats);nb=(N-(stats['size']**2).sum()/N)/(K-1)
        msb=float((stats['size']*(stats['mean']-x.y.mean())**2).sum()/(K-1));msw=float(((stats['size']-1)*stats['var'].fillna(0)).sum()/(N-K));icc=(msb-msw)/(msb+(nb-1)*msw)
        diagnostics.append(dict(level=col,records=N,groups=K,largest_group=int(stats['size'].max()),Kish_group_size_balance=float(N*N/(stats['size']**2).sum()),unbalanced_one_way_ICC=icc,between_MS=msb,within_MS=msw,exact_effective_sample_size=None))
        for name,r in stats.iterrows():sizes.append(dict(level=col,group=name,records=int(r['size']),mean_target_eV=r['mean'],sd_target_eV=float(np.sqrt(r['var'])) if np.isfinite(r['var']) else None))
    pd.DataFrame(diagnostics).to_csv(OUT/'dependence_diagnostics.csv',index=False);pd.DataFrame(sizes).to_csv(OUT/'group_size_distribution.csv',index=False)
    x=d[b['structural']].round(8);h=pd.util.hash_pandas_object(x,index=False);dup=pd.DataFrame(dict(source_record_id=d.source_record_id,descriptor_hash=h.astype(str),host_component=g.host_component));dup['duplicate_descriptor']=h.duplicated(keep=False);dup.to_csv(OUT/'descriptor_redundancy.csv',index=False)
    hierarchy['unique_rounded_descriptor_vectors']=int(h.nunique());hierarchy['duplicate_descriptor_records']=int(dup.duplicate_descriptor.sum());dump('data_hierarchy.json',hierarchy)
    chemistry=[n for n in b['structural'] if n.startswith(('feat_','cp19_'))];path=[n for n in b['structural'] if n not in chemistry and (n.startswith(('e21_midpoint','segment_','voro_')) or n in ['edge_length_A','robust_hop_length_A'])];structure=[n for n in b['structural'] if n not in chemistry+path]
    # Hop length is a path variable, regardless of its historical prefix.
    if 'robust_hop_length_A' in chemistry:chemistry.remove('robust_hop_length_A');path.append('robust_hop_length_A')
    blocks={'chemistry':chemistry,'structure':structure,'pathway':path,'chemistry_structure':chemistry+structure,'structure_pathway':structure+path,'full':b['structural'],'BVSE':b['structural']+['BVSE_input_eV']};dump('refinement_feature_blocks.json',blocks)
    # Alternative assignment randomizes group identity, never individual records.
    rng=np.random.default_rng(22317);u=np.array(sorted(g.host_component.unique()));rng.shuffle(u);mapping={v:i%3 for i,v in enumerate(u)}
    alt=pd.DataFrame(dict(source_record_id=d.source_record_id,host_component=g.host_component,fold=g.host_component.map(mapping)));alt.to_csv(OUT/'alternative_host_group_folds.csv',index=False)
    ext=dict(locked_UTC=now(),profile_range_records=[],directional_NEB_records=[],profile_status='NO_GO_INDEPENDENT_PROFILE_RANGE_VALIDATION',NEB_status='NO_GO_PENDING_RECORD_LEVEL_DIRECTION_AND_CONVERGENCE',previous_28_context_records_sha256=sha(M/'locked_external_evidence.csv'),no_external_labels_used_for_selection=True)
    dump('locked_external_validation.json',ext)
    dump('protocol.json',dict(version='CP22N_v1',locked_UTC=now(),data_sha256=sha(OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv'),outer_sha256=sha(OUT/'locked_outer_splits.csv'),inner_sha256=sha(OUT/'locked_inner_splits.csv'),external_lock_sha256=sha(OUT/'locked_external_validation.json'),seeds=SEEDS,primary_metric='mean of per-held-out-group MAE',selection='two inner group folds; configuration chosen without outer labels; seed 22301 for tuning',primary_schemes=['host_chemistry','framework'],tasks=['full','BVSE'],GP_optimization_iterations=18,selection_budgets=[.2,.4,.6,.8,1.],selection_seeds=[22311,22312,22313],learning_curve_scope='budget-local inner configuration selection',acquisition_scope='retrospective; acquired labels only; fixed prespecified GP, same outer tests',histories_read_only=True,physical_simulations=0))
    dump('environment.json',dict(platform=platform.platform(),python=sys.version,CPU_threads=1,device='CPU',new_installs=0))
    (OUT/'22M_Reproducibility_Audit.md').write_text('# Checkpoint 22M reproducibility\n\n'+s.to_markdown(index=False)+'\n\nAll saved outer predictions were replayed for the four principal BVSE-assisted models, including all three neural seeds. Records, splits, group weights and target match. Neural predictions are averaged across seeds before group MAE. The comparison is identical-population but not independent-source validation. Historical GP/NN hyperparameters and preprocessing remain recorded in 22M model.json files. No historical model was refitted.\n')
    (OUT/'Effective_Sample_Size_and_Dependence.md').write_text('# Data hierarchy and dependence\n\n'+json.dumps(hierarchy,indent=2)+'\n\n'+pd.DataFrame(diagnostics).to_markdown(index=False)+'\n\nGroups are operational holdout units, not proven independent physical observations. Kish counts describe group-size imbalance only; they are not an effective training sample size. ICC is a descriptive unbalanced one-way random-effects estimate, not proof of exchangeability or a basis for a precise ESS. One publication/protocol source prevents source-held-out validation. Wrapped endpoint index pairs omit periodic winding; canonical specified edges retain it. Initial-file hashes are not complete endpoint-pair structural fingerprints. Symmetry-equivalent paths were not globally established, and unknown structural families remain unknown. Repeated compositions and parent aliases motivate host-component validation. No record was removed.\n')
if __name__=='__main__':
    if (OUT/'protocol.json').exists():
        assert sha(OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv')==js(OUT/'protocol.json')['data_sha256']
        print('Existing preparation lock verified; no locks rewritten.');sys.exit(0)
    stage('01_reproduce_and_lock',[Path(__file__),OUT/'common.py',M/'outer_predictions_per_seed.csv.gz',M/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv'],lambda:[str(p.relative_to(OUT)) for p in OUT.glob('*.csv')]+['protocol.json','data_hierarchy.json','environment.json','refinement_feature_blocks.json','locked_external_validation.json','22M_Reproducibility_Audit.md','Effective_Sample_Size_and_Dependence.md'],run)
