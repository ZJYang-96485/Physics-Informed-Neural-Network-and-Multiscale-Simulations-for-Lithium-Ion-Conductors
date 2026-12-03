"""Admission decisions and evidence-separated calculation queues. No fits.

Strict admission is deliberately stronger than reconstructing a numerical
profile range. Missing per-run or independent edge evidence stays conditional.
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from preservation import ROOT, OUT, D, dump, sha
sys.dont_write_bytecode=True
P=ROOT/'results/ml/Checkpoint21'
PAPER='https://arxiv.org/pdf/2609.05714v3'
DOC='https://mogroupumd.github.io/FP-DeErr/ion-migration-neb.html'

LITERATURE_LEADS={
 '100834':('Li6VCl8','other electrochemical material: primary thermal-battery cathode',
     'https://doi.org/10.1149/2.1231814jes','sealed-tube synthesis; thermal discharge at500C; not ambient reversible intercalation evidence'),
 '4819':('Li6CuB4O10','cathode-active family; polymorph correspondence unresolved',
     'https://doi.org/10.1039/C6CP01581F','limited reversible insertion reported; high-temperature conductivity not a room-temperature cathode label'),
 '247216':('Li6CuB4O10','cathode-active family; polymorph correspondence unresolved',
     'https://doi.org/10.1039/C6CP01581F','different polymorph/source ordering must be resolved separately from4819'),
 '99619':('LiVOPO4','cathode-active family; source ordered prototype not mapped to measured phase',
     'https://doi.org/10.1021/acs.chemmater.5b02609','alpha-I cathode literature; no source-matched specimen/SOC/coordinate certificate'),
 '49564':('Li3.3Mo6S8','electrochemical intercalation family; source ordering/SOC unresolved',
     'https://doi.org/10.1016/0022-4596(84)90146-4','neutron structure study; nominal fractional Li occupancy is not the ordered source-cell carrier count'),
 '417280':('Li2VSiO5','other electrochemical material: primarily anode literature',
     'https://doi.org/10.1021/acs.chemmater.3c00395','carbon-coated anode study does not qualify this exact FP phase as a cathode'),
 '19991':('Li7La3Zr2O12','solid-electrolyte family; exact phase/specimen remains unlinked',
     'https://doi.org/10.1002/anie.200701144','tetragonal source endpoint-union phase; do not transfer a cubic-garnet measurement'),
 '39761':('LiTiPO5','general ionic-conductor framework studied computationally',
     'https://ceder.berkeley.edu/publications/2022_kyujung_NatureMaterials_cornersharng_conductors.pdf',
     'paper names ICSD39761; doped target composition differs from this pristine parent and defect path'),
}

def main():
    integrity=pd.read_csv(OUT/'path_integrity_audit.csv',dtype={'icsd_id':str})
    target=pd.read_csv(OUT/'DFT_target_reconstruction.csv')
    groups=pd.read_csv(OUT/'FP_parent_structure_groups.csv',dtype={'icsd_id':str})
    cross=pd.read_csv(OUT/'exact_cross_source_matching.csv').fillna('')
    features=pd.read_csv(OUT/'conditional_pre_target_features.csv')
    feature_ids=set(features.source_record_id)
    winding=pd.read_csv(OUT/'post_target_winding_diagnostics.csv').set_index('source_record_id')
    possible=set(cross.loc[cross.other_population.eq('LiTraj1681')&cross.relationship.eq('unresolved'),'FPDeErr_record_id'])
    contracts=dict(version='CP22E_strict_reference_admission_v1',frozen_before_any_external_prediction=True,
        numerical_reference_gate='seven ordered finite DFT images with consistent identities/cells and independently reconstructed targets',
        input_gate='pre-target source endpoints, independently identified mover and unambiguous explicitly justified original migration edge',
        evidence_gate='record-linked target endpoint relaxation/convergence and DFT run protocol, not just a source-wide methods statement',
        independence_gate='coordinate parent/path crosswalk resolved against training; all equivalent parents blocked',
        domain='TaskB Li-only; Na retained separately',TaskC='exact independently computed same-parent/same-edge paired BVSE only',
        diagnostic_only='reconstructed source-MIC features are not proof of original DFT winding',
        permitted_refits='fixed recipe only when removal of exact parent-group overlap requires it',
        no_new_model_or_hyperparameter_selection=True)
    dump('admission_protocol_v1.json',contracts)
    admission=[]
    for r in integrity.itertuples():
        reasons=['original DFT edge-choice provenance absent; source-MIC compatibility is a diagnostic, not an archived input certificate',
                 'record-linked endpoint-relaxation and NEB convergence logs absent',
                 'per-run DFT settings and provenance incomplete']
        status='conditional on missing metadata'
        if not r.source_unique_MIC:
            reasons.append('multiple equally short source periodic images; target path not used to choose one')
            status='quarantined: ambiguous periodic edge'
        if r.source_to_DFT_orientation_metadata!='direct':
            reasons.append('source-to-reference endpoint orientation unresolved')
            status='quarantined: unresolved orientation'
        if r.source_record_id in possible:reasons.append('possible LiTraj parent equivalence requires verification')
        admission.append(dict(source_record_id=r.source_record_id,pathway_key=r.pathway_key,icsd_id=r.icsd_id,
            mobile_ion=r.mobile_ion,admission_status=status,numerical_profile_reconstruction_valid=True,
            source_single_mover_verified=r.source_geometry_valid,source_unique_MIC=r.source_unique_MIC,
            source_to_DFT_orientation=r.source_to_DFT_orientation_metadata,conditional_Li_scalar_features_available=r.source_record_id in feature_ids,
            independent_DFT_periodic_edge_verified=False,per_run_reference_protocol_verified=False,
            source_MIC_winding_compatible_with_reference=bool(winding.loc[r.source_record_id,'same_winding_as_chosen_source_MIC']),
            endpoint_relaxation_history_verified=False,possible_LiTraj_parent_overlap=r.source_record_id in possible,
            profile_range_external_validation_eligible=False,directional_physical_barrier_eligible=False,
            verified_cathode_subset_eligible=False,TaskC_exact_BVSE_eligible=False,
            failure_reasons='; '.join(reasons),raw_target_modified=False,
            source_reference='10.6084/m9.figshare.33332610',method_reference='10.48550/arXiv.2609.05714v3'))
    admission=pd.DataFrame(admission).merge(groups.drop(columns='icsd_id'),on='source_record_id',validate='one_to_one')
    admission.to_csv(OUT/'pathway_admission_registry.csv',index=False)
    joined=admission.merge(target,on=['source_record_id','pathway_key'],validate='one_to_one')
    statistics=[]
    for ion,g in joined.groupby('mobile_ion'):
        statistics.append(dict(mobile_ion=ion,n_paths=len(g),tight_coordinate_groups=g.endpoint_union_coordinate_group.nunique(),
            conservative_blocking_groups=g.conservative_parent_blocking_group.nunique(),
            mean_profile_range_eV=g.profile_range_eV.mean(),median_profile_range_eV=g.profile_range_eV.median(),
            sample_SD_profile_range_eV=g.profile_range_eV.std(ddof=1),minimum_profile_range_eV=g.profile_range_eV.min(),
            maximum_profile_range_eV=g.profile_range_eV.max(),n_profile_range_ge1_eV=int(sum(g.profile_range_eV>=1)),
            n_profile_range_ge2_eV=int(sum(g.profile_range_eV>=2))))
    pd.DataFrame(statistics).to_csv(OUT/'target_coverage_by_ion.csv',index=False,float_format='%.17g')
    joined[joined.profile_range_external_validation_eligible & joined.mobile_ion.eq('Li')].to_csv(OUT/'verified_external_Li_test_population.csv',index=False)
    joined[joined.mobile_ion.eq('Na')].to_csv(OUT/'separate_Na_population.csv',index=False)
    joined[joined.conditional_Li_scalar_features_available].to_csv(OUT/'conditional_Li_source_population.csv',index=False)
    recovery=joined[joined.conditional_Li_scalar_features_available & joined.source_to_DFT_orientation.eq('direct') & ~joined.possible_LiTraj_parent_overlap].copy()
    recovery['status']='metadata-recovery candidate only; not an admitted external test record'
    recovery.to_csv(OUT/'conditional_Li_metadata_recovery_population.csv',index=False)
    gates=[]
    for field in ['numerical_profile_reconstruction_valid','source_single_mover_verified','source_unique_MIC',
                  'independent_DFT_periodic_edge_verified','per_run_reference_protocol_verified',
                  'endpoint_relaxation_history_verified','profile_range_external_validation_eligible','TaskC_exact_BVSE_eligible']:
        gates.append(dict(gate=field,passed=int(admission[field].sum()),failed=int((~admission[field]).sum()),total=len(admission)))
    pd.DataFrame(gates).to_csv(OUT/'admission_gate_summary.csv',index=False)
    # Protocol facts recovered from the paper, not inferred from final forces.
    facts=[
      ('DFT','code','VASP','4.3','source-wide; version and per-run files unavailable'),
      ('DFT','XC','PBE with PAW; MP-style U where applicable','4.3','individual U, POTCAR hashes, magnetic initialization unavailable'),
      ('DFT','energy_cutoff_eV','520','4.3','source-wide'),
      ('DFT','spin_polarization','enabled','4.3','cross-protocol difference from nonspin LiTraj'),
      ('DFT','Gaussian_smearing_width_eV','0.05','4.3','source-wide'),
      ('DFT','kpoint_convention','Gamma-centered pymatgen meshes','4.3','actual meshes/density unavailable'),
      ('DFT_endpoints','fixed_cell_shape_and_volume','true','4.4','source-wide; individual relaxation histories absent'),
      ('DFT_endpoints','electronic_convergence_eV','1e-6','4.4','source-wide'),
      ('DFT_endpoints','ionic_energy_convergence_eV','1e-4','4.4','energy criterion; not 0.002eV/A force criterion'),
      ('DFT_endpoints','max_ionic_steps','1000','4.4','completion is not per-record convergence proof'),
      ('DFT_NEB','images_including_endpoints','7','4.4','also verified recordwise for all154'),
      ('DFT_NEB','force_criterion_eV_A','0.05','4.4','independently stated for DFT here; not copied from FP workflow'),
      ('DFT_NEB','max_steps','1000','4.4','per-record iteration histories missing'),
      ('DFT_NEB','optimizer_spring_tangent_climbing_status','unavailable','4.4','do not fill using FP protocol'),
      ('FP_endpoints','force_criterion_eV_A','0.002','4.7','FP-only endpoint threshold'),
      ('FP_endpoints','max_steps','500','4.7','FP workflow only'),
      ('FP_NEB','force_criterion_eV_A','0.05','4.7','separate FP protocol'),
      ('FP_NEB','max_steps','1000','4.7','separate FP protocol'),
    ]
    pd.DataFrame([dict(branch=b,parameter=p,value=v,paper_section=s,evidence_scope=e,reference=PAPER,
                     per_record_parameter_verified=(b=='DFT_NEB' and p=='images_including_endpoints')) for b,p,v,s,e in facts]).to_csv(OUT/'source_protocol_registry.csv',index=False)
    # No training artifacts are fabricated for classical comparators.
    states=[]
    for task in ['B','C']:
        for family in ['GP','RF','XGBoost','AIGINN']:
            folder=D/'models'/('Task'+task)/family
            files=sorted(p for p in folder.glob('*') if p.is_file()) if folder.exists() else []
            states.append(dict(task=task,family=family,saved_all_data_fitted_state=bool(files),
                files_json=json.dumps([str(p.relative_to(ROOT)) for p in files]),sha256_json=json.dumps([sha(p) for p in files]),
                external_inference_executed=False,fits_executed=0,
                reason='admission gates fail' if files else 'no saved fitted GP/RF artifact; creating a new fit without exact-overlap purge is outside the permitted exception'))
    pd.DataFrame(states).to_csv(OUT/'frozen_model_state_inventory.csv',index=False)
    prediction_columns=['source_record_id','mobile_ion','parent_group','source_group','model_family','target_profile_range_eV',
                        'prediction_profile_range_eV','error_eV','validation_type','target_geometry_used']
    pd.DataFrame(columns=prediction_columns).to_csv(OUT/'external_inference_predictions.csv',index=False)
    metrics=[]
    for family in ['GP','RF','XGBoost','AIGINN']:
        metrics.append(dict(task='B',model_family=family,valid_external_paths=0,independent_parents=0,source_groups=0,
            pooled_MAE_eV=np.nan,equal_parent_MAE_eV=np.nan,RMSE_eV=np.nan,R2=np.nan,mean_bias_eV=np.nan,
            maximum_parent_MAE_eV=np.nan,high_barrier_ge2_n=0,high_barrier_MAE_eV=np.nan,
            external_result='unavailable: no strictly admitted population',refits=0))
    pd.DataFrame(metrics).to_csv(OUT/'external_model_metrics.csv',index=False)
    # All source IDs remain, rather than forcing the documented106 count.
    roles=[]
    for icsd,g in integrity.groupby('icsd_id',sort=True):
        lead=LITERATURE_LEADS.get(icsd)
        roles.append(dict(icsd_id=icsd,source_formula=g.source_formula.iloc[0],mobile_ions=';'.join(sorted(set(g.mobile_ion))),
            bibliographic_lookup_attempted=True,bibliographic_lookup_registry='literature_lookup_registry.json',
            n_paths=len(g),pathway_keys=';'.join(g.pathway_key),
            role_classification='unknown or unresolved',record_level_role_verified=False,
            computational_context='general ion-migration benchmark',
            family_context=lead[1] if lead else 'no phase-specific role evidence in local reference',
            literature_lead_DOI_or_URL=lead[2] if lead else '',
            literature_evidence_limit=lead[3] if lead else 'individual ICSD bibliography not supplied; experimental role not inferred from formula',
            exact_publication_phase_coordinates_matched=False,experimental_synthesis_for_exact_source_phase_verified=False,
            charge_discharge_for_exact_source_phase_verified=False,SOC_verified=False,defect_state_verified=False,
            experimental_temperature_K=np.nan,verified_cathode_subset_eligible=False,
            review_status='primary literature lead reviewed; exact phase linkage pending' if lead else 'source-record inspected; original phase bibliography unresolved',
            source_reference='https://doi.org/10.6084/m9.figshare.33332610'))
    roles=pd.DataFrame(roles);roles.to_csv(OUT/'cathode_role_registry.csv',index=False)
    group_roles=groups.merge(roles,on='icsd_id',validate='many_to_one').groupby('conservative_parent_blocking_group').agg(
        source_ICSD_aliases=('icsd_id',lambda s:';'.join(sorted(set(s)))),n_paths=('source_record_id','size'),
        classification=('role_classification','first'),exact_phase_verified=('record_level_role_verified','any')).reset_index()
    group_roles.to_csv(OUT/'material_role_blocking_group_summary.csv',index=False)
    joined[joined.verified_cathode_subset_eligible].to_csv(OUT/'verified_cathode_subset.csv',index=False)
    # Retrospective: observed errors are explicitly allowed here and nowhere
    # in the prospective new-calculation queue.
    retro=pd.read_csv(P/'Hybrid/retrospective_DFT_revalidation_rank.csv').rename(columns={'rank':'CP21_original_rank'})
    difficult=pd.read_csv(D/'difficult_structure_groups.csv')
    pivot=difficult[difficult.task.eq('B')].pivot(index='evaluation_group',columns='model_id',values='MAE_eV').add_prefix('CP22D_group_MAE_')
    retro=retro.merge(pivot,left_on='structure_equivalence_group',right_index=True,validate='many_to_one')
    interval=pd.read_csv(D/'calibrated_GP_intervals.csv').query('task == "B"').copy()
    interval['CP22D_interval_width_eV']=interval.upper_eV-interval.lower_eV
    interval['CP22D_calibration_absolute_error_eV']=abs(interval.actual_eV-interval.prediction_eV)
    retro=retro.merge(interval[['source_record_id','CP22D_interval_width_eV','CP22D_calibration_absolute_error_eV']],on='source_record_id',validate='one_to_one')
    errcols=[c for c in retro if c.startswith('CP22D_group_MAE_')]
    retro['maximum_existing_family_group_MAE_eV']=retro[errcols].max(axis=1)
    retro=retro.sort_values(['maximum_existing_family_group_MAE_eV','CP21_original_rank'],ascending=[False,True]).drop_duplicates('structure_equivalence_group').head(25).copy()
    retro.insert(0,'CP22E_revalidation_rank',range(1,len(retro)+1))
    retro['selection_uses_existing_DFT_targets']=True
    retro['prospective_design_input_allowed']=False
    retro.to_csv(OUT/'retrospective_DFT_revalidation_queue.csv',index=False)
    prospective=pd.read_csv(P/'Hybrid/prospective_geometric_acquisition_rank.csv').rename(columns={'rank':'CP21_geometric_rank'})
    prospective['priority_basis']='prior phase evidence, missing geometric orbit closure and host-only clearance; no known target error'
    prospective['uses_known_outer_test_error']=False
    prospective['independent_model_disagreement_available_for_new_edge']=False
    prospective['network_kinetics_complete']=False
    prospective['calculation_launch_qualified']=False
    prospective.to_csv(OUT/'prospective_new_calculation_queue.csv',index=False)
    # Existing uncertainty/disagreement remains diagnostic, not calibrated for
    # an FP-DeErr external population or for the uncomputed candidate edges.
    stress=pd.read_csv(D/'generalization_stress_metrics.csv')
    complement=pd.read_csv(D/'error_complementarity.csv')
    dump('diagnostic_reuse_summary.json',dict(stress_rows=len(stress),
       stress_splits=sorted(stress.split_id.unique()),complementarity_rows=len(complement),
       mean_signed_error_correlation=float(complement.signed_error_correlation.mean()),
       calibration_rows=len(interval),external_calibration_exchangeability_verified=False,
       prospective_target_errors_used=False,retrospective_groups=len(retro)))
    candidates=[
      ('mp-559240','Pmn21 Li2MnSiO4','retain minimum-reference development candidate',
       'exact archived phase match,2 DFT source paths and audited source-cell network;0 accepted rates',
       '127atom defect reference;4 missing orbits at4.5A;stable basins,spin/polaron,finite SOC and spectra missing',
       'results/ml/Checkpoint22/22B_Physics_Feasibility/Checkpoint22B_Atomic_Mobility_Feasibility.md'),
      ('Nishimura2008_LiFePO4','Pnma LiFePO4','practical experimental alternative; not currently better prepared',
       'experimental coordinates reconstructed; source rich/dilute endpoints and mechanism context available',
       'source8FU vs reconstructed16FU SOC mismatch;no accepted common defect endpoints,prefactors or complete kinetic network',
       'results/ml/checkpoint18_olivine_alternative_readiness.json'),
      ('Li3NbS4_phase_alternative','I-43m Li3NbS4','defer until matching pathway data exist',
       'experimental coordinate evidence for I-43m parent',
       'available P-43m source barrier cannot be transferred by formula;no matching path',
       'results/ml/checkpoint18_sources/Hatz2021_Li3NbS4_phase_evidence.json')]
    pd.DataFrame([dict(candidate_id=c,phase=p,recommendation=d,available_evidence=a,missing=m,source=s,
                 accepted_physical_rates=0,predicted_optimum=False) for c,p,d,a,m,s in candidates]).to_csv(OUT/'mobility_candidate_comparison.csv',index=False)
    tasks=[
      ('scope','0','phase/SOC/ensemble','exact Pmn21 parent and validated finite-SOC phase;carrier convention and temperature grid',
       'versioned Li31Mn16Si16O64 127atom,1/32nominal vacancy scenario and independently justified stable SOC',
       'experimental SOC not inferred from nominal vacancy count;phase stability established',
       'checkpoint18_target_contract.py'),
      ('electronic','scope','charge/magnetic state','charge compensation;electron count;Mn spin/polaron initializations;POTCAR/XC/U/kpoints',
       'common converged electronic protocol and basin labels',
       'state energies and barriers converged to proposed0.02eV tolerance;metastable spin/polaron states tracked',
       'dft_provenance.py'),
      ('vacancies','electronic','defect configurations','full cell/site mapping;32candidate vacancy states;supercell convergence',
       'independent defect cells with explicit charge and periodic origin',
       'no ideal symmetry reuse until relaxed/electronic basin equivalence is verified',
       'checkpoint18_configuration_table.py'),
      ('endpoints','vacancies','stable endpoint basins','independent defect inputs,common electronic/cell protocol',
       'relaxed endpoints,energies,forces,site mapping and stable spectra',
       'proposed max force<=0.01eV/A with tighter-force sensitivity;no unreviewed unstable modes',
       'checkpoint18_endpoint_geometry.py'),
      ('edges','endpoints','migration network','relaxed basin identities,explicit directed offsets,cutoff/orbit evidence',
       'reviewed periodic state/edge list and missing mechanisms',
       'include4 missing4.5A geometric orbits plus2 archived mechanism revalidations;justify longer omitted channels',
       'checkpoint18_geometry.py'),
      ('neb','edges','directional barriers','compatible relaxed endpoint pair,periodic winding,common atom order,explicit spin/polaron path',
       'forward/reverse NEB barriers referenced to common endpoint energies',
       'retain force/step/tangent/spring logs;image and force convergence;proposed barrier change<0.02eV;peak image alone not saddle proof',
       'checkpoint18_target_contract.py'),
      ('modes','neb','minimum and saddle vibrations','real force constants,masses,constraints,mode eigenvectors,two displacement sizes',
       'compatible stable-state and saddle spectra with uncertainty',
       'one unstable saddle reaction mode;initial stable;translations explicitly identified;no guessed attempt frequency',
       'checkpoint18_tst.py;checkpoint18_force_constants.py'),
      ('prefactor','modes','attempt frequencies','matched converged spectra and explicit classical/quantum convention',
       'log Vineyard prefactors or consistently defined free-energy TST rates',
       'do not multiply a full free-energy TST rate by another vibrational prefactor;source full/approximate phonon error bounded',
       'checkpoint18_tst.py;checkpoint18_phonon_error_budget.py'),
      ('balance','prefactor','detailed balance','common node free energies and consistent saddle partition functions',
       'forward/reverse rates obeying common equilibrium distribution',
       'log rate ratio equals-(Gj-Gi)/(kBT) including state degeneracy convention;no pairwise incompatible state energies',
       'checkpoint18_balance_graph.py'),
      ('closure','balance','periodic network completeness','accepted rates for all relevant basins/events;integer offsets;omission bounds',
       'periodic communicating classes,winding and kinetic closure certificate',
       'geometric connectivity is insufficient;assess longer-hop/blocked-direction and finite-defect effects',
       'checkpoint18_winding_lattice.py;checkpoint18_network_truncation.py'),
      ('rates','closure','temperature-dependent kinetics','approved temperature grid,free energies,prefactors,carrier ensemble',
       'typed event-rate tables with parameter uncertainties',
       'all rates physical and finite;no source profile-range substituted for directional barrier',
       'checkpoint18_configuration_table.py;checkpoint18_target_contract.py'),
      ('kmc','rates','KMC and independent numerical check','qualified periodic rates,initial ensemble,replicas,time windows',
       'guarded trajectories and periodic-corrector comparison',
       'stationary distribution,finite-time/replica and time-clock checks;preserve periodic winding',
       'checkpoint18_configuration_kmc.py;checkpoint18_periodic_corrector.py;checkpoint18_kmc_clock_v2.py'),
      ('collective','kmc','collective charge diffusion','sum of modeled-ion displacements,physical time,modeled carrier count',
       'D_sigma tensor with uncertainty and separate tracer quantity',
       'include inter-ion correlations;vacancy and ion normalization explicitly reconciled',
       'checkpoint18_reversible_moments.py;checkpoint18_transport_ontology.py'),
      ('conversion','collective','charge mobility/conductivity','D_sigma,T,charge number,matched physical number density and volume',
       'mobility and ionic conductivity tensors with phase/SOC/T metadata',
       'no mixed electronic conductivity or GITT Dchem conversion without extra evidence',
       'checkpoint18_transport_ontology.py')]
    mobility=pd.DataFrame([dict(priority=i+1,calculation_id='22E_'+k,depends_on='none' if dep=='0' else '22E_'+dep,quantity=q,
       required_inputs=inp,expected_outputs=out,acceptance_criteria=criterion,
       reused_module='src/transport/'+module,status='not physically qualified;planned only',
       calculation_executed=False,accepted_real_material_targets=0) for i,(k,dep,q,inp,out,criterion,module) in enumerate(tasks)])
    mobility.to_csv(OUT/'mobility_target_readiness_registry.csv',index=False)
    mobility.to_csv(OUT/'minimum_mobility_calculation_queue.csv',index=False)
    link=[]
    for parameter in ['material composition','polymorph and lattice','physical specimen and batch','SOC and defect population',
                      'temperature','transport quantity and carrier basis','particle orientation and scale','segmentation and CBD physics','qualified representative volume']:
        link.append(dict(requirement=parameter,verified_atomic_to_NLR_link=False,
          atomic_scope='Li2MnSiO4 pilot / separate FP-DeErr and LiTraj pathways',
          microstructure_scope='NLR NMC532 specimen1-UNCAL / separate unmatched NMC811',
          required_evidence='matched measured/calculated identity and conditions plus uncertainty;no formula-only or image-feature fusion',
          current_decision='NO-GO',spatial_blocks_are_independent_ML_samples=False))
    pd.DataFrame(link).to_csv(OUT/'microstructure_linkage_readiness_registry.csv',index=False)
    dump('qualification_summary.json',dict(paths=len(admission),Li=int(sum(admission.mobile_ion.eq('Li'))),Na=int(sum(admission.mobile_ion.eq('Na'))),
       source_ICSD_identifiers=len(roles),strict_parent_coordinate_groups=groups.endpoint_union_coordinate_group.nunique(),
       conservative_parent_blocking_groups=groups.conservative_parent_blocking_group.nunique(),documented_material_count=106,
       admission_counts=admission.admission_status.value_counts().to_dict(),strict_external_Li_paths=0,exact_BVSE_pairs=0,
       conditional_Li_scalar_paths=len(feature_ids),verified_cathode_phases=0,role_leads_reviewed=len(LITERATURE_LEADS),
       Li_paths_passing_limited_source_input_overlap_screen=len(recovery),
       phase_bibliographies_missing=int(roles.literature_lead_DOI_or_URL.eq('').sum()),
       retrospective_queue=len(retro),prospective_geometric_queue=len(prospective),mobility_steps=len(mobility),
       candidate='mp-559240',accepted_physical_rates=0,new_model_fits=0,predictions_executed=0,
       incomplete_tasks=['strict external generalization metrics cannot be established','per-material original phase bibliography/experimental linkage unresolved',
          'original DFT winding and per-run convergence provenance missing','GP/RF fitted-state export unavailable under current refit restriction'],
       decisions=dict(target_reconstruction='GO',conditional_features='GO with provenance limits',external_validation='NO-GO',
                      TaskC_external='NO-GO',verified_cathode_merge='NO-GO',physical_mobility='NO-GO',microstructure_linkage='NO-GO')))
    print((OUT/'qualification_summary.json').read_text())

if __name__=='__main__':main()
