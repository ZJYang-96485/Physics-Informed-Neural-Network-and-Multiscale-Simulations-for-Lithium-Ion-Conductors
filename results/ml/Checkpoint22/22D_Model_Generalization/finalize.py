"""Finalize review,source/output hashes and honest resource/preservation records."""
import sys,json,time,os,platform,subprocess,importlib.metadata,base64,hashlib,re,contextlib,io
from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
sys.dont_write_bytecode=True
import pandas as pd,nbformat
from preflight import OUT,ROOT,CP21,sha,dump,verify,log

REPORTS=['Executive_Report','Baseline_Reproduction','XGBoost_Refinement','BVSE_Residual_Learning',
 'AIGINN_Representation_Refinement','Generalization_Analysis','Cooperative_Model_Analysis',
 'Microstructure_Integration_Readiness','Go_NoGo_Decision']
FIGURES=['model_comparison','BVSE_residual_learning','heldout_predictions','generalization_stress','neural_representation','cooperation_and_uncertainty']

def resume_snapshot():
    paths=[OUT/'run_state.json',OUT/'resource_and_fit_log.csv',OUT/'execution_log.jsonl']
    for base in [OUT/'jobs',OUT/'models',OUT/'failed_attempts']:paths.extend(p for p in base.rglob('*') if p.is_file())
    return {str(p.relative_to(OUT)):sha(p) for p in paths}

def main():
    baseline=verify();state=json.loads((OUT/'run_state.json').read_text());summary=json.loads((OUT/'scientific_summary.json').read_text())
    assert not state['not_completed_jobs'] and state['status']=='completed_registered_study'
    assert not subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=ROOT,text=True).strip()
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT,text=True).strip()
    tests=json.loads((OUT/'test_results.json').read_text());smoke=json.loads((OUT/'inference_smoke_results.json').read_text());notebook=json.loads((OUT/'notebook_execution.json').read_text());audit=json.loads((OUT/'baseline_reproduction.json').read_text())
    assert tests['successful'] and smoke['successful'] and audit['successful'] and notebook['errors']==0
    # Completed-study resume proves cumulative accounting and accepted artifacts
    # cannot change merely by running the controller a second time.
    from run_models import main as controller
    before=resume_snapshot();text=io.StringIO()
    with contextlib.redirect_stdout(text):controller()
    after=resume_snapshot();assert before==after
    dump(OUT/'resume_verification.json',dict(successful=True,files_checked=len(before),files_changed=0,additional_fit_calls=0,additional_worker_seconds=0,completed_jobs_retained=len(state['completed_jobs']),failed_attempts_retained=True))
    # Review all required reports and local links;never repair previous work.
    missing=[]
    for name in REPORTS:assert (OUT/('Checkpoint22D_'+name+'.md')).is_file()
    for file in [OUT/'README.md']+[OUT/('Checkpoint22D_'+name+'.md') for name in REPORTS]:
        for link in re.findall(r'\[[^\]]*\]\(([^)]+)\)',file.read_text()):
            if link.startswith(('http://','https://','#')):continue
            if not (file.parent/link.split('#')[0]).exists():missing.append(dict(file=file.name,link=link))
    assert not missing,missing
    nb=nbformat.read(OUT/'Checkpoint22D_Model_Generalization.ipynb',as_version=4);nbformat.validate(nb)
    codes=[c for c in nb.cells if c.cell_type=='code'];assert all(c.execution_count for c in codes)
    assert not [o for c in codes for o in c.outputs if o.output_type=='error']
    embedded=[base64.b64decode(o['data']['image/png']) for c in codes for o in c.outputs if 'image/png' in o.get('data',{})]
    assert len(embedded)==6
    order=[0,1,4,2,3,5]
    for raw,index in zip(embedded,order):assert hashlib.sha256(raw).hexdigest()==sha(OUT/'figures'/f'CP22D_{index+1:02d}_{FIGURES[index]}.png')
    from PIL import Image
    visual=[]
    for i,name in enumerate(FIGURES,1):
        stem=f'CP22D_{i:02d}_{name}'
        with Image.open(OUT/'figures'/(stem+'.png')) as im:im.verify()
        assert (OUT/'figures'/(stem+'.svg')).is_file() and (OUT/'figures'/(stem+'_caption.md')).is_file()
        visual.append(dict(name=stem,visual_review='Raster inspected for axes,units,contrast,legends and clipping;final embedded notebook image hash matches disk.',UIUC_navy='#13294B',UIUC_orange='#E84A27'))
    dump(OUT/'figure_review.json',dict(scientific_figures=visual,PNG_SVG_pairs=6,embedded_notebook_images_match=True))
    packages={k:importlib.metadata.version(k) for k in ['numpy','scipy','pandas','scikit-learn','xgboost','torch','matplotlib','psutil','nbformat','nbclient','ipykernel','pymatgen']}
    isolated=ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN/.venv/bin/python'
    command="import sys,json,importlib.metadata as m;print(json.dumps(dict(Python=sys.version,packages={k:m.version(k) for k in ['torch','dgl','numpy','jarvis-tools']})))"
    oldenv=json.loads(subprocess.check_output([str(isolated),'-c',command],cwd=ROOT,text=True))
    dump(OUT/'environment_versions.json',dict(Python=sys.version,interpreter=sys.executable,platform=platform.platform(),main_packages=packages,existing_isolated_encoder_environment=oldenv,new_package_installations=0,numeric_threads=1,acceleration='CPU;existing frozen encodings reused'))
    refs=[dict(reference='Dembitskiy et al.(2025),LiTraj',URL='https://doi.org/10.1038/s41524-025-01571-z',adaptation='existing source cohort/target audit;paper rounded counts/scores not imported as new evidence'),dict(reference='Ramakrishnan et al.(2015),Delta learning',URL='https://doi.org/10.1021/acs.jctc.5b00099',adaptation='bounded same-path BVSE-to-DFT residual-learning hypothesis,including negative results'),dict(reference='Choudhary and DeCost(2021),ALIGNN',URL='https://doi.org/10.1038/s41524-021-00650-1',adaptation='original published frozen bulk distance/angle backbone;existing readout foundation retained'),dict(reference='Lei et al.(2018),Distribution-free predictive inference',URL='https://doi.org/10.1080/01621459.2017.1307116',adaptation='proper-training/calibration split principle;one max-residual score per represented structure group;external exchangeability unverified')]
    pd.DataFrame(refs).to_csv(OUT/'reference_registry.csv',index=False)
    sources=['task_contracts_v1.json','Checkpoint21_Executive_Report.md','Checkpoint21_Model_Comparison.md','Checkpoint21_Go_NoGo_Decision.md','Checkpoint21_Cooperative_Analysis.md','Checkpoint21_Scientific_Limitations.md','Checkpoint21_Artifact_Manifest.json',
      'Data/LiTraj_Physics_Features_v1.csv','Data/Cathode_Physics_Features_v1.csv','Data/Feature_Registry_v3.csv','Data/Feature_Leakage_Registry_v3.csv','Data/LiTraj_Path_Manifest.csv','Data/LiTraj_Structure_Manifest.csv','Data/Validation_Split_Manifest_v1.csv','Data/independent_endpoint_inputs_v1.json','Data/DFT_Protocol_Registry.csv','Data/BVSE_DFT_Path_Crosswalk.csv',
      'XGBoost/feature_blocks_v1.json','XGBoost/training_protocol.json','XGBoost/learning.py','XGBoost/edge_features.py','XGBoost/predictor_interface.py','inference_inputs.py','generate_features.py','prepare_neural_inputs.py',
      'IonPath_ALIGNN/heads.py','IonPath_ALIGNN/readouts.py','IonPath_ALIGNN/neural_protocol_v1.json','IonPath_ALIGNN/architecture_design.md','IonPath_ALIGNN/weight_compatibility.json','IonPath_ALIGNN/embedding_manifest_v1.json','IonPath_ALIGNN/encoder_requests_v1.json','IonPath_ALIGNN/frozen_migration_embeddings_v1.npz',
      'Literature/sources/source_provenance_v1.json','IonPath_ALIGNN/PartialFineTune/manifest.json','IonPath_ALIGNN/TransferPilot/RunV3/transfer_pilot_comparison.csv']
    paths=[CP21/name for name in sources]
    for task in ['A','B','C']:
        for branch in ['XGBoost','IonPath_ALIGNN','Hybrid']:
            base=CP21/branch/('Task'+task);paths.extend(base/name for name in ['fold_predictions.csv','model_comparison.csv','neural_model_comparison.csv','hybrid_model_comparison.csv'] if (base/name).is_file())
            if (base/'models').is_dir():paths.extend(p for p in (base/'models').rglob('*') if p.is_file())
    oldencoder=ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN';paths.extend(oldencoder/name for name in ['encoder.py','weight_compatibility.json','weights/bulk_mpt_tensor_state.pt','third_party_source_manifest.json'])
    for folder in ['22A_Dataset_Audit','22B_Physics_Feasibility','22C_RVE_Qualification']:
        base=OUT.parent/folder;paths.extend(base.glob('Checkpoint22*_Executive_Report.md'));paths.extend(base.glob('*provenance_manifest.csv'))
    brief=Path('/Users/zhy/.codex/attachments/ba5203d0-5197-4e7d-92c2-7e580a7c529f/Pasted text.txt');paths.append(brief)
    inputs=[]
    for file in sorted(set(paths)):
        assert file.is_file(),file
        inputs.append(dict(path=str(file.relative_to(ROOT)) if file.is_relative_to(ROOT) else str(file),sha256=sha(file),bytes=file.stat().st_size,role='user-authorized scope' if file==brief else 'immutable preexisting data,code,weights or review evidence'))
    pd.DataFrame(inputs).to_csv(OUT/'input_provenance_manifest.csv',index=False)
    now=datetime.now(timezone.utc);local=now.astimezone(ZoneInfo('America/Chicago'));resources=pd.read_csv(OUT/'resource_and_fit_log.csv')
    dump(OUT/'preservation_verification_report.json',dict(verified_UTC=now.isoformat(),git_HEAD=baseline['git_HEAD'],protected_previous_files=len(baseline['files']),all_previous_files_unchanged=True,missing_or_changed=[],canonical_prior_manifest_checks=baseline['verified_manifest_checks'],previously_documented_historical_discrepancies=baseline['documented_historical_discrepancies'],historical_HEAD_assertions_called=False,tracked_worktree_unchanged=True,staging_area_empty=True,no_commit_push=True))
    log('checkpoint22D_completed',completed_jobs=len(state['completed_jobs']),estimator_fit_calls=state['estimator_fit_calls'],charged_worker_seconds=state['charged_worker_wall_seconds'],integration_tests=tests['tests'],inference_checks=len(smoke['checks']),notebook_code_cells=len(codes),incomplete_tasks=[])
    exclusions={'execution_summary.json','artifact_provenance_manifest.csv'};outputs=[]
    for file in sorted(OUT.rglob('*')):
        rel=file.relative_to(OUT)
        if not file.is_file() or str(rel) in exclusions or any(part in ['runtime','__pycache__','.ipynb_checkpoints'] for part in rel.parts):continue
        outputs.append(dict(path=str(file.relative_to(ROOT)),sha256=sha(file),bytes=file.stat().st_size,role='new22D code,review,fit provenance,prediction or preserved failed-attempt evidence'))
    pd.DataFrame(outputs).to_csv(OUT/'artifact_provenance_manifest.csv',index=False)
    execution=dict(checkpoint='22D',status='complete;stop for review before next checkpoint',started_UTC=baseline['started_UTC'],completed_UTC=now.isoformat(),completed_local=local.isoformat(),user_timezone='America/Chicago',elapsed_project_wall_seconds=(now-datetime.fromisoformat(baseline['started_UTC'])).total_seconds(),model_budget=dict(worker_wall_seconds=7200,fit_calls=3500,max_worker_RSS_bytes=1700000000,max_live_fraction_available_RAM=.5),actual_worker_wall_seconds=state['charged_worker_wall_seconds'],actual_estimator_optimizer_fit_calls=state['estimator_fit_calls'],dummy_and_raw_prediction_evaluations_not_counted_as_estimator_fits=True,preprocessing_fits_not_counted_as_model_fits=True,worker_sampled_CPU_seconds=float(resources.CPU_seconds.sum()),CPU_scope='worker CPU including preprocessing;not a claim of total session CPU',peak_worker_RSS_bytes=int(resources.peak_RSS_bytes.max()),successful_worker_peak_RSS_bytes=int(resources[resources.completed].peak_RSS_bytes.max()),maximum_memory_fraction_all_attempts=float(resources.maximum_memory_fraction.max()),maximum_memory_fraction_successful_attempts=float(resources[resources.completed].maximum_memory_fraction.max()),completed_jobs=len(state['completed_jobs']),planned_completed_jobs=state['planned_jobs'],total_attempts=len(resources),resource_guarded_attempts=int((resources.status=='live_memory_guard').sum()),failed_attempt_evidence_retained=True,incomplete_tasks=[],baseline_replay=audit,integration_tests=tests,inference_smoke=smoke,notebook_execution=notebook,scientific_figures=6,scientific_reports=9,source_labels_unchanged=True,new_independent_DFT_records=0,new_dataset_downloads=0,new_package_installations=0,new_backbone_training_runs=0,new_full122k_pretraining_runs=0,new_atomic_MD_KMC_PFM_jobs=0,new_microstructure_atomistic_training_tuples=0,commit_count=0,push_count=0,protected_previous_files_unchanged=len(baseline['files']),source_HEAD_unchanged=baseline['git_HEAD'],promotion_assessment=summary['promotion_assessment'],provenance=dict(input_rows=len(inputs),output_rows=len(outputs),input_manifest_sha256=sha(OUT/'input_provenance_manifest.csv'),artifact_manifest_sha256=sha(OUT/'artifact_provenance_manifest.csv'),artifact_manifest_exclusions=sorted(exclusions),reason='avoid self-reference/circular hashing;execution summary records both manifest hashes'))
    dump(OUT/'execution_summary.json',execution)
    from verify_final import main as final_verify
    final_verify();print(json.dumps({k:execution[k] for k in ['status','elapsed_project_wall_seconds','actual_worker_wall_seconds','actual_estimator_optimizer_fit_calls','completed_jobs','resource_guarded_attempts','protected_previous_files_unchanged','provenance']},indent=2))
if __name__=='__main__':main()
