"""Audit existing representations;freeze all splits and hypotheses before fits."""
import sys,json,hashlib,copy
from datetime import datetime,timezone
sys.dont_write_bytecode=True
import numpy as np,pandas as pd
from sklearn.model_selection import GroupKFold
from pymatgen.core import Composition
from preflight import OUT,ROOT,CP21,sha,dump,verify,log
from common import data_table,SYM,BLOCKS,recipes

def stable_folds(groups,n,seed):
    unique=sorted(set(groups),key=lambda g:hashlib.sha256(f'{seed}:{g}'.encode()).hexdigest())
    assignment={g:i%n for i,g in enumerate(unique)}
    return np.array([assignment[g] for g in groups])

def main():
    verify()
    if (OUT/'experimental_protocol_v1.json').exists():
        p=json.loads((OUT/'experimental_protocol_v1.json').read_text())
        for file,digest in p['frozen_file_hashes'].items():assert sha(OUT/file)==digest
        print('Existing frozen protocol verified');return
    d=data_table();assert len(d)==1681 and d.fit_group.nunique()==826 and d.material_id.nunique()==867
    # Metadata families are analysis strata,never predictive identifiers.
    d['host_element_family']=d.formula.map(lambda f:'-'.join(sorted(e.symbol for e in Composition(f).elements if e.symbol!='Li')))
    d['crystal_system']=d.spacegroup_number.map(lambda x:'triclinic' if x<=2 else 'monoclinic' if x<=15 else 'orthorhombic' if x<=74 else 'tetragonal' if x<=142 else 'trigonal' if x<=167 else 'hexagonal' if x<=194 else 'cubic' if x<=230 else 'unavailable')
    cn=(d.e21_initial_anion_proxy_CN_3p0+d.e21_final_anion_proxy_CN_3p0)/2
    d['coordination_stratum']=np.where(~np.isfinite(cn),'missing',np.where(cn<=4,'mean_CN_le4',np.where(cn<=6,'mean_CN_4to6','mean_CN_gt6')))
    d['outer_fold']=stable_folds(d.fit_group,5,22204)
    cols=['source_record_id','material_id','fit_group','outer_fold','composition_group','host_element_family','crystal_system','coordination_stratum','official_split']
    d[cols].to_csv(OUT/'validation_assignments.csv',index=False)
    inner=[];calibration=[]
    for fold in range(5):
        train=d[d.outer_fold!=fold];assignment=stable_folds(train.fit_group,3,22240+fold)
        for r,i in zip(train.itertuples(),assignment):inner.append(dict(outer_fold=fold,source_record_id=r.source_record_id,fit_group=r.fit_group,inner_fold=int(i)))
        # Calibration groups fixed without targets;never used to fit the GP.
        cg=stable_folds(train.fit_group,5,22400+fold)
        for r,i in zip(train.itertuples(),cg):calibration.append(dict(outer_fold=fold,source_record_id=r.source_record_id,fit_group=r.fit_group,role='calibration' if i==0 else 'proper_train'))
    pd.DataFrame(inner).to_csv(OUT/'inner_validation_assignments.csv',index=False)
    pd.DataFrame(calibration).to_csv(OUT/'calibration_assignments.csv',index=False)
    # Direct coordinate/input audit of periodic winding,without target labels.
    records=json.loads((CP21/'Data/independent_endpoint_inputs_v1.json').read_text())['records'];edge=[]
    for r in records:
        key=(r['material_id'],min(r['parent_source_index'],r['parent_target_index']),max(r['parent_source_index'],r['parent_target_index']))
        v=np.array(r['specified_edge_vector_A']);offset=np.array(r['parent_offset'])
        if r['parent_source_index']>r['parent_target_index']:v=-v;offset=-offset
        edge.append(dict(source_record_id=r['source_record_id'],wrapped_endpoint_pair=':'.join(map(str,key)),parent_offset=json.dumps(offset.tolist()),specified_edge_length_A=float(np.linalg.norm(v)),geometry_verified=r['geometry_verified']))
    edge=pd.DataFrame(edge);counts=edge.groupby('wrapped_endpoint_pair').parent_offset.nunique();edge['distinct_periodic_offsets_for_pair']=edge.wrapped_endpoint_pair.map(counts);edge.to_csv(OUT/'periodic_path_representation_audit.csv',index=False)
    winding=int((counts>1).sum());reverse=[]
    for original,(name,a,b) in SYM.items():
        reverse.append(dict(original_feature=original,symmetry_safe_feature=name,definition='abs(final-initial)' if name.startswith('sym_abs') else '(initial+final)/2',initial_column=a,final_column=b,valid_pct=100*np.isfinite(d[name]).mean(),endpoint_changes=int((abs(d[a]-d[b])>1e-8).sum()),units='angstrom^3' if 'voronoi' in name else 'dimensionless',target_DFT_required=False,available_before_NEB=True))
    pd.DataFrame(reverse).to_csv(OUT/'endpoint_symmetry_feature_audit.csv',index=False)
    registry=pd.read_csv(CP21/'Data/Feature_Registry_v3.csv')
    names=set(BLOCKS['Combined_Physics'])|set(BLOCKS['Sym_Combined'])|{'MIC_length_A','BVSE_input_eV'}
    rows=[]
    for name in sorted(names):
        r=registry[registry.feature_name==name]
        rows.append(dict(feature_name=name,valid_pct=100*np.isfinite(d[name]).mean(),source_registry='CP21 Feature_Registry_v3.csv' if len(r) else 'CP21 exact paired input or documented arithmetic alias',prediction_stage='independent parent+specified edge;BVSE preconditioner additionally required for C' if name=='BVSE_input_eV' else 'independent parent+specified migration edge',leakage_class='independent_low_fidelity' if name=='BVSE_input_eV' else 'pre_target_geometry',original_registry_sha256=sha(CP21/'Data/Feature_Registry_v3.csv'),target_DFT_required=False,identifier_used_as_feature=False))
    pd.DataFrame(rows).to_csv(OUT/'feature_availability_leakage_audit.csv',index=False)
    # Bounded sensitivity sets;purge entire826-blocking groups touching a test row.
    splits=[]
    def add_split(name,mask,meaning):
        held=set(d.loc[mask,'fit_group']);test=d.index[mask].tolist();train=d.index[~d.fit_group.isin(held)].tolist();purged=d.index[d.fit_group.isin(held)&~mask].tolist()
        splits.append(dict(split_id=name,meaning=meaning,train_ids=';'.join(d.loc[train,'source_record_id']),test_ids=';'.join(d.loc[test,'source_record_id']),purged_ids=';'.join(d.loc[purged,'source_record_id']),train_paths=len(train),test_paths=len(test),train_groups=d.loc[train,'fit_group'].nunique(),test_groups=len(held),purged_paths=len(purged)))
    family=d.groupby('host_element_family').fit_group.nunique().sort_values(ascending=False,kind='stable')
    for name in family.head(3).index:add_split('host_elements_'+name,d.host_element_family==name,'leave-one-explicit-host-element-set-out;not a proven framework topology family')
    systems=d.groupby('crystal_system').fit_group.nunique().sort_values(ascending=False,kind='stable')
    for name in systems.head(2).index:add_split('crystal_system_'+name,d.crystal_system==name,'leave-one-spacegroup-derived-crystal-system-out;not full local environment identity')
    name=d.groupby('coordination_stratum').fit_group.nunique().idxmax();add_split('environment_'+name,d.coordination_stratum==name,'pre-target mean endpoint anion-CN stratum;all touching parent groups purged')
    add_split('high_barrier_ge2eV',d.target_eV>=2.,'deliberate target-defined extrapolation stress;train labels<2eV;not representative or prospective split')
    pd.DataFrame(splits).to_csv(OUT/'generalization_split_manifest.csv',index=False)
    d[cols].to_csv(OUT/'analysis_metadata.csv',index=False)
    contract=json.loads((CP21/'task_contracts_v1.json').read_text());dump(OUT/'task_contracts_original_v1.json',contract)
    tasks=[dict(task='A',paths=61,ions='28Li;33Na',primary_groups=4,target='original reported literature DFT Em;do not silently reinterpret its directional/range convention',action='reuse verified CP21 D_conservative_LOGO predictions;no new tuning'),dict(task='B',paths=1681,ions='Li only',primary_groups=826,target='original PBE max(image energies)-min(image energies),eV',action='nested5outer/3inner group validation'),dict(task='C',paths=1681,ions='Li only',primary_groups=826,target='same original PBE profile range as B,eV',action='exact paired preconditioner only;direct vs residual prediction'),dict(task='D',paths=None,ions='separate retrospective',primary_groups=None,target='original post-target diagnostic only',action='preserved;no prospective admission'),dict(task='E',paths=0,ions='future',primary_groups=0,target='mobility/conductivity require accepted kinetics and transport',action='not trained')]
    pd.DataFrame(tasks).to_csv(OUT/'task_target_registry.csv',index=False)
    protocol=dict(version='22D-v1',frozen_UTC=datetime.now(timezone.utc).isoformat(),seeds=[22041,22042,22043],outer_folds=5,inner_folds=3,primary_group='826 unchanged coordinate-equivalence blocks',split_seed=22204,feature_blocks=BLOCKS,recipes={task:recipes(task,22041) for task in ['B','C']},neural_kinds=['Frozen_Ridge','Regularized_MLP','Virtual_Attention','Gated_Physics']+(['Path_MLP'] if winding else []),path_MLP_justification=dict(wrapped_endpoint_pairs_with_multiple_offsets=winding,extra_existing_inputs=['edge_length_A','MIC_length_A','segment_covalent_clearance_A'],new_graph_architecture=False),neural=dict(backbone='existing frozen published ALIGNN;reuse exact endpoint/bank encodings',PC_dimensions=32,hidden=32,max_epochs=200,min_epochs=20,patience=25,epoch_selection='15% group holdout within each fitting partition;refit for selected epoch;never score outer targets',inner_epoch_holdout_seed=22501,existing_Head_and_fit_epochs_reused=True),selection=dict(metric='inner3fold equal-group MAE',tie_band_eV=.005,XGB_candidates=['XGB_sym_pseudo','XGB_sym_depth3'],C_additional_XGB_candidates=['Residual_XGB_depth3','Residual_XGB_pseudo'],original_asymmetric_recipe_control_only=True,ensemble_neural_weights=[0.,.25,.5,.75,1.],ensemble_tie_preference='smaller neural weight'),uncertainty=dict(paired_group_bootstrap_replicates=2000,bootstrap_seed=22204,interval='descriptive95%paired structure-group resampling;not experimental-specimen CI',GP_nominal_sigma=1.96,split_conformal_alpha=.1,group_calibration_score='max absolute error within each calibration structure group',guarantee='only under exchangeable groups;not established for external chemistry'),high_barrier_thresholds_eV=[1.,2.],resource_budget=dict(total_worker_wall_seconds=7200,per_job_wall_seconds=1500,max_fit_calls=3500,max_worker_RSS_bytes=1700000000,max_fraction_available_RAM=.5,numeric_threads=1,sequential_jobs=True,stop_and_record_incomplete=True),additional_sensitivities='seven frozen group-purged stress splits;fixed first seed and fixed XGB,RF,GP,Gated recipes;not extra tuning',feature_refinement='five arithmetic symmetry aliases of existing exact endpoints;two remove-block/core controls;no new descriptor library',no_downloads=True,no_atomic_simulations=True,no_microstructure_merge=True,no_full_backbone_training=True,no_commit_push=True,source_hashes={str(path.relative_to(ROOT)):sha(path) for path in [CP21/'task_contracts_v1.json',CP21/'Data/LiTraj_Physics_Features_v1.csv',CP21/'IonPath_ALIGNN/frozen_migration_embeddings_v1.npz',CP21/'Data/Feature_Registry_v3.csv']})
    frozen=['validation_assignments.csv','inner_validation_assignments.csv','calibration_assignments.csv','generalization_split_manifest.csv','periodic_path_representation_audit.csv','endpoint_symmetry_feature_audit.csv','feature_availability_leakage_audit.csv','task_target_registry.csv','task_contracts_original_v1.json','analysis_metadata.csv']
    protocol['frozen_file_hashes']={name:sha(OUT/name) for name in frozen};dump(OUT/'experimental_protocol_v1.json',protocol)
    log('experimental_protocol_frozen',winding_pairs=winding,outer=5,inner=3,seeds=protocol['seeds'],model_fits_so_far=0)
    print(json.dumps({k:protocol[k] for k in ['frozen_UTC','seeds','neural_kinds','path_MLP_justification','resource_budget']},indent=2))
if __name__=='__main__':main()
