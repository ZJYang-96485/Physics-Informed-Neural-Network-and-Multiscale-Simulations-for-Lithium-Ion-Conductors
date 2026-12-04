"""Record actual elapsed time and source/artifact hashes; no scientific jobs."""
import platform,importlib.metadata
from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
from common import *
environment()

def work():
    state=js(OUT/'stage_state.json');b=baseline()
    sources={Path(p) for r in state.values() for p in r['input_hashes'] if not Path(p).is_relative_to(OUT)}
    brief=Path('/Users/zhy/.codex/attachments/cd32be7f-4943-44cb-8217-8fcaddf2779d/Pasted text.txt')
    # The original brief is hashed only: no duplication of personal attachments.
    if brief.exists():sources.add(brief)
    rows=[]
    for p in sorted(sources):
        inside=p.is_relative_to(ROOT)
        rows.append(dict(path=str(p.relative_to(ROOT)) if inside else str(p),sha256=sha(p),bytes=p.stat().st_size,
            source_kind='local historical research artifact' if inside else 'user checkpoint instruction',
            source_modified=False,new_dataset_download=False))
    pd.DataFrame(rows).to_csv(OUT/'source_provenance_manifest.csv',index=False)
    versions={}
    for package in ['numpy','pandas','scipy','pymatgen','spglib','ase','matplotlib','nbformat','nbclient','jupyter-client','ipykernel']:
        try:versions[package]=importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:versions[package]=None
    dump('development_environment.json',dict(checked_UTC=now(),development_platform=platform.system(),
        architecture=platform.machine(),python=sys.version,executable=sys.executable,existing_package_versions=versions,
        software_installed=False,WSL_or_Windows_probe=False,QE_probe_or_execution=False,
        kernel_permission_scope='local Jupyter IPC for review tables and figures only'))
    protection=preserve()
    stop=datetime.fromisoformat(now());start=datetime.fromisoformat(b['started_UTC'])
    verification=js(OUT/'verification_tests.json') if (OUT/'verification_tests.json').exists() else {'status':'pending'}
    dump('execution_summary.json',dict(started_UTC=start.isoformat(),recorded_through_UTC=stop.isoformat(),
        started_America_Chicago=start.astimezone(ZoneInfo('America/Chicago')).isoformat(),
        recorded_through_America_Chicago=stop.astimezone(ZoneInfo('America/Chicago')).isoformat(),
        actual_elapsed_wall_seconds=(stop-start).total_seconds(),
        timing_scope='Actual baseline-to-record time includes source research, authoring, execution, QA and interruptions; not CPU time or a claimed overnight run.',
        static_stage_latest_completed_seconds={name:r['actual_seconds'] for name,r in state.items()},
        static_stage_timing_limit='Latest successful attempt per stage only; manual literature reading is not timed separately. Earlier incomplete attempts are documented in execution_issues.json and included in elapsed wall time.',
        source_investigation='Completed DOI/primary-source investigation and offline curation, with access limitations in the registry.',
        literature_export_duration_is_research_duration=False,
        completed_stages=[n for n,r in state.items() if r['status']=='complete'],
        verification=verification,protected_historical_files=protection['protected_files'],
        historical_files_changed=len(protection['changed_prior_files']),git_HEAD_unchanged=protection['HEAD_unchanged'],
        selected_systems=['Li2MnSiO4','LiFePO4','LiCoO2','olivine NaFePO4','Na3V2(PO4)3'],
        selected_NVP_role='literature/MP acquisition member; zero local DFT paths',
        critical_source_issue='NAMP source endpoints have nearly coincident P atoms and inconsistent named-host stoichiometry; no guessed correction or historical modification.',
        model_fits=0,model_inference=0,physical_calculations=0,new_dataset_payload_downloads=0,
        installations=0,WSL_or_remote_operations=0,git_commits=0,git_pushes=0,
        RVE_NO_GO_preserved=True,scope_or_physical_execution_authorized=False,
        final_status='Review-ready comparative audit; no cross-chemistry effective-transport predictor established.'))
    stages={n:name for name,r in state.items() for n in r.get('output_hashes',{})}
    artifacts=[]
    for p in sorted(OUT.rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(OUT)
        if any(part in ['runtime','__pycache__','.ipynb_checkpoints'] for part in rel.parts):continue
        if p.name=='artifact_provenance_manifest.csv' or p.suffix=='.tmp':continue
        name=str(rel)
        artifacts.append(dict(path=str(p.relative_to(ROOT)),checkpoint_relative_path=name,sha256=sha(p),bytes=p.stat().st_size,
            producing_stage=stages.get(name,'support/provenance/verification'),
            provenance='source_provenance_manifest.csv; stage_state.json; structural_provenance_registry.csv for endpoint copies',
            historical_artifact_overwritten=False))
    pd.DataFrame(artifacts).to_csv(OUT/'artifact_provenance_manifest.csv',index=False)
    print(json.dumps(dict(status='finalized',artifacts=len(artifacts),sources=len(sources),
        actual_elapsed_minutes=round((stop-start).total_seconds()/60,2),protected_files=protection['protected_files'])))
if __name__=='__main__':work()
