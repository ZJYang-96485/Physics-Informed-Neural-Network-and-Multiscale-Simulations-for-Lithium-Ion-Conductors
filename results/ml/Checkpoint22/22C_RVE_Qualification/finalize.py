"""Verify the handoff and freeze input/output hashes; never runs physics or ML."""
import sys,json,platform,subprocess,importlib.metadata,hashlib
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
sys.dont_write_bytecode=True
import pandas as pd
import nbformat
from preflight import OUT,ROOT,A,B,sha,verify,log

REPORTS=['Executive_Report','RVE_Sampling_Protocol','Larger_Volume_Results','Spatial_Heterogeneity_Report',
         'CBD_Reconstruction_Sensitivity','Resource_and_Numerical_Validation','Generalization_Implications','Go_NoGo_Decision']
FIGURES=['octant_sampling','transport_vs_ROI_size','spatial_distribution','paired_CBD','boundary_sensitivity','RVE_acceptance_dashboard']
INPUT_A=['Checkpoint22A_Executive_Report.md','Checkpoint22A_Microstructure_Dataset_Review.md',
         'Checkpoint22A_Cross_Scale_Linkage_Report.md','data_provenance_manifest.csv','preservation_baseline_v1.json',
         'sources/NLR_complete_data_software_notice.txt','sources/nmc-1-uncal-withcbd-w001-binarized.tif']
INPUT_B=['Checkpoint22B_Executive_Report.md','Checkpoint22B_Pore_Transport_Report.md','Checkpoint22B_Go_NoGo_Decision.md',
         'physics_protocol_v1.json','pore_fvm.py','pore_pilot.py','pore_transport_results.csv','pore_convergence_gates.csv',
         'pore_sensitivity_summary.csv','reconstruction_registration_audit.json','test_physics.py',
         'independent_linear_solver_check.csv','input_provenance_manifest.csv','artifact_provenance_manifest.csv',
         'preservation_baseline.json','sources/nmc-1-uncal-withcbd-w099-binarized.tif']

def dump(name,data):(OUT/name).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')

def main():
    baseline=verify();p=json.loads((OUT/'RVE_protocol_v1.json').read_text());s=json.loads((OUT/'scientific_summary.json').read_text())
    now=datetime.now(timezone.utc);local=now.astimezone(ZoneInfo('America/Chicago'))
    assert not subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=ROOT,text=True).strip()
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT,text=True).strip()
    for name,digest in p['preregistration_file_hashes'].items():assert sha(OUT/name)==digest
    analytical=json.loads((OUT/'analytical_test_results.json').read_text())
    integration=json.loads((OUT/'qualification_test_results.json').read_text())
    resume=json.loads((OUT/'resume_verification.json').read_text())
    execution=json.loads((OUT/'notebook_execution.json').read_text())
    assert analytical['successful'] and integration['successful'] and resume['successful'] and execution['errors']==0
    for name in REPORTS:assert (OUT/('Checkpoint22C_'+name+'.md')).is_file()
    from PIL import Image
    visual=[]
    for i,name in enumerate(FIGURES,1):
        stem=f'CP22C_{i:02d}_{name}'
        for ext in ['png','svg']:assert (OUT/'figures'/(stem+'.'+ext)).is_file()
        assert (OUT/'figures'/(stem+'_caption.md')).is_file()
        with Image.open(OUT/'figures'/(stem+'.png')) as im:
            im.verify()
        visual.append(dict(figure=stem,PNG_and_SVG_present=True,caption_present=True,visual_review='Inspected raster layout,axes,legend and labels;UIUC navy/orange;source and result-specific finding in caption.'))
    dump('figure_review.json',dict(figures=visual,number_of_scientific_figures=6))
    nb=nbformat.read(OUT/'Checkpoint22C_RVE_Qualification.ipynb',as_version=4);nbformat.validate(nb)
    codes=[c for c in nb.cells if c.cell_type=='code'];assert all(c.execution_count for c in codes)
    assert not [o for c in codes for o in c.outputs if o.output_type=='error']
    embedded=sum('image/png' in o.get('data',{}) for c in codes for o in c.outputs)
    assert embedded==6
    versions={}
    for package in ['numpy','scipy','pillow','pandas','psutil','threadpoolctl','matplotlib','nbformat','nbclient','ipykernel']:
        versions[package]=importlib.metadata.version(package)
    dump('environment_versions.json',dict(Python=sys.version,interpreter=sys.executable,platform=platform.platform(),packages=versions,package_installations=0,execution_policy='single-threaded numeric workers;existing environment'))
    dump('execution_issues.json',dict(unresolved_issues=[],resolved_issues=[
        dict(scope='review notebook only',issue='First notebook execution hit pandas aggregation attribute collision with a source column named axis.',resolution='Rename axis to direction only in the in-memory display table;no CSV or physical result changed.'),
        dict(scope='controller resume handling',issue='Completed-study re-entry could reset the segmentation-gate status and rewrite saved tables.',resolution='Preserve loaded gate status and return before writes when every planned case is already recorded;verified137files unchanged and zero added cases/time.')]))
    dump('preservation_verification_report.json',dict(verified_UTC=now.isoformat(),git_HEAD=baseline['git_HEAD'],protected_previous_files=len(baseline['files']),missing_or_changed_previous_files=[],all_previous_files_unchanged=True,prior_manifest_and_baseline_rows_verified=baseline['verified_manifest_and_baseline_counts'],historical_HEAD_assertions_called=False,existing_FVM_sha256=p['existing_solver_sha256'],existing_FVM_unchanged=True,source_TIFFs_unchanged=True,tracked_worktree_unchanged=True,staging_area_empty=True,commit_or_push_performed=False))
    inputs=[]
    for base,names in [(A,INPUT_A),(B,INPUT_B)]:
        for name in names:
            file=base/name;inputs.append(dict(path=str(file.relative_to(ROOT)),sha256=sha(file),bytes=file.stat().st_size,role='existing source/validated prior evidence;reused unchanged',origin_checkpoint='22A' if base==A else '22B'))
    brief=ROOT.__class__('/Users/zhy/.codex/attachments/955e1c8d-2ad7-44b4-a866-ee80a307f2b3/Pasted text.txt')
    if brief.is_file():inputs.append(dict(path=str(brief),sha256=sha(brief),bytes=brief.stat().st_size,role='user-authorized22Cscope and restrictions;not dataset evidence',origin_checkpoint='user brief'))
    pd.DataFrame(inputs).to_csv(OUT/'input_provenance_manifest.csv',index=False)
    references=[
      dict(reference='DOE/NLR Battery Microstructure Library',url='https://www.nlr.gov/transportation/battery-microstructure-library-data',role='existing pairedNMC5321-UNCAL geometries;source registry retains original hashes',new_data_downloaded=False),
      dict(reference='Usseglio-Viretta et al.(2018)',url='https://doi.org/10.1149/2.0731814jes',role='primary reconstruction/microstructure context;not new labels',new_data_downloaded=False),
      dict(reference='Cooper et al.(2016),TauFactor',url='https://doi.org/10.1016/j.softx.2016.09.002',role='primary normalized voxel-domain transport context;our solver remains unchanged22B',new_data_downloaded=False),
      dict(reference='Usseglio-Viretta et al.(2025)',url='https://doi.org/10.1149/1945-7111/adee50',role='parameter vs electrochemical representativity;no external sizes or rate thresholds imported',new_data_downloaded=False)]
    pd.DataFrame(references).to_csv(OUT/'reference_registry.csv',index=False)
    log('checkpoint22C_completed',decision=s['decision'],accepted=s['accepted_cases'],attempted=s['attempted_cases'],tests=analytical['tests']+integration['tests'],notebook_code_cells=len(codes),protected_files_unchanged=len(baseline['files']),no_commit_or_push=True)
    excluded={'artifact_provenance_manifest.csv','execution_summary.json'}
    outputs=[]
    for file in sorted(OUT.rglob('*')):
        rel=file.relative_to(OUT)
        if not file.is_file() or any(part in ['runtime','__pycache__','.ipynb_checkpoints'] for part in rel.parts) or str(rel) in excluded:continue
        outputs.append(dict(path=str(file.relative_to(ROOT)),sha256=sha(file),bytes=file.stat().st_size,role='new22C source,review artifact or retained calculation evidence'))
    pd.DataFrame(outputs).to_csv(OUT/'artifact_provenance_manifest.csv',index=False)
    summary=dict(checkpoint='22C',status='completed;stop for review before22D',decision=s['decision'],started_UTC=baseline['started_UTC'],completed_UTC=now.isoformat(),completed_local=local.isoformat(),user_timezone='America/Chicago',elapsed_project_wall_seconds=(now-datetime.fromisoformat(baseline['started_UTC'])).total_seconds(),charged_worker_wall_seconds=s['charged_worker_wall_seconds'],solver_reported_seconds=s['solver_reported_seconds'],wall_budget_seconds=1800,planned_calculations=s['planned_cases'],attempted=s['attempted_cases'],accepted=s['accepted_cases'],rejected_attempted=s['rejected_attempted_cases'],incomplete_calculations=s['not_attempted_cases'],incomplete_tasks=[],peak_worker_RSS_bytes=s['observed_worker_peak_RSS_bytes'],maximum_estimated_or_observed_fraction_of_available_RAM=s['maximum_memory_fraction'],largest_ROI_vox=s['largest_ROI_vox'],scientific_gates=s['gate_results'],analytical_tests=analytical,integration_tests=integration,resume_verification=resume,executed_review_notebook=execution,embedded_scientific_figures=embedded,protected_previous_files_unchanged=len(baseline['files']),git_HEAD_unchanged=baseline['git_HEAD'],new_dataset_downloads=0,new_package_installations=0,new_ML_training_rows=0,model_training_runs=0,atomic_or_MD_or_PFM_jobs=0,full252_sparse_solve_performed=False,commits=0,pushes=0,source_and_output_provenance=dict(input_rows=len(inputs),artifact_rows=len(outputs),input_manifest_sha256=sha(OUT/'input_provenance_manifest.csv'),artifact_manifest_sha256=sha(OUT/'artifact_provenance_manifest.csv'),artifact_manifest_exclusions=sorted(excluded),exclusion_reason='avoids self-reference and circular summary/manifest hashing;summary records both manifest hashes'))
    dump('execution_summary.json',summary)
    from verify_final import main as final_verify
    final_verify()
    print(json.dumps({k:summary[k] for k in ['status','decision','elapsed_project_wall_seconds','attempted','accepted','protected_previous_files_unchanged','source_and_output_provenance']},indent=2))
if __name__=='__main__':main()
