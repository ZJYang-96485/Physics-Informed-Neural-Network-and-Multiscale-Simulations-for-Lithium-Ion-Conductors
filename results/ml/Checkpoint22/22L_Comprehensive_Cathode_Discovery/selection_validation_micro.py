"""Transparent planning priorities, leakage feasibility and scale separation."""
import numpy as np,pandas as pd
from common import *
from portfolio import BASE,REASONS
environment()
MICRO={
 'LMSO':('Liu2018;Sato2012','polymorph/particle/coating contrast','parent geometry and defect preparation','phase loss, interfaces and disorder','No matched 3D electrode or orientation field'),
 'LFP':('Nishimura2008;Malik2010;Cogswell2012;SurfaceDiffusion2018','channel thickness, surface mobility and phase separation','anisotropic mobility, chemical free energy, interface energy, surface reactions','antisites, finite channels and electron/ion coupling','Strong particle/PFM literature; local TEM/cell-CT are not an RVE'),
 'LCO':('Uxa2023;Ohishi2022','single/polycrystal and orientation contrast','ab/c transport tensor and specimen-dependent boundary conditions','SOC, vacancy arrangements and stacking','LCO/LCBO imaging lead is a solid-state specimen'),
 'LMO':('Hoang2014;LMOMechanics2022;LMOMultiscale2022','porous/spinel mechanical comparison','phase- and lithiation-dependent elasticity/reactions','Jahn-Teller distortion, Mn dissolution and interfaces','No matched local 3D specimen'),
 'LNMO':('LNMODefects2023;Amin2017LNMO;LNMOThinFilm2023;LNMOPhase2013','order/disorder, particle size and separate-carrier transport','defect thermodynamics, transport vs SOC and surface-reaction laws','high-voltage electrolyte compatibility and cation disorder','Bulk pellets/films differ from composite electrodes'),
 'LMP':('Sugiyama2020LMP;Flack2022;LMPMorphology2016','channel-scale nanocrystal thickness and etching','defect/correlation convention and coating/contact evidence','polarons, disorder and surface chemistry','Enhanced-sampling MD is not an unbiased macroscopic diffusivity'),
 'LFSO':('Armstrong2011;Hanzel2011;LFSOMechanics2017','cycling-induced phase/cation rearrangement','phase-specific thermodynamics, elasticity and kinetics','as-prepared versus cycled structure','Different polymorphs cannot share one scalar transport law'),
 'LFPP':('Clark2012;Clark2014','two-dimensional network versus olivines','directional rates and phase/defect populations','antisite bypass versus blocking','No matched local DFT endpoint/experimental specimen'),
 'LFSF':('Tripathi2011;Chung2012;Ati2012;Radha2012','moisture/morphology-dependent polymorph nucleation','tavorite/triplite identity and surface/phase energetics','synthesis moisture, phase and unresolved local movers','Recover endpoint correspondence before predictive use'),
 'LFPOF':('Song2025LFPOF;LFPOF2014','local path inference plus polyanion/anion-chemistry contrast','phase/SOC/potential qualification and independent examples','one local parent cannot validate material transfer','No matched particle/electrode microstructure'),
 'NMC811':('NMCParticle2021;NMCCracks2020','strongest local catalogue and primary crack/grain/particle comparison','specimen-resolved geometry/orientation, elasticity, reactions and SOC','inter/intragranular cracks, cation mixing, surface reconstruction','NMC532 pore factors cannot be relabeled NMC811'),
 'NFP_O':('Zhu2013;Ong2011;Tealdi2016','controlled Li/Na olivine and processing comparison','phase/SOC identity, channel orientation and electronic contacts','metastable olivine versus maricite','One local source path; no matched 3D map'),
 'NVP':('Bui2015;Wang2022;Yang2022','Na porous-carbon/process contrast','Na/polaron ordering, phase-specific paths and matched specimen','carbon connectivity, Na occupancy and electronic branch','No local DFT/BVSE migration pair recovered'),
 'NFPP':('Clark2014;Barpanda2013NFPP;NFPPFullCell2015','Na/Li pyrophosphate network comparison','exact polymorph/defect geometry and independent DFT protocol','multidimensional connectivity and electrode balance','Literature-only local path support; full-cell capacity is separate'),
 'NTMO':('Quinzeni2022;Chakrabarty2024','tunnel-axis particle morphology and Na-site occupation','directional network, Na distribution and phase/particle state','occupancy/dopant compensation and cycling phase evolution','No recovered local atomic endpoint pair')}

def selection():
    d=pd.read_csv(OUT/'expanded_candidate_discovery.csv').set_index('candidate_id')
    refs=pd.read_csv(OUT/'literature_evidence_database.csv');obs=pd.read_csv(OUT/'literature_extracted_observations.csv')
    scans=pd.read_csv(OUT.parent/'22A_Dataset_Audit/BIL_scan_inventory.csv')
    availability=pd.read_csv(OUT/'candidate_prediction_coverage_final.csv').set_index('candidate_id')
    rows=[];dimensions=[]
    for cid,r in d.iterrows():
        papers=refs[refs.original_research & refs.candidate_ids.str.split(';').map(lambda x:cid in x)]
        values=obs[obs.candidate_id.eq(cid)];chem='NMC811' if cid=='NMC811' else 'LFP' if cid=='LFP' else 'LCO' if cid=='LCO' else '__none__'
        imaging=scans[scans.chemistry.eq(chem)]
        comp=3 if r.exact_original_DFT_BVSE_pairs else 2 if r.source_name_DFT_paths else 1 if r.BVEL_formula_lead_crystals else 0
        if cid=='NAMP':comp=0
        scores=dict(computational_data=comp,structural_diversity=2 if len(papers) else 1 if r.computational_lead else 0,
            atomic_transport=3 if len(values[values.category.str.contains('diffusion|conductivity|activation',regex=True)]) else 2 if len(papers[papers.investigation_categories.str.contains('DFT/NEB|MD',regex=True)]) else 1 if r.source_name_DFT_paths else 0,
            cathode_phase_stability=2 if len(papers) else 1 if r.computational_lead else 0,
            microstructure_relevance=3 if len(imaging) or len(papers[papers.investigation_categories.str.contains('microstructure')])>=2 else 2 if len(papers) else 0,
            literature_experiment=3 if len(papers)>=3 and len(values) else 2 if len(papers)>=2 else 1 if len(papers) else 0)
        if cid=='LNP':scores['cathode_phase_stability']=1 # high-voltage reference/control, not a practical optimum
        for name,score in scores.items():
            dimensions.append(dict(candidate_id=cid,dimension=name,evidence_level=score,scale='0 missing/held;1 limited lead;2 specific evidence;3 stronger coverage, never calibrated physical merit',
                evidence=f'DFT source paths={r.source_name_DFT_paths}; LiTraj={r.LiTraj_DFT_paths}; paired={r.exact_original_DFT_BVSE_pairs}; primary papers={len(papers)}; typed observations={len(values)}; catalogue scans={len(imaging)}',
                missing='exact phase/defect/path and specimen correspondence; numerical completeness is not qualification',numeric_weight=None,composite_score=None))
        reason=REASONS.get(cid,'Reserve/phase-control lead; expands discovery but does not add enough complementary ready evidence to this bounded portfolio.')
        if cid=='NAMP':reason='Quarantined local structure inputs; published family remains scientifically relevant. No new input or guessed repair.'
        if cid=='L3VP':reason='Strong Li NASICON-related reserve; current local support is BVEL composition leads, while NVP supplies the active NASICON contrast.'
        if cid=='LVP':reason='Data-rich within-paper reserve; many VOPO4 hops/polymorphs do not supply independent publications or experimental transport matches.'
        if cid=='NVPF':reason='Strong fluorophosphate reserve; current bounded Na portfolio prioritizes olivine/NASICON/pyrophosphate/tunnel contrasts; no local path pair.'
        if cid=='P2_NNM':reason='Specific P2 composition retained as an acquisition lead; no exact local path/phase or recovered material-specific original study admitted.'
        if cid=='LNP':reason='Locally represented high-voltage olivine control; not a synthesis-ready practical winner. Predictions are labeled reserve-control results.'
        role='active structural pilot' if cid=='LMSO' else 'research portfolio' if cid in BASE else 'quarantine' if cid=='NAMP' else 'reserve or phase control'
        if cid in BASE and not r.source_name_DFT_paths and not r.LiTraj_DFT_paths:role='literature/microstructure acquisition member'
        row=dict(candidate_id=cid,formula=r.formula,mobile_ion=r.mobile_ion,family=r.family,selected=cid in BASE,role=role,
            qualification='published family evidence; exact phase/path qualification remains record-specific' if len(papers) else 'source/chemistry lead; cathode evidence incomplete',
            rationale=reason,source_name_DFT_paths=r.source_name_DFT_paths,LiTraj_DFT_paths=r.LiTraj_DFT_paths,
            source_framework_blocks=r.source_qualified_framework_blocks,LiTraj_coordinate_blocks=r.LiTraj_coordinate_blocks,
            BVEL_formula_lead_crystals=r.BVEL_formula_lead_crystals,optimized_BVSE_formula_lead_paths=r.optimized_BVSE_formula_lead_paths,
            exact_original_DFT_BVSE_pairs=r.exact_original_DFT_BVSE_pairs,primary_papers=len(papers),typed_literature_observations=len(values),
            local_imaging_catalogue_scans=len(imaging),distinct_imaging_samples=imaging.sampleID.nunique(),
            actual_ML_inference=bool(availability.loc[cid,'actual_inference_executed']) if cid in availability.index else cid=='LNP',
            independent_external_path_validation=False,stable_synthesis_ready_optimum=False,
            previous_22K_selected=r.selected_22K,previous_22K_reassessment='retained with explicit data/structure limitations' if r.selected_22K else 'new or reserve',**scores)
        rows.append(row)
    full=pd.DataFrame(rows);full.to_csv(OUT/'candidate_qualification_matrix.csv',index=False)
    short=full.set_index('candidate_id').loc[BASE].reset_index();short.to_csv(OUT/'fifteen_material_shortlist.csv',index=False)
    pd.DataFrame(dimensions).to_csv(OUT/'six_dimension_evidence_scorecard.csv',index=False)
    sensitivity=[]
    alternatives={
        'scientific_diversity':BASE,
        'computational_readiness':full[full.candidate_id.ne('NAMP')].sort_values(['computational_data','LiTraj_coordinate_blocks','source_framework_blocks','primary_papers'],ascending=False,kind='stable').candidate_id.tolist(),
        'engineering_microstructure':full[full.candidate_id.ne('NAMP')].sort_values(['microstructure_relevance','local_imaging_catalogue_scans','literature_experiment','atomic_transport'],ascending=False,kind='stable').candidate_id.tolist()}
    for scenario,order in alternatives.items():
        order=['LMSO']+[c for c in order if c!='LMSO'];selected=order[:15]
        for rank,cid in enumerate(order,1):sensitivity.append(dict(scenario=scenario,candidate_id=cid,planning_rank=rank,in_first15=cid in selected,
            rank_is_predicted_performance=False,weights_fitted=False,rule='fixed family/controlled-comparison plan' if scenario=='scientific_diversity' else 'explicit lexicographic evidence priorities; no weighted composite',
            purpose='research allocation sensitivity, not practical material performance ranking'))
    pd.DataFrame(sensitivity).to_csv(OUT/'prioritization_sensitivity.csv',index=False)
    short.groupby(['mobile_ion','family'],dropna=False).size().rename('systems').reset_index().to_csv(OUT/'shortlist_family_distribution.csv',index=False)
    short[['candidate_id','source_name_DFT_paths','LiTraj_DFT_paths','source_framework_blocks','LiTraj_coordinate_blocks','BVEL_formula_lead_crystals','optimized_BVSE_formula_lead_paths','exact_original_DFT_BVSE_pairs']].to_csv(OUT/'shortlist_DFT_BVSE_coverage_matrix.csv',index=False)
    dump('selection_decision.json',dict(selected=BASE,systems=len(BASE),Li=int(short.mobile_ion.eq('Li').sum()),Na=int(short.mobile_ion.eq('Na').sum()),
        structural_families=short.family.nunique(),old_22K_five_reassessed_and_retained=True,selection_used_prediction_magnitude=False,
        final_research_portfolio_is_not_optimized_material_list=True,no_composite_score=True,independent_external_validation_ready=0,
        data_ready_interpretation='Exact pre-target source inputs and saved models can support exploratory path queries; a material design qualification is a separate gate.'))

def validation_microstructure():
    short=pd.read_csv(OUT/'fifteen_material_shortlist.csv');refs=pd.read_csv(OUT/'literature_evidence_database.csv').set_index('reference_id')
    scans=pd.read_csv(OUT.parent/'22A_Dataset_Audit/BIL_scan_inventory.csv');rows=[];leads=[]
    for cid in BASE:
        ids,opportunity,required,risk,limit=MICRO[cid]
        chemistry={'NMC811':'NMC811','LFP':'LFP','LCO':'LCO'}.get(cid,'__none__');q=scans[scans.chemistry.eq(chemistry)]
        rows.append(dict(candidate_id=cid,morphology_opportunity=opportunity,orientation='numerical orientation/grain registration unavailable for exact atomistic specimen',
            grain_boundaries='phase/SOC-specific boundary resistance/network unresolved',particle_size='source-specific published quantities retained in literature observations',
            porosity_tortuosity_CBD='No new matched segmented 3D representative volume; pore/solid/electronic phases remain distinct',
            cracking_phase_evolution=risk,PFM_particle_inputs_required=required,primary_references=ids,
            catalogue_scans=len(q),catalogue_sample_IDs=q.sampleID.nunique(),electrode_scans=int(q.scanType.eq('ELECTRODE').sum()),
            local_image_volume_downloaded=False,exact_atomistic_particle_electrode_tuple=False,limitation=limit))
        for r in q.to_dict('records'):
            leads.append(dict(candidate_id=cid,scanID=r['scanID'],sampleID=r['sampleID'],chemistry=r['chemistry'],scanType=r['scanType'],scanModality=r['scanModality'],
                sampleDescription=r['sampleDescription'],original_reference=r.get('citations'),original_dataset_links=r.get('zenodoLinks'),
                acquired_here=False,same_atomistic_specimen=False,metadata_source='CP22A BIL_scan_inventory.csv'))
    pd.DataFrame(rows).to_csv(OUT/'microstructure_integration_assessment.csv',index=False)
    pd.DataFrame(leads).to_csv(OUT/'shortlist_imaging_catalogue_leads.csv',index=False)
    B=OUT.parent/'22B_Physics_Feasibility';C=OUT.parent/'22C_RVE_Qualification'
    pore=pd.read_csv(B/'pore_transport_results.csv');sensitivity=pd.read_csv(B/'pore_sensitivity_summary.csv')
    reconstruction=sensitivity[sensitivity.comparison.str.contains('omega0.99',regex=False)]
    gates=pd.read_csv(C/'RVE_acceptance_gates.csv');gates.to_csv(OUT/'preserved_RVE_acceptance_gates.csv',index=False)
    pd.read_csv(K/'multiscale_quantity_and_input_contract.csv').to_csv(OUT/'multiscale_quantity_and_input_contract.csv',index=False)
    dump('microstructure_preservation_and_readiness.json',dict(past_pore_cases=len(pore),past_accepted_cases=int(pore.accepted.sum()),
        inherited_CBD_relative_change_min=float(reconstruction.relative_change_from_base.min()),
        inherited_CBD_relative_change_max=float(reconstruction.relative_change_from_base.max()),
        RVE_decision=js(C/'scientific_summary.json')['decision'],RVE_failed_gates=gates[~gates.passed].gate.tolist(),
        source_NMC532_not_NMC811=True,new_solver_jobs=0,new_FVM_MD_PFM_jobs=0,new_volume_downloads=0,
        exact_new_atomic_particle_electrode_tuples=0,numerical_orientation_status=js(B/'orientation_feasibility.json')['status'],
        strongest_engineering_anchor='NMC811:31 catalogue scans plus primary single/polycrystal crack/transport studies; still no exact local atomic path',
        strong_particle_references=['LFP','LCO'],strong_Na_morphology_contrast=['NTMO','NVP'],
        no_barrier_to_effective_sigma_conversion=True))
    # Recompute only memberships/counts using current frozen assignments; no training.
    membership=pd.read_csv(OUT/'candidate_path_membership.csv');p=pd.read_csv(OUT/'DFT_LiNa_path_inventory.csv')
    A=pd.read_csv(C21/'Data/Cathode_Physics_Features_v1.csv');BF=pd.read_csv(D/'validation_assignments.csv')
    a_counts=A.groupby('conservative_component').size()
    feasibility=[
      dict(strategy='framework holdout',population='A',current_units=A.conservative_component.nunique(),practical_support='4 strict source/framework connected components; largest47/61 paths',
        structural_minimum='at least k disjoint groups for k-fold; every outer training set must retain enough groups for inner validation',limitation='Not 23 independent families; a source/framework holdout can purge most rows'),
      dict(strategy='framework holdout',population='B/C',current_units=BF.fit_group.nunique(),practical_support='826 coordinate blocking units within one Li-only source protocol',structural_minimum='nonoverlapping coordinates/endpoints and fidelity aliases; source and material independence audited separately',limitation='Same-publication held-out groups do not prove new-family/cross-ion transfer'),
      dict(strategy='publication holdout',population='A',current_units=A.source_paper_group.nunique(),practical_support='12 papers collapse through shared frameworks into4 strict components',structural_minimum='at least2 independent source units for a simple train/test; more are needed for reliable comparisons',limitation='A paper touching a large component must purge all related records'),
      dict(strategy='publication holdout',population='B/C',current_units=1,practical_support='UNSUPPORTED within a single source paper',structural_minimum='at least one additional fully qualified external source for any publication-domain test',limitation='No frozen GP posterior available for new candidate queries'),
      dict(strategy='Li-to-Na transfer',population='B/C',current_units=0,practical_support='UNSUPPORTED: no Na labels/paired inputs in B/C',structural_minimum='independent Na frameworks with the same target contract; no Li/Na framework/paper leakage',limitation='Legacy A Na output is not evidence of B/C Na transfer'),
      dict(strategy='Li-to-Na transfer',population='A',current_units=4,practical_support='Purged testNa leaves6Li paths/1component; testLi leaves8Na/2components',structural_minimum='independent chemistry/family coverage on both sides, beyond just having both ion labels',limitation='Ion, chemistry, processing and source remain confounded')]
    for cid in BASE:
        d=membership[(membership.candidate_id==cid)&membership.source.eq('LiTraj_DFT')]
        wanted=set(d.source_record_id);test=BF[BF.source_record_id.isin(wanted)];groups=set(test.fit_group);train=BF[~BF.fit_group.isin(groups)]
        feasibility.append(dict(strategy='nominal material holdout',population='B/C',candidate_id=cid,current_units=len(groups),test_paths=len(test),train_paths=len(train),
            practical_support='size-only proposed partition' if len(test) else 'UNSUPPORTED: no current B/C records',
            structural_minimum='withhold all polymorph/SOC/reverse-edge and parent aliases appropriate to the question',
            limitation='Formula alone does not certify all aliases; no new split was trained or frozen'))
    pd.DataFrame(feasibility).to_csv(OUT/'independent_validation_feasibility.csv',index=False)
    pd.read_csv(K/'current_cathode_validation_units.csv').to_csv(OUT/'preserved_cathode_connected_units.csv',index=False)
    pd.read_csv(K/'generalization_partition_feasibility.csv').to_csv(OUT/'inherited_group_partition_sizes.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    # Reserve primary sources before any future training; eligibility is still false.
    obs=pd.read_csv(OUT/'literature_extracted_observations.csv')
    reserved=obs[['evidence_id','candidate_id','reference_id','doi','category','quantity']].copy()
    reserved['reservation']='external-context hold; do not train before quantity/phase/specimen qualification'
    reserved['independent_DFT_path_validation_ready']=False
    reserved.to_csv(OUT/'external_evidence_reservation_registry.csv',index=False)
    dump('NVP_pathway_recovery_assessment.json',dict(candidate='Na3V2(PO4)3',local_DFT_path_records=int(p[p.candidate_id.eq('NVP')].shape[0]),
        local_Na_BVSE_paths=0,local_formula_MP_electrode_context_rows=2,
        primary_sources=['10.1039/C4TA00230J','10.1039/C5CP05323D','10.1039/D1TA09249A'],
        original_path_files_recovered=0,publisher_access='primary page GET403; indexed original text/metadata available, no SI coordinates retrieved',
        no_Na_path_fabricated=True,TaskBC_Li_only_inference_supported=False,
        priority='recover source phase/Na occupancy/polaron states/endpoints and exact edge before inference; do not convert MP voltage documents to transport labels'))
    dump('validation_readiness_decision.json',dict(new_training=0,independent_external_matches=0,external_sources_reserved_before_future_fitting=True,
        family_generalization_claim=False,material_independence_is_not_guaranteed_by_formula=True,
        acquisition_goal='Obtain source- and phase-resolved same-target paths spanning additional independent families and Na chemistries. Required unit counts are split-specific feasibility bounds, not sample-size guarantees.',
        NAMP_frozen_rows_unchanged=True,NAMP_new_queries_suppressed=True))

INPUTS=[OUT/n for n in ['expanded_candidate_discovery.csv','literature_evidence_database.csv','literature_extracted_observations.csv','candidate_prediction_coverage_final.csv','candidate_path_membership.csv','DFT_LiNa_path_inventory.csv']]
INPUTS += [OUT.parent/'22A_Dataset_Audit/BIL_scan_inventory.csv',C21/'Data/Cathode_Physics_Features_v1.csv',D/'validation_assignments.csv',
    K/'multiscale_quantity_and_input_contract.csv',K/'current_cathode_validation_units.csv',K/'generalization_partition_feasibility.csv',
    OUT.parent/'22B_Physics_Feasibility/pore_transport_results.csv',OUT.parent/'22B_Physics_Feasibility/pore_sensitivity_summary.csv',OUT.parent/'22B_Physics_Feasibility/orientation_feasibility.json',
    OUT.parent/'22C_RVE_Qualification/RVE_acceptance_gates.csv',OUT.parent/'22C_RVE_Qualification/scientific_summary.json',Path(__file__),OUT/'common.py',OUT/'portfolio.py']
SOUT=['candidate_qualification_matrix.csv','fifteen_material_shortlist.csv','six_dimension_evidence_scorecard.csv','prioritization_sensitivity.csv','shortlist_family_distribution.csv','shortlist_DFT_BVSE_coverage_matrix.csv','selection_decision.json']
VOUT=['microstructure_integration_assessment.csv','shortlist_imaging_catalogue_leads.csv','preserved_RVE_acceptance_gates.csv','multiscale_quantity_and_input_contract.csv',
    'microstructure_preservation_and_readiness.json','independent_validation_feasibility.csv','preserved_cathode_connected_units.csv','inherited_group_partition_sizes.csv.gz',
    'external_evidence_reservation_registry.csv','NVP_pathway_recovery_assessment.json','validation_readiness_decision.json']
if __name__=='__main__':
    stage('08a_transparent_portfolio_prioritization',INPUTS,SOUT,selection)
    stage('07_validation_microstructure_assessment',INPUTS+[OUT/'fifteen_material_shortlist.csv'],VOUT,validation_microstructure)
