"""Audit saved representations and hypothetical purged partitions; never fit."""
import json
import numpy as np,pandas as pd
from common import *
from candidates import SELECTED
environment()

ALIASES={
 'sym_radial_distortion':('x20_initial_radial_distortion','x20_final_radial_distortion','mean'),
 'sym_anion_Q4':('x20_initial_Q4','x20_final_Q4','mean'),
 'sym_site_voronoi_A3':('e21_initial_voronoi_A3','e21_final_voronoi_A3','mean'),
 'sym_face_effective_CN':('e21_initial_face_effective_CN','e21_final_face_effective_CN','mean'),
 'sym_abs_delta_anion_CN':('e21_initial_anion_proxy_CN_3p0','e21_final_anion_proxy_CN_3p0','absdiff')}
def aliases(d):
    d=d.copy()
    for key,(a,b,op) in ALIASES.items():d[key]=abs(d[b]-d[a]) if op=='absdiff' else (d[a]+d[b])/2
    return d

def work():
    paths=pd.read_csv(OUT/'DFT_LiNa_path_inventory.csv').set_index('source_record_id')
    cathode=aliases(pd.read_csv(C21/'Data/Cathode_Physics_Features_radius_v2.csv'))
    main=aliases(pd.read_csv(C21/'Data/LiTraj_Physics_Features_radius_v2.csv'))
    protocol=js(D/'experimental_protocol_v1.json');names=protocol['feature_blocks']['Sym_Combined']
    assert len(names)==len(set(names))==27
    manifest=js(C21/'IonPath_ALIGNN/embedding_manifest_v1.json')
    finite_B={r['key'] for r in manifest['records'] if r['finite']}
    with np.load(R/'Checkpoint20B/Hybrid/frozen_endpoint_path_embeddings_v1.npz',allow_pickle=False) as z:
        ids_A=z['source_record_ids'].tolist();a_finite=np.isfinite(z['endpoint']).all(1)
        encoded_A={key for key,ok in zip(ids_A,a_finite) if ok}
    coverage=[];material=[]
    for population,data in [('A_frozen_provisional_cathodes',cathode),('B_general_Li_DFT',main)]:
        data=data.copy();data['candidate_id']=data.source_record_id.map(paths.candidate_id)
        for cid in SELECTED:
            group=data[data.candidate_id.eq(cid)];complete=0
            for feature in names:
                valid=np.isfinite(pd.to_numeric(group[feature],errors='coerce')).sum()
                coverage.append(dict(candidate_id=cid,population=population,feature_name=feature,
                    records_in_frozen_population=len(group),valid_values=int(valid),
                    valid_pct=100*valid/len(group) if len(group) else None,
                    missing_not_zero_when_no_records=True,stage='pre-target independent endpoints and specified edge; geometry proxies, not an actual saddle',
                    target_DFT_path_required=False,new_features_computed=False))
            if len(group):complete=int(np.isfinite(group[names].to_numpy(float)).all(1).sum())
            latent=sum((sid in encoded_A if population.startswith('A_') else all(sid+':'+endpoint in finite_B for endpoint in ['initial','final'])) for sid in group.source_record_id)
            blocks=group.conservative_component.nunique() if population.startswith('A_') else group.structure_group.nunique()
            material.append(dict(candidate_id=cid,population=population,records=len(group),coordinate_or_conservative_groups=blocks,
                complete_27_scalar_rows=complete,complete_scalar_pct=100*complete/len(group) if len(group) else None,
                saved_finite_endpoint_encoding_rows=int(latent),saved_encoding_pct=100*latent/len(group) if len(group) else None,
                exact_paired_BVSE_rows=len(group) if population.startswith('B_') else 0,
                XGB_GP_share_scalar_representation=True,AIGINN_encoding_is_model_validation=False,
                missing_material_is_not_zero_feature_value=True))
    pd.DataFrame(coverage).to_csv(OUT/'cross_material_feature_coverage.csv',index=False)
    pd.DataFrame(material).to_csv(OUT/'cross_material_representation_readiness.csv',index=False)
    feature_rows=[]
    registry=pd.read_csv(C21/'Data/Feature_Registry_v3.csv').set_index('feature_name')
    for name in names:
        alias=name in ALIASES
        original=registry.loc[name] if name in registry.index else None
        chemistry_only=name in ['feat_mobile_ion_Na','cp19_host_Z_mean','cp19_host_Z_std','feat_host_fraction_O','feat_host_fraction_F','feat_host_fraction_P']
        feature_rows.append(dict(feature_name=name,definition=json.dumps(ALIASES[name]) if alias else str(original.formula_v2) if original is not None else 'source registry definition',
            units='dimensionless' if alias and name!='sym_site_voronoi_A3' else 'angstrom3' if name=='sym_site_voronoi_A3' else str(original.units_v2) if original is not None else None,
            available_from_equilibrium_crystal_alone=chemistry_only,endpoint_or_migration_edge_required=not chemistry_only,
            target_NEB_transition_state_required=False,independent_low_fidelity_path_required=False,
            leakage_class='pre-target geometry/chemistry',newly_calculated=False,
            limitation='Mathematical availability does not certify electronic/magnetic state, carrier population, defect relaxation or out-of-domain accuracy'))
    # This scalar is kept in a different feature class and target cohort.
    feature_rows.append(dict(feature_name='BVSE_input_eV',definition='original exactly paired BVSE preconditioner range',units='eV',
        available_from_equilibrium_crystal_alone=False,endpoint_or_migration_edge_required=True,
        target_NEB_transition_state_required=False,independent_low_fidelity_path_required=True,
        leakage_class='independent low fidelity; paired Task C only',newly_calculated=False,
        limitation='Cannot substitute a formula-matched BVEL threshold or different optimized BVSE label'))
    pd.DataFrame(feature_rows).to_csv(OUT/'feature_availability_and_leakage_registry.csv',index=False)
    missing=[
      ('vacancy_fraction_and_arrangement','LCO;LFP;NFP_O;LMSO;NVP','atomic counts exist; charge-neutral reference/SOC/site capacity not uniformly certified','vacancy count, arrangement and carrier population are distinct from elemental mobile fraction'),
      ('local_electronic_state','all','not in current 27 scalars','polaron position, TM moments, oxidation/charge-state branch and spin treatment'),
      ('connected_path_network','all','incomplete and not rate-qualified','a specified hop cannot determine long-time material transport'),
      ('defect_formation_and_blocking','LFP;NFP_O;LMSO','not uniformly source-resolved','antisite populations and vacancy/interstitial equilibria; no invented equilibrium concentrations'),
      ('relaxed_candidate_geometry','all','source-only or incomplete qualification','independent defect minima and consistent periodic path images'),
      ('hop_direction_relative_to_crystal_axes','LFP;LCO;NFP_O;LMSO','current compact scalars do not explicitly resolve a validated crystallographic transport tensor','orientation-relative path information and symmetry-aware axes; lengths alone are insufficient'),
      ('particle_orientation_and_interfaces','all','no exact atomistic-to-imaged-specimen linkage','orientation, grain-boundary resistance and reaction/CEI parameters'),
      ('Na_exact_BVSE_pairs','NFP_O;NVP','none in current paired LiTraj set','requires separately acquired and geometry-matched Na low-fidelity paths'),
      ('NVP_local_path_structures','NVP','zero local DFT paths','full phase/SOC-resolved independent endpoints and convergence/protocol evidence')]
    pd.DataFrame([dict(descriptor_or_input=x,candidate_ids=y,current_status=z,scientific_role=w) for x,y,z,w in missing]).to_csv(OUT/'missing_physical_inputs.csv',index=False)
    # Proposed partition sizes only: frozen splits/models are untouched.
    plans=[];members=[]
    def partition(population,data,kind,name,mask,block):
        held=set(data.loc[mask,block]);test=data.loc[mask];train=data.loc[~data[block].isin(held)]
        purge=data.loc[data[block].isin(held)&~mask]
        assert set(train[block]).isdisjoint(test[block])
        plans.append(dict(population=population,validation_question=kind,heldout_unit=str(name),
            train_paths=len(train),test_paths=len(test),purged_related_paths=len(purge),
            train_blocking_groups=train[block].nunique(),test_blocking_groups=len(held),
            train_Li=int(train.mobile_ion.eq('Li').sum()),train_Na=int(train.mobile_ion.eq('Na').sum()),
            test_Li=int(test.mobile_ion.eq('Li').sum()),test_Na=int(test.mobile_ion.eq('Na').sum()),
            source_paper_overlap_count=len(set(train.source_paper_key)&set(test.source_paper_key)),
            block_definition=block,model_trained=False,predictive_performance_reported=False,
            interpretation='size-only feasibility; not an executed validation or new frozen protocol'))
        if name in SELECTED or kind=='cross_ion':
            for role,part in [('train',train),('test',test),('purged',purge)]:
                for r in part.itertuples():members.append(dict(population=population,validation_question=kind,heldout_unit=str(name),
                    source_record_id=r.source_record_id,partition=role,blocking_group=getattr(r,block)))
    for population,features in [('A',cathode),('B',main)]:
        data=features[['source_record_id']].merge(paths.reset_index()[['source_record_id','mobile_ion','candidate_id',
            'coordinate_framework_group','source_paper_key','declared_crystal_family','reported_formula']],on='source_record_id',validate='one_to_one')
        if population=='A':
            data=data.merge(features[['source_record_id','verified_framework_group','conservative_component','connected_group','composition_family_group']],
                on='source_record_id',validate='one_to_one');block='conservative_component'
            framework='verified_framework_group';family='declared_crystal_family'
        else:
            data=data.merge(features[['source_record_id','structure_group']],on='source_record_id',validate='one_to_one')
            block='structure_group';framework='coordinate_framework_group'
            # Explicit chemical stratum, not an inferred topology family.
            data['host_element_set']=data.reported_formula.map(lambda f:'-'.join(sorted(e.symbol for e in __import__('pymatgen.core',fromlist=['Composition']).Composition(f).elements if e.symbol!='Li')))
            family='host_element_set'
        for name in sorted(data[framework].unique()):partition(population,data,'leave_one_framework_block_out',name,data[framework].eq(name),block)
        for cid in SELECTED:partition(population,data,'leave_one_nominal_material_out',cid,data.candidate_id.eq(cid),block)
        for name in sorted(data[family].dropna().unique()):partition(population,data,'leave_one_declared_family_out' if population=='A' else 'leave_one_host_element_set_out',name,data[family].eq(name),block)
        for ion in ['Li','Na']:partition(population,data,'cross_ion',ion,data.mobile_ion.eq(ion),block)
    pd.DataFrame(plans).to_csv(OUT/'generalization_partition_feasibility.csv',index=False)
    pd.DataFrame(members).to_csv(OUT/'selected_partition_membership.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    group=cathode.groupby('conservative_component').agg(paths=('source_record_id','size'),
        Li=('mobile_ion',lambda x:int(x.eq('Li').sum())),Na=('mobile_ion',lambda x:int(x.eq('Na').sum())),
        framework_blocks=('verified_framework_group','nunique'),papers=('source_bibtex_key','nunique')).reset_index()
    group.to_csv(OUT/'current_cathode_validation_units.csv',index=False)
    # Saved performance is historical context, not recomputed model evaluation.
    promotion=pd.read_csv(D/'model_promotion_assessment.csv')
    promotion.to_csv(OUT/'historical_model_promotion_context.csv',index=False)
    dump('generalization_readiness_decision.json',dict(
        conclusion='A shared input/quantity framework is feasible; predictive transport generalization across the five cathodes is not demonstrated.',
        existing_models=['XGBoost with pre-target physical descriptors','GP using the same scalar representation','AIGINN project readouts of a frozen published bulk ALIGNN encoder'],
        primary_scalar_features=len(names),frozen_A_paths=len(cathode),frozen_A_conservative_groups=cathode.conservative_component.nunique(),
        frozen_A_historical_groups=cathode.connected_group.nunique(),B_paths=len(main),B_coordinate_groups=main.structure_group.nunique(),
        B_mobile_ions=['Li'],B_has_Na_transfer_validation=False,
        no_automatic_new_training_admission=True,new_model_fits=0,new_model_inference=0,
        caution='Numeric feature coverage is not structural integrity or scientific applicability. NAMP source issues are additional reasons to withhold cathode benchmark claims without adjudication.',
        paper_holdout_for_B='impossible within one source protocol/paper; independent external data required',
        cross_family_label_harmonization='reported Em, profile range and experimental diffusion/conductivity remain different targets',
        PINN_or_transport_equation_enforcement_claim=False))

OUTPUTS=['cross_material_feature_coverage.csv','cross_material_representation_readiness.csv',
 'feature_availability_and_leakage_registry.csv','missing_physical_inputs.csv','generalization_partition_feasibility.csv',
 'selected_partition_membership.csv.gz','current_cathode_validation_units.csv','historical_model_promotion_context.csv',
 'generalization_readiness_decision.json']
INPUTS=[OUT/'DFT_LiNa_path_inventory.csv',C21/'Data/Cathode_Physics_Features_radius_v2.csv',
 C21/'Data/LiTraj_Physics_Features_radius_v2.csv',C21/'Data/Feature_Registry_v3.csv',D/'experimental_protocol_v1.json',
 C21/'IonPath_ALIGNN/embedding_manifest_v1.json',R/'Checkpoint20B/Hybrid/frozen_endpoint_path_embeddings_v1.npz',
 D/'model_promotion_assessment.csv',Path(__file__),OUT/'candidates.py',OUT/'common.py']
if __name__=='__main__':stage('04_representation_validation_audit',INPUTS,OUTPUTS,work,force='--force' in sys.argv)
