"""Record source/artifact hashes, actual timing and preservation; no science jobs."""
import platform,importlib.metadata
from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
from common import *
environment()

def work():
    state=js(OUT/'stage_state.json');b=baseline()
    sources={Path(p) for r in state.values() for p in r['input_hashes'] if not Path(p).is_relative_to(OUT)}
    sources.add(Path('/Users/zhy/.codex/attachments/68b8b093-9b02-426e-a9a2-b83cfd4cd14d/Pasted text.txt'))
    rows=[]
    for p in sorted(sources):
        inside=p.is_relative_to(ROOT)
        rows.append(dict(path=str(p.relative_to(ROOT)) if inside else str(p),sha256=sha(p),bytes=p.stat().st_size,
            source_kind='historical local research artifact' if inside else 'user checkpoint instruction',
            source_modified=False,new_dataset_payload_download=False))
    pd.DataFrame(rows).to_csv(OUT/'source_provenance_manifest.csv',index=False)
    refs=pd.read_csv(OUT/'literature_evidence_database.csv');public=[]
    metadata={js(p)['doi_registered'].lower():p for p in (OUT/'literature/metadata').glob('*.json')}
    for r in refs.itertuples():
        p=metadata[r.doi.lower()]
        public.append(dict(reference_id=r.reference_id,doi=r.doi,metadata_URL=r.metadata_source_url,
            primary_URL=r.primary_url,metadata_file=str(p.relative_to(OUT)),sha256=sha(p),
            access_limit=r.source_limit,metadata_verification_does_not_mean_fulltext_access=True))
    pd.DataFrame(public).to_csv(OUT/'public_source_provenance.csv',index=False)
    versions={}
    for package in ['numpy','pandas','scipy','pymatgen','ase','matplotlib','torch','xgboost','scikit-learn','nbformat','nbclient','jupyter-client','ipykernel']:
        try:versions[package]=importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:versions[package]=None
    dump('development_environment.json',dict(checked_UTC=now(),development_platform=platform.system(),
        architecture=platform.machine(),python=sys.version,executable=sys.executable,existing_package_versions=versions,
        software_installed=False,WSL_or_Windows_probe=False,QE_probe_or_execution=False,
        encoder_environment='Existing CP20B IonPath_ALIGNN/.venv; exact executable and helper in encoder runtime registry',
        kernel_permission_scope='Local Jupyter IPC for review tables/figures only'))
    failures=[dict(stage=name,**attempt) for name,r in state.items() for attempt in r.get('attempt_history',[]) if attempt.get('status')=='incomplete']
    dump('execution_issues.json',dict(stage_failed_attempts=failures,
        recovery='Explicit missing-value handling, actual MP column names and compiled Python regex replace invalid assumptions; successful outputs are separately hashed.',
        Crossref_initial_batch=dict(verified=14,HTTP429=52,recovery='Cached sequential requests with pacing and Retry-After; final 66/66 verified.'),
        publisher_access=dict(attempts=5,HTTP403=5,bypassed=False,original_new_atomic_files_recovered=0),
        artifact_layout='B outer fold zero uses B_outer0/models_seed*. All sixty frozen outer bundles verified, no model substituted.',
        inference_failed_calls=js(OUT/'inference_execution.json')['failed_calls']))
    protection=preserve();stop=datetime.fromisoformat(now());start=datetime.fromisoformat(b['started_UTC'])
    verification=js(OUT/'verification_tests.json') if (OUT/'verification_tests.json').exists() else {'status':'pending'}
    attempts=sum(r['actual_seconds']+sum(x.get('actual_seconds') or 0 for x in r.get('attempt_history',[])) for r in state.values())
    dump('execution_summary.json',dict(started_UTC=start.isoformat(),recorded_through_UTC=stop.isoformat(),
        started_America_Chicago=start.astimezone(ZoneInfo('America/Chicago')).isoformat(),
        recorded_through_America_Chicago=stop.astimezone(ZoneInfo('America/Chicago')).isoformat(),
        actual_elapsed_wall_seconds=(stop-start).total_seconds(),
        timing_scope='Measured baseline-to-record wall time includes source research, authoring, execution, QA and interruptions. Initial brief/source reading before the baseline is excluded. Not CPU time or a claimed overnight run.',
        stage_latest_success_seconds={n:r['actual_seconds'] for n,r in state.items()},
        recorded_stage_attempt_seconds=attempts,
        stage_timing_limit='Attempt sum includes re-executions, not manual research, metadata retrieval or all orchestration. Literature table-export time is not literature research time.',
        DOI_metadata_retrieval=js(OUT/'literature_metadata_fetch.json'),literature_export_is_total_research_time=False,
        completed_stages=[n for n,r in state.items() if r['status']=='complete'],verification=verification,
        protected_historical_files=protection['protected_files'],historical_files_changed=len(protection['changed_prior_files']),
        git_HEAD_unchanged=protection['HEAD_unchanged'],portfolio=js(OUT/'selection_decision.json'),
        actual_frozen_scalar_predictions=143,actual_endpoint_structures_encoded=28,
        selected_systems_predicted=7,reserve_controls_predicted=1,new_GP_inference=0,
        independently_matched_external_DFT_paths=0,model_fits=0,optimizer_steps=0,physical_calculations=0,
        public_metadata_records_downloaded=66,new_dataset_or_model_payload_downloads=0,
        installations=0,WSL_or_remote_operations=0,git_commits=0,git_pushes=0,
        RVE_NO_GO_preserved=True,new_training_or_physical_execution_authorized=False,
        final_status='Review-ready discovery and frozen screening, subject to documented source/access/domain limitations; no validated cross-material effective-transport optimum.'))
    stages={n:name for name,r in state.items() for n in r.get('output_hashes',{})}
    artifacts=[]
    for p in sorted(OUT.rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(OUT)
        if any(part in ['runtime','__pycache__','.ipynb_checkpoints'] for part in rel.parts):continue
        if p.name=='artifact_provenance_manifest.csv' or p.suffix=='.tmp':continue
        artifacts.append(dict(path=str(p.relative_to(ROOT)),checkpoint_relative_path=str(rel),sha256=sha(p),bytes=p.stat().st_size,
            producing_stage=stages.get(str(rel),'support/provenance/verification'),historical_artifact_overwritten=False))
    pd.DataFrame(artifacts).to_csv(OUT/'artifact_provenance_manifest.csv',index=False)
    print(json.dumps(dict(status='finalized',artifacts=len(artifacts),sources=len(sources),
        actual_elapsed_minutes=round((stop-start).total_seconds()/60,2),protected_files=protection['protected_files'],verification=verification.get('status'))))

if __name__=='__main__':work()
