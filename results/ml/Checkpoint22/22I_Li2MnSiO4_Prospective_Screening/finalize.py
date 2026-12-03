"""Local source/model hashes, execution accounting, and review manifests."""
import sys,platform,importlib.metadata
from datetime import datetime
from pathlib import Path
import pandas as pd
from cp22i_common import *

def main():
    b=baseline();stamp=now()
    paths=[D/n for n in ['inference.py','encode_candidate.py','feature_rules.py','common.py','model_worker.py',
       'experimental_protocol_v1.json','validation_assignments.csv','inner_validation_assignments.csv',
       'runtime/population_arrays.npz','reference_registry.csv']]
    paths += [F/n for n in ['pilot_six_orbit_evidence_index.csv','pilot_existing_reference_verification.csv',
       'Checkpoint22F_Li2MnSiO4_Pilot_Readiness.md','parent_overlap_pair_adjudication.csv','conservative_parent_group_exclusion_plan.csv']]
    paths += [G/n for n in ['supercell_site_mapping.csv','initial_final_endpoint_mapping.csv',
       'structures/mp559240_parent32_unrelaxed.json','structures/mp559240_pristine128_unrelaxed.json']]
    paths += [H/n for n in ['frozen_protocol_proposal.json','Checkpoint22H_Go_NoGo_Decision.md',
       'QE_build_manifest.json','artifact_provenance_manifest.csv']]
    paths += [CP21/n for n in ['Data/LiTraj_Physics_Features_v1.csv','Data/LiTraj_Structure_Manifest.csv',
       'IonPath_ALIGNN/encoder_requests_v1.json','IonPath_ALIGNN/frozen_migration_embeddings_v1.npz',
       'IonPath_ALIGNN/embedding_manifest_v1.json','IonPath_ALIGNN/heads.py','IonPath_ALIGNN/readouts.py',
       'inference_inputs.py','generate_features.py','XGBoost/edge_features.py','XGBoost/learning.py']]
    paths += [ROOT/'results/ml'/n for n in ['checkpoint18_parent_structures.json',
       'checkpoint18_missing_path_input_proposal_manifest.csv','checkpoint18_IDPP_initializer_manifest.csv',
       'checkpoint18_source_cell_vacancy_events.csv','checkpoint18_source_cell_ideal_event_orbits.csv',
       'checkpoint18_source_cell_symmetry_audit.py','checkpoint18_pilot_atom_mapping.csv','checkpoint18_pilot_endpoint_mapping.csv']]
    for seed in SEEDS:
        job=D/'jobs'/f'B_outer2_seed{seed}'
        paths += [job/n for n in ['job_result.json','neural_fit_lineage.json','classical_fit_lineage.csv',
           'classical_training_partitions.json','inner_predictions.csv.gz','model_selection.csv',
           'outer_predictions.csv','endpoint_reversal_checks.csv']]
        for family,files in [('XGBoost',['model.state.json','model.model.json']),('AIGINN',['readout_v1.json','head_v1.pt'])]:
            paths += [model_folder(seed,family)/n for n in files]
    encoder=ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN'
    paths += [encoder/n for n in ['encoder.py','weight_compatibility.json','weights/bulk_mpt_tensor_state.pt']]
    paths += [ROOT/n for n in ['src/transport/checkpoint18_geometry.py',
       'tests/transport/test_checkpoint18_batch_periodic.py','tests/transport/test_checkpoint18_identifiers.py']]
    manifest=pd.read_csv(OUT/'endpoint_manifest.csv')
    for row in manifest.itertuples():paths += [ROOT/row.source_linear_path,ROOT/row.source_IDPP_path]
    attachment=Path('/Users/zhy/.codex/attachments/c798385d-dd84-4338-8f93-d9ccb0f264f8/Pasted text.txt')
    if attachment.exists():paths.append(attachment)
    sources=[]
    for p in sorted(set(paths)):
        assert p.is_file(),p
        sources.append(dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),
          sha256=sha(p),bytes=p.stat().st_size,role='Existing read-only data/model/protocol/code or user brief; no new acquisition'))
    pd.DataFrame(sources).to_csv(OUT/'source_provenance_manifest.csv',index=False)
    pd.DataFrame([
      dict(source='LiTraj original DFT-workflow data',reference='Dembitskiy et al. 2025',URL='https://doi.org/10.1038/s41524-025-01571-z',
          local_evidence='CP21 cached features and target-free endpoint requests; CP22F reference verification',use='Migration-target source cohort; sampled profile-range contract retained'),
      dict(source='Published ALIGNN representation',reference='Choudhary and DeCost 2021',URL='https://doi.org/10.1038/s41524-021-00650-1',
          local_evidence='Original CP20B encoder/weights/compatibility registry; CP21 frozen embeddings',use='Unchanged pretrained bulk encoder; pretraining parent exposure not excluded'),
      dict(source='Cached Materials Project parent and CP18 geometry',reference='Existing repository provenance',URL='https://materialsproject.org/materials/mp-559240',
          local_evidence='CP18 parent/candidate structures and CP22G full-site mapping',use='Unrelaxed single-vacancy proposals; no new MP request or DFT label'),
      dict(source='Existing parent-held-out model fits',reference='Checkpoint 22D',URL='../22D_Model_Generalization/Checkpoint22D_Model_Generalization.ipynb',
          local_evidence='Three B_outer2_seed22041/22042/22043 jobs and exact model hashes',use='Reuse only; original inner selection and held-out grouping preserved'),
      dict(source='Geometric network and physical protocol',reference='Checkpoints 22F–22H',URL='../22F_Provenance_and_Cathode_Qualification/pilot_six_orbit_evidence_index.csv',
          local_evidence='Six-orbit index; CP22G mappings; CP22H conditional QE protocol',use='Acquisition/context only; no rate transfer or physical authorization')
    ]).to_csv(OUT/'reference_registry.csv',index=False)
    versions={name:importlib.metadata.version(name) for name in ['numpy','pandas','scipy','pymatgen','ase','torch','xgboost','psutil','matplotlib','nbformat','nbclient']}
    dump('execution_environment.json',dict(Python=sys.version,executable=sys.executable,packages=versions,
       scope='Existing Mac analysis/inference environment only; no WSL diagnostic or substitute qualification',
       original_encoder_python=str(encoder/'.venv/bin/python'),software_installed=False))
    history=js(OUT/'feature_extraction_execution_history.json') if (OUT/'feature_extraction_execution_history.json').exists() else []
    fe=js(OUT/'feature_extraction_execution.json');inf=js(OUT/'inference_execution.json');dom=js(OUT/'domain_audit_summary.json')
    issues=[
       dict(stage='Preparation audit',issue='Saved XGBoost medians are keyed by feature name, not a positional vector',resolution='Aligned existing medians by frozen feature names; values unchanged'),
       dict(stage='Preparation audit',issue='Float32 mean accumulation differs from saved StandardScaler float64 accumulation',resolution='Independent verification uses float64 accumulation; maximum original difference 4.13e-6; corrected difference zero'),
       dict(stage='Preparation audit',issue='Saved float32 PCA orthogonality residual is about 1.08e-6',resolution='Used appropriate 1e-5 static check without changing PCA weights'),
       dict(stage='Structural domain serialization',issue='NumPy integer counts require explicit JSON integer conversion',resolution='Cast counts to ordinary integers; no scientific values changed'),
       dict(stage='First feature extraction memory monitor',issue='Sandbox denies child-process enumeration; first extraction completed but its memory sample count is zero',resolution='Corrected monitor preserves runner RSS and separately records child resource maximum; repeated eight endpoint encodings, both attempts counted'),
       dict(stage='Figure/report builder',issue='Explicit repository import path needed for periodic geometry helper',resolution='Set root import path inside CP22I only'),
       dict(stage='Figure layout',issue='Initial 3D labels and domain legend overlapped at panel boundaries',resolution='Added explicit 3D margins/common Cartesian scale and a compact legend; final images visually rechecked'),
       dict(stage='Verification dependency order',issue='Initial report-link check preceded creation of the preservation verification report',resolution='Run the actual preservation audit before checking its report link; no placeholder or source changes')]
    dump('execution_issues.json',issues)
    tests=js(OUT/'verification_tests.json') if (OUT/'verification_tests.json').exists() else None
    nb=js(OUT/'notebook_execution.json') if (OUT/'notebook_execution.json').exists() else None
    dump('execution_summary.json',dict(checkpoint='22I',status='CONDITIONAL',git_HEAD=b['git_HEAD'],
       started_UTC=b['started_UTC'],finished_UTC=stamp,actual_elapsed_seconds=(datetime.fromisoformat(stamp)-datetime.fromisoformat(b['started_UTC'])).total_seconds(),
       elapsed_scope='Actual source audit, preparation, domain diagnostics, inference, reports and verification; not physical compute or allocation hours',
       existing_training_records=1325,existing_training_groups=661,candidate_paths=4,usable_candidate_paths=4,
       primary_prospective_predictions=inf['prospective_scalar_predictions'],saved_OOF_replay_predictions=inf['OOF_replay_predictions'],
       encoder_endpoint_forward_passes_all_attempts=sum(x['encoder_structures'] for x in history+[fe]),
       encoder_extraction_attempts=len(history)+1,additional_encoder_pass_reason='Repeat after memory-monitor permission failure; not independent data or training',
       penultimate_diagnostic_forward_records=dom['AIGINN_penultimate_forward_records'],penultimate_scalar_outputs_computed=0,
       failed_prospective_predictions=inf['failed_predictions'],negative_prospective_predictions=inf['negative_predictions'],
       feature_extraction_failures=js(OUT/'feature_extraction_failures.json'),
       peak_encoder_child_RSS_bytes=fe['maximum_individual_child_RSS_bytes'],
       sampled_feature_runner_RSS_bytes=fe['peak_observed_process_tree_RSS_bytes'],
       peak_domain_runner_RSS_bytes=dom['peak_self_RSS_bytes'],sampled_inference_runner_RSS_bytes=inf['peak_observed_process_tree_RSS_bytes'],
       memory_scope='Observed process RSS/resource maxima only. Sandbox prevents child-tree enumeration; stages and shared pages are not summed into total memory. First attempt memory was unavailable.',
       domain_resampling_rows=dom['group_resampling_diagnostic_rows'],model_fits=0,backbone_updates=0,
       hyperparameter_searches=0,downloaded_datasets=0,packages_installed=0,physical_calculations=0,
       QE_SCF_relaxation_NEB_phonon_MD_KMC_jobs=0,commits=0,pushes=0,all_data_models_used=False,
       WSL_environment_verification='Still pending from CP22H; not needed for this Mac inference task',
       physical_execution_authorized=False,notebook_executed=bool(nb and nb['executed']),
       verification_checks=tests['test_count'] if tests else None,verification_passed=tests['passed'] if tests else None,
       existing_tests=tests['existing_tests'] if tests else None,
       incomplete=['Independent candidate endpoint relaxations and stable-basin/magnetic/polaron proof',
        'Calibrated prospective errors or uncertainty; only two known paths in one parent',
        'Actual WSL/QE build/hardware qualification and bounded physical-protocol approval',
        'Directional NEB, compatible spectra/prefactors, detailed balance and complete kinetic network',
        'Matched particle/electrode microstructure, stability, synthesis and transport validation'],
       stop='Review before any physical calculation; no automatic next checkpoint'))
    artifacts=[]
    for p in sorted(OUT.rglob('*')):
        if not p.is_file() or p.name=='artifact_provenance_manifest.csv' or any(part in ['runtime','__pycache__','.ipynb_checkpoints'] for part in p.relative_to(OUT).parts):continue
        artifacts.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,role='CP22I review artifact'))
    pd.DataFrame(artifacts).to_csv(OUT/'artifact_provenance_manifest.csv',index=False)
    print(json.dumps(dict(source_inputs=len(sources),artifacts=len(artifacts),model_fits=0,
        elapsed_minutes=round((datetime.fromisoformat(stamp)-datetime.fromisoformat(b['started_UTC'])).total_seconds()/60,1))))
if __name__=='__main__':main()
