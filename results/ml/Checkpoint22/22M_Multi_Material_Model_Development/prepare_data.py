"""Typed compatibility, versioned populations and target-free input reconstruction."""
import importlib.util
import numpy as np,pandas as pd
from common import *
environment()
def csv(n):return pd.read_csv(L/n)
def work():
    data=OUT/'data';data.mkdir(exist_ok=True)
    inventory=csv('DFT_LiNa_path_inventory.csv');manifest=pd.read_csv(C21/'Data/LiTraj_Path_Manifest.csv')
    raw=csv('DFT_archive_recount.csv').set_index('source_record_id')
    assert len(manifest)==1681 and manifest.source_record_id.is_unique
    assert set(manifest.source_record_id)==set(raw.index)
    assert manifest.initial_member_sha256.tolist()==raw.loc[manifest.source_record_id].initial_member_sha256.tolist()
    assert manifest.DFT_member_sha256.tolist()==raw.loc[manifest.source_record_id].DFT_member_sha256.tolist()
    assert raw.source_range_minus_unchanged_label_eV.abs().max()<1e-9
    recount=[dict(source=source,records=len(g),Li=int(g.mobile_ion.eq('Li').sum()),Na=int(g.mobile_ion.eq('Na').sum()),
        source_coordinate_blocks=g.coordinate_framework_group.nunique(),publication_keys=g.source_paper_key.nunique(),
        target_definitions=';'.join(sorted(g.target_definition.unique())),not_globally_independent_material_count=True)
        for source,g in inventory.groupby('source')]
    pd.DataFrame(recount).to_csv(OUT/'source_reconstruction.csv',index=False)
    compatibility=[
      ('Literature619 Li/Na subset','heterogeneous source Em','eV',284,'INSUFFICIENT_METADATA','No primary pooling; separate preserved source evidence','Electronic/path convention and original TS convergence unresolved'),
      ('LiTraj original DFT','sampled-profile max-minus-min energy range','eV',1681,'CONDITIONALLY_COMPARABLE','Separate same-source profile benchmark P; never call strict directional NEB','Same nonspin PBE release; five/seven images, internal minima, rigorously converged TS not verified'),
      ('External FP','external profile ranges','eV',154,'INSUFFICIENT_METADATA','Quarantine, no new training','Protocol/source provenance and path linkage unresolved'),
      ('Original exact paired BVSE','independent preconditioner profile range','eV',1681,'CONDITIONALLY_COMPARABLE','Auxiliary input; separate BVSE target; paired delta/two-stage experiments','Original exact geometric pair; BVSE range and DFT range are different fidelity targets'),
      ('Optimized BVSE','BVSE optimized profile range','eV',122421,'INCOMPATIBLE_TARGET','Separate low-fidelity inventory; no pooled DFT labels','Formula lead or scalar similarity alone does not prove DFT path identity'),
      ('BVEL crystal','network percolation threshold','eV',12807,'INCOMPATIBLE_TARGET','Separate crystal/network task inventory','Not an individual hop or paired DFT barrier'),
      ('Known-parent source inputs','atomic source-input frames','angstrom',14525,'INCOMPATIBLE_TARGET','Unlabeled geometry only; no invented paths or labels','Not 14525 complete optimized paths'),
      ('MD literature','self/chemical diffusion or activation energy','original units',int(csv('literature_extracted_observations.csv').category.str.contains('MD').sum()),'INCOMPATIBLE_TARGET','Separate typed transport evidence','Temperature, sampling, carrier/correlation conventions required'),
      ('Experiment','diffusion/conductivity/electrochemical/processing','original units',len(csv('literature_extracted_observations.csv')),'INCOMPATIBLE_TARGET','Separate task registries and locked external context','No barrier-to-conductivity conversion or target imputation'),
      ('CP22L frozen outputs','model predictions','eV',143,'INCOMPATIBLE_TARGET','Screening/reference only, never supervised labels','Model-generated values are not ground truth')]
    pd.DataFrame(compatibility,columns=['source','physical_target','units','records','compatibility','permitted_use','limitation']).to_csv(OUT/'target_compatibility_matrix.csv',index=False)
    # Strict means a typed directional target plus phase/defect/path/protocol/TS provenance.
    strict=inventory[inventory.target_definition.str.contains('verified directional',case=False,na=False) & inventory.rigorously_converged_transition_state_verified].copy()
    assert strict.empty
    strict.to_csv(data/'Dataset_A_Strict_Directional_DFT_v1.csv',index=False)
    literature=csv('literature_published_computational_context.csv').copy()
    literature['compatibility']='INSUFFICIENT_METADATA';literature['primary_training_admitted']=False
    literature['reason']='Exact phase/defect/edge/target electronic protocol not matched; reserve external context before fitting'
    literature.to_csv(data/'Dataset_B_Literature_DFT_Context_v1.csv',index=False)
    literature.iloc[:0].to_csv(data/'Dataset_B_Comparable_DFT_v1.csv',index=False)
    # Recreate the five validated algebraic endpoint-reversal-safe aliases only.
    spec=importlib.util.spec_from_file_location('cp22m_saved_symmetry',D/'feature_rules.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    features=mod.add_symmetry(pd.read_csv(C21/'Data/LiTraj_Physics_Features_v1.csv'))
    old=js(C21/'XGBoost/feature_blocks_v1.json')
    names=[mod.SYM[n][0] if n in mod.SYM else n for n in old['Combined_Physics']]
    core=[mod.SYM[n][0] if n in mod.SYM else n for n in old['CP19_12']]
    assert features.source_record_id.tolist()==manifest.source_record_id.tolist()
    assert np.isfinite(features[names+['BVSE_input_eV','target_eV']].to_numpy(float)).all()
    np.testing.assert_allclose(features.target_eV,manifest.DFT_original_profile_range_eV,atol=1e-12,rtol=0)
    np.testing.assert_allclose(features.BVSE_input_eV,manifest.BVSE_preconditioner_range_eV,atol=1e-12,rtol=0)
    parents=pd.read_csv(C21/'Data/LiTraj_Structure_Manifest.csv').set_index('material_id')
    p=features[['source_record_id','material_id','structure_group','target_eV','BVSE_input_eV',*names]].copy()
    for n in ['formula','normalized_composition','composition_group','spacegroup_number','spacegroup_symbol']:
        p[n]=p.material_id.map(parents[n])
    p['mobile_ion']='Li';p['publication_id']='LiTraj_single_PBE_source'
    p['target_definition']='nonspin-PBE sampled-profile max-minus-min energy range'
    p['units']='eV';p['strict_directional_barrier_qualified']=False
    p['candidate_id']=None;p['family']=None;p['family_evidence']=None
    membership=csv('candidate_path_membership.csv');candidates=csv('expanded_candidate_discovery.csv').set_index('candidate_id')
    membership=membership[membership.source.eq('LiTraj_DFT')]
    # Keep only unambiguous nominal assignments; phase family is not inferred from formula alone.
    ids=membership.groupby('source_record_id').candidate_id.agg(list)
    for ix,r in p.iterrows():
        matches=ids.get(r.source_record_id,[])
        if len(matches)==1:
            cid=matches[0];p.loc[ix,'candidate_id']=cid
            row=inventory[inventory.source_record_id.eq(r.source_record_id)].iloc[0]
            if pd.notna(row.declared_crystal_family):
                p.loc[ix,'family']=row.declared_crystal_family;p.loc[ix,'family_evidence']='source phase/family annotation; not space-group/formula classification'
    p.to_csv(data/'Dataset_P_Qualified_Profile_Ranges_v1.csv',index=False)
    p[['source_record_id','material_id','structure_group','target_eV','BVSE_input_eV','units','target_definition']].to_csv(data/'Dataset_C_Exact_Paired_BVSE_DFT_v1.csv',index=False)
    csv('BVSE_path_inventory.csv.gz').to_csv(data/'BVSE_Optimized_Separate_v1.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    obs=csv('literature_extracted_observations.csv')
    for category,name in [('experimental_diffusion','Dataset_D_Experimental_Diffusion_v1.csv'),('experimental_ionic_conductivity','Dataset_D_Experimental_Conductivity_v1.csv')]:
        obs[obs.category.eq(category)].to_csv(data/name,index=False)
    obs[obs.category.str.contains('MD',case=False)].to_csv(data/'MD_Separate_Transport_v1.csv',index=False)
    obs[obs.category.str.contains('micro|process|electro',case=False)].to_csv(data/'Dataset_E_Microstructure_Processing_v1.csv',index=False)
    csv('microstructure_integration_assessment.csv').to_csv(data/'Dataset_E_Material_Microstructure_Gaps_v1.csv',index=False)
    reserved=csv('external_evidence_reservation_registry.csv');reserved['locked_before_model_fit']=True;reserved['usable_exact_external_DFT_labels']=False
    reserved.to_csv(OUT/'locked_external_evidence.csv',index=False)
    exclusions=[]
    for r in inventory.itertuples():
        exclusions.append(dict(source_record_id=r.source_record_id,source=r.source,
            strict_DFT_admitted=False,profile_benchmark_admitted=r.source=='LiTraj_DFT',
            reason='Same-source typed profile task only; directional TS/protocol qualification absent' if r.source=='LiTraj_DFT' else
              ('NAMP source structural quarantine' if r.source_record_id in ['Devi2025:208','Devi2025:252','Devi2025:420'] else 'Heterogeneous/unresolved target or source protocol; no strict pooling'),
            original_label_eV=r.target_eV,label_modified=False,previous_ML_prediction_used_as_label=False))
    pd.DataFrame(exclusions).to_csv(OUT/'data_admission_and_exclusion_manifest.csv',index=False)
    # Embedding cache is a frozen representation, not a new supervised target.
    with np.load(D/'runtime/population_arrays.npz') as a:z=a['combined']
    assert z.shape==(len(p),1024) and np.isfinite(z).all()
    np.savez(OUT/'data/frozen_endpoint_embeddings_v1.npz',combined=z,source_record_ids=p.source_record_id.to_numpy(str))
    registry=[]
    for n in names:
        registry.append(dict(feature=n,availability_percent=100.,predictive_class='pre-target deterministic endpoint/proposed-edge geometry',
            units='A or A3 where suffix indicates; otherwise dimensionless/source-defined',
            provenance='CP21 endpoint feature definitions and CP22D five symmetry aliases',
            new_equilibrium_minimum_verified=False,target_saddle_used=False,formula_or_framework_ID_feature=False))
    pd.DataFrame(registry).to_csv(OUT/'feature_provenance_and_leakage.csv',index=False)
    dump('feature_blocks.json',dict(structural=names,core=core,geometry=['edge_length_A','robust_hop_length_A','segment_covalent_clearance_A'],
        auxiliary=['BVSE_input_eV'],graph_dimensions=1024,graph_PCA_components=16,
        midpoint_definition='deterministic geometric midpoint of proposed endpoints; never target saddle',new_imputation=False))
    dump('data_readiness.json',dict(strict_DFT_directional_records=0,compatible_external_DFT_records=0,profile_records=len(p),profile_coordinate_groups=p.structure_group.nunique(),
        profile_composition_groups=p.composition_group.nunique(),profile_Na_records=0,source_publications=1,paired_records=1681,
        strict_barrier_training='NO-GO: target/protocol/transition-state qualification absent',
        executed_training_target='Separate P benchmark: nonspin-PBE sampled-profile range, not a directional barrier',
        no_new_labels_from_ML=True,raw_five_image_profiles=int(raw.DFT_images.eq(5).sum()),raw_seven_image_profiles=int(raw.DFT_images.eq(7).sum()),
        internal_minimum_profiles=int(raw.internal_minimum.sum()),newly_experimental_labels_admitted=0,
        frozen_embedding_source_sha256=sha(D/'runtime/population_arrays.npz')))
INPUTS=[L/n for n in ['DFT_LiNa_path_inventory.csv','DFT_archive_recount.csv','literature_published_computational_context.csv','candidate_path_membership.csv','expanded_candidate_discovery.csv',
 'BVSE_path_inventory.csv.gz','literature_extracted_observations.csv','microstructure_integration_assessment.csv','external_evidence_reservation_registry.csv']]
INPUTS += [C21/'Data/LiTraj_Path_Manifest.csv',C21/'Data/LiTraj_Physics_Features_v1.csv',C21/'Data/LiTraj_Structure_Manifest.csv',C21/'XGBoost/feature_blocks_v1.json',D/'feature_rules.py',D/'runtime/population_arrays.npz',Path(__file__),OUT/'common.py']
def outputs():return ['source_reconstruction.csv','target_compatibility_matrix.csv','locked_external_evidence.csv','data_admission_and_exclusion_manifest.csv','feature_provenance_and_leakage.csv','feature_blocks.json','data_readiness.json']+sorted(str(p.relative_to(OUT)) for p in (OUT/'data').glob('*'))
if __name__=='__main__':stage('01_data_compatibility_and_harmonization',INPUTS,outputs,work)
