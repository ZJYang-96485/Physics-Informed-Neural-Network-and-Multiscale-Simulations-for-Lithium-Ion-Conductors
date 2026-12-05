"""Quantity-compatible diagnostics and separate future learning contracts."""
import numpy as np,pandas as pd
from common import *
from portfolio import BASE
environment()
def comparisons():
    pred=pd.read_csv(OUT/'candidate_predictions_per_model_seed.csv')
    raw=pd.read_csv(OUT/'DFT_LiNa_path_inventory.csv').set_index('source_record_id')
    obs=pd.read_csv(OUT/'literature_extracted_observations.csv')
    rows=[]
    for r in pred.itertuples():
        available=pd.notna(r.source_record_id) and r.source_record_id in raw.index
        actual=float(raw.loc[r.source_record_id,'target_eV']) if available else None
        compatible=r.population=='frozen_BC_source_path' and r.task in ['B','C']
        classification='TRAINING_OVERLAP' if r.training_record_seen else 'RELATED_STRUCTURE_EVIDENCE' if compatible else 'INSUFFICIENT_INFORMATION'
        error=r.prediction_eV-actual if compatible else None
        rows.append(dict(candidate_id=r.candidate_id,path_id=r.path_id,model_id=r.model_id,task=r.task,family=r.family,seed=r.seed,
            prediction_eV=r.prediction_eV,source_value_eV=actual,source_target_definition=raw.loc[r.source_record_id,'target_definition'] if available else 'no target for unrelaxed proposal',
            comparison_classification=classification,source_publication_overlap=r.training_publication_seen,
            quantitative_comparison_permitted=compatible,error_eV=error,absolute_error_eV=abs(error) if error is not None else None,
            relative_error=error/actual if compatible and actual>1e-8 else None,
            independent_external_validation=False,
            interpretation='same archived sampled-profile target; old development population, not a new external test' if compatible else 'No error assigned: Em/path convention or target/proposal correspondence unverified'))
    comparison=pd.DataFrame(rows);comparison.to_csv(OUT/'prediction_source_comparisons.csv',index=False)
    # A literature value is never attached to a proposed hop by formula alone.
    literature=[]
    for r in obs.itertuples():
        q=pred[pred.candidate_id.eq(r.candidate_id)]
        incompatible=r.category.startswith(('experimental','MD')) or r.category in ['microstructure','processing','electrochemical_performance']
        literature.append(dict(evidence_id=r.evidence_id,candidate_id=r.candidate_id,reference_id=r.reference_id,doi=r.doi,
            literature_quantity=r.quantity,literature_units=r.original_units,literature_method=r.method,prediction_rows_available=len(q),
            comparison_classification='METHOD_INCOMPATIBLE' if len(q) and incompatible else 'INSUFFICIENT_INFORMATION',
            reason='Different physical observable: no migration-energy error can be computed' if len(q) and incompatible else 'No valid local prediction or exact phase/defect/path correspondence',
            exact_structure_path_match=False,quantitative_error_permitted=False,error=None,
            source_can_be_independent_scientific_context=True,independent_external_validation=False))
    pd.DataFrame(literature).to_csv(OUT/'literature_prediction_compatibility.csv',index=False)
    context=pd.read_csv(OUT/'literature_published_computational_context.csv').copy()
    context['comparison_classification']='INSUFFICIENT_INFORMATION'
    context['quantitative_error_permitted']=False
    context['reason']='Published directional/step barrier and phase/defect protocol have no verified local path match; no formula-based error'
    context['independent_external_validation']=False
    context.to_csv(OUT/'published_barrier_prediction_compatibility.csv',index=False)
    matched=comparison[comparison.quantitative_comparison_permitted]
    report=[]
    # Summarize three seeds per path first; seeds do not increase independent n.
    for (task,family),d in matched[matched.model_id.str.startswith('D_')].groupby(['task','family']):
        paths=d.groupby('path_id').agg(prediction_eV=('prediction_eV','mean'),actual_eV=('source_value_eV','first'))
        error=paths.prediction_eV-paths.actual_eV
        report.append(dict(task=task,family=family,paths=len(paths),candidate_systems=d.candidate_id.nunique(),
            MAE_eV=abs(error).mean(),RMSE_eV=np.sqrt(np.mean(error**2)),bias_eV=error.mean(),
            evaluation_scope='archived same-source development paths replayed through frozen outer-fold models',
            independent_external_test=False,not_a_new_cross_chemistry_leaderboard=True))
    pd.DataFrame(report).to_csv(OUT/'within_source_replay_metrics.csv',index=False)
    disagreements=[]
    for (pid,task,seed),d in pred[pred.model_id.str.startswith('D_')].groupby(['path_id','task','seed']):
        p=d.set_index('family')
        if {'XGBoost','AIGINN'}<=set(p.index):
            x,n=p.loc['XGBoost','prediction_eV'],p.loc['AIGINN','prediction_eV']
            disagreements.append(dict(path_id=pid,candidate_id=p.loc['XGBoost','candidate_id'],task=task,seed=seed,
                XGBoost_eV=x,AIGINN_eV=n,neural_minus_XGB_eV=n-x,absolute_disagreement_eV=abs(n-x),
                same_target_definition=True,new_ensemble_created=False))
    pd.DataFrame(disagreements).to_csv(OUT/'model_disagreement.csv',index=False)
    proposals=pd.read_csv(I/'candidate_physical_features.csv').rename(columns={'candidate_id':'path_id'})
    names=['path_id','edge_length_A','MIC_length_A','segment_covalent_clearance_A','voro_min3_A3','e21_initial_face_effective_CN']
    contrast=proposals[names].merge(pred[pred.population.eq('22I_prospective_LMSO')].groupby(['path_id','family']).prediction_eV.mean().unstack().reset_index(),on='path_id',validate='one_to_one')
    contrast['interpretation']='Existing four structures only; model/descriptor association is not causal sensitivity or a fitted physical law'
    contrast['synthetic_structure_or_feature_perturbation']=False
    contrast.to_csv(OUT/'prospective_descriptor_prediction_contrast.csv',index=False)
    # Existing GP uncertainty is descriptive only on its original archived rows.
    archived=pd.read_csv(OUT/'archived_GP_and_median_candidate_references.csv')
    gp=archived[archived.model_id.eq('GP')].copy()
    gp['nominal_interval_lower_eV']=gp.prediction_eV-1.96*gp.GP_SD_eV
    gp['nominal_interval_upper_eV']=gp.prediction_eV+1.96*gp.GP_SD_eV
    gp['archived_nominal_interval_covers_label']=gp.actual_eV.between(gp.nominal_interval_lower_eV,gp.nominal_interval_upper_eV)
    gp['candidate_external_coverage_claim']=False
    gp.to_csv(OUT/'archived_GP_nominal_coverage.csv',index=False)
    availability=pd.read_csv(OUT/'candidate_prediction_availability.csv')
    for idx,r in availability.iterrows():
        q=pred[pred.candidate_id.eq(r.candidate_id)]
        availability.loc[idx,'actual_prediction_rows']=len(q)
        availability.loc[idx,'actual_predicted_paths']=q.path_id.nunique()
        availability.loc[idx,'actual_inference_executed']=bool(len(q))
        availability.loc[idx,'reliable_effective_transport_prediction_available']=False
    availability.to_csv(OUT/'candidate_prediction_coverage_final.csv',index=False)
    dump('comparison_summary.json',dict(actual_prediction_rows=len(pred),shortlisted_systems_with_actual_predictions=int(availability.actual_inference_executed.sum()),
        independent_external_target_matches=0,independent_external_validation_results=0,
        external_numeric_errors_fabricated=False,matched_same_source_replay_rows=len(matched),
        GP_new_candidate_inference_available=False,seed_spread_is_calibrated_uncertainty=False,
        output_quantities_not_conductivity=True,engineering_material_ranking_from_barrier_alone=False))

def harmonize():
    directory=OUT/'harmonized';directory.mkdir(exist_ok=True)
    d=pd.read_csv(OUT/'DFT_LiNa_path_inventory.csv')
    common=['source_record_id','source','mobile_ion','reported_formula','actual_endpoint_formula','declared_spacegroup','coordinate_framework_group','source_paper_key','source_dataset_doi','original_XC']
    for source,name,target in [('Devi2025_literature','DFT_reported_Em.csv.gz','reported_Em_eV'),('LiTraj_DFT','DFT_PBE_profile_ranges.csv.gz','DFT_sampled_profile_range_eV'),('FPDeErr_quarantined','external_DFT_quarantined_ranges.csv.gz','retrospective_profile_range_eV')]:
        q=d[d.source.eq(source)][common+['target_eV','target_definition','scientific_training_admission']].rename(columns={'target_eV':target})
        q['CP22L_new_training_admission']=False;q.to_csv(directory/name,index=False,compression={'method':'gzip','mtime':0})
    lower=pd.read_csv(OUT/'BVSE_path_inventory.csv.gz')
    for source,name,column in [('LiTraj_optimized_BVSE122k','BVSE_optimized_ranges.csv.gz','optimized_BVSE_range_eV'),('LiTraj_original_paired_BVSE','BVSE_original_preconditioners.csv.gz','original_BVSE_preconditioner_range_eV')]:
        q=lower[lower.source.eq(source)].rename(columns={'target_eV':column});q['fidelity']='independent low fidelity';q['can_replace_DFT_target']=False
        q.to_csv(directory/name,index=False,compression={'method':'gzip','mtime':0})
    pd.read_csv(OUT/'BVEL_parent_crystal_inventory.csv').to_csv(directory/'BVEL_network_thresholds.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    obs=pd.read_csv(OUT/'literature_extracted_observations.csv')
    partitions={
        'MD_diffusion_evidence.csv':obs.category.str.startswith('MD'),
        'experimental_diffusion_evidence.csv':obs.category.eq('experimental_diffusion'),
        'experimental_ionic_conductivity.csv':obs.category.eq('experimental_ionic_conductivity'),
        'electrochemical_performance.csv':obs.category.eq('electrochemical_performance'),
        'microstructure_and_processing.csv':obs.category.isin(['microstructure','processing']),
        'experimental_activation_energies.csv':obs.category.eq('experimental_activation_energy')}
    for name,mask in partitions.items():obs[mask].to_csv(directory/name,index=False)
    pd.read_csv(OUT/'literature_published_computational_context.csv').to_csv(directory/'published_computational_context_not_training.csv',index=False)
    dictionary=[
      ('material_unit_id','identifier','source::coordinate-block/literal crystal ID','Source-qualified observation unit; not global experimentally unique material'),
      ('candidate_id','identifier','curated nominal material system','Composition/phase scope in expanded_candidate_discovery.csv; does not assert exact crystal identity'),
      ('coordinate_framework_group','identifier','source-specific geometric blocking group','Do not count supercells/repeated paths as new independent materials'),
      ('source_record_id','identifier','original source path ID','Preserve source/edge image and reverse-path aliases; never predictive input'),
      ('doi','identifier','registered DOI','Metadata verified through public Crossref; scientific claims require primary text'),
      ('reported_Em_eV','eV','original literature-reported migration scalar','Directionality unverified; not profile range, D, or conductivity'),
      ('DFT_sampled_profile_range_eV','eV','max(stored DFT image energies)-min(stored DFT image energies)','Internal minima and uneven sampling do not supply directional rates or converged saddle'),
      ('optimized_BVSE_range_eV','eV','separate optimized lower-fidelity individual-path range','Never replace a DFT label or the original exact paired preconditioner'),
      ('original_BVSE_preconditioner_range_eV','eV','independent original path preconditioner paired to DFT','Requires exact parent/defect/edge match; not extra DFT samples'),
      ('E_1D_eV/E_2D_eV/E_3D_eV','eV','crystal-level BVEL connectivity threshold','Not an individual hop or ionic conductivity'),
      ('MD diffusion','original source units','finite-temperature MSD/other published estimator','Potential, T, defects, sampling and time scale explicit; enhanced sampling and extrapolations separate'),
      ('experimental diffusion','original source units','tracer/jump-model/chemical/apparent diffusivity','Measurement convention, T/SOC/specimen/contacts retained; do not equate conventions'),
      ('ionic conductivity','S/cm','published ion-specific electrical transport','No Nernst-Einstein conversion without carriers/correlation/thermodynamics'),
      ('capacity/retention/rate','mAh/g; %; C','cell- and protocol-dependent electrochemical performance','Not intrinsic solid transport; loading/recipe/T/voltage/cycling needed'),
      ('microstructure','nm; degree C; source units','morphology/crystallite size/processing','Crystallite size is not particle diameter; 2D morphology is not a representative 3D RVE'),
      ('missing value','empty/null','not recovered or unsupported','Never replaced by zero, guessed units, or nominal conditions'),
      ('new_training_eligible','boolean','false for all new literature observations','Source/path/protocol and validation qualification must precede any future training')]
    pd.DataFrame(dictionary,columns=['field_or_quantity','units','definition','qualification_limit']).to_csv(OUT/'harmonized_data_dictionary.csv',index=False)
    readiness=[
      ('DFT-only specified-path learning','existing frozen B population retained; new cathode inputs conditional','phase/defect identity, stable basins, electronic protocol and exact grouped leakage audit'),
      ('multi-fidelity learning','1681 exact original pairs retained;122421 optimized records separate','exact cross-fidelity edge matching and jointly purged parent groups'),
      ('structural representation learning','12807 parent structures;14525 known-parent input frames','original phase/role uncertainty; these are not additional DFT targets'),
      ('experimental transport prediction','typed evidence database with sparse heterogeneous observations','quantity/temperature/SOC/specimen convention and independent source coverage'),
      ('microstructure-dependent performance','primary literature and catalogue leads only','specimen registration, numerical orientation, phases/interfaces and qualified RVE')]
    pd.DataFrame(readiness,columns=['future_learning_task','current_support','missing_qualification']).to_csv(OUT/'future_training_data_readiness.csv',index=False)
    dump('harmonization_summary.json',dict(separate_quantities_preserved=True,unified_conductivity_training_column_created=False,
        new_labels_admitted=0,original_data_modified=False,physical_unit_conversions_used_for_label_creation=False,
        harmonized_files=sorted(p.name for p in directory.iterdir())))

INPUTS=[OUT/n for n in ['candidate_predictions_per_model_seed.csv','candidate_prediction_availability.csv','DFT_LiNa_path_inventory.csv','literature_extracted_observations.csv','literature_published_computational_context.csv',
    'archived_GP_and_median_candidate_references.csv','BVSE_path_inventory.csv.gz','BVEL_parent_crystal_inventory.csv']]+[I/'candidate_physical_features.csv',Path(__file__),OUT/'common.py',OUT/'portfolio.py']
COMPARE_OUTPUTS=['prediction_source_comparisons.csv','literature_prediction_compatibility.csv','published_barrier_prediction_compatibility.csv','within_source_replay_metrics.csv','model_disagreement.csv','archived_GP_nominal_coverage.csv','candidate_prediction_coverage_final.csv','comparison_summary.json','prospective_descriptor_prediction_contrast.csv']
def h_outputs():return ['harmonized_data_dictionary.csv','future_training_data_readiness.csv','harmonization_summary.json']+sorted(str(p.relative_to(OUT)) for p in (OUT/'harmonized').glob('*'))
if __name__=='__main__':
    stage('06_quantity_safe_prediction_comparison',INPUTS,COMPARE_OUTPUTS,comparisons)
    stage('06b_typed_data_harmonization',INPUTS,h_outputs,harmonize)
