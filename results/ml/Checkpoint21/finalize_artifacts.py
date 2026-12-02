"""Final preservation/environment/output manifest;never commits or pushes."""
from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import sys,json,subprocess,platform,importlib.metadata,os
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path.insert(0,str(OUT))
from preflight import verify,sha,log

def main():
    frozen=verify();tests=json.loads((OUT/'Tests/test_results.json').read_text());assert tests['status']=='passed';assert (OUT/'Tests/notebook_execution_test.json').exists();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();assert head==frozen['git_HEAD'];status=subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True);assert all(line[3:].startswith('results/ml/Checkpoint21/') for line in status.splitlines()),status
    versions={}
    for package in ['numpy','pandas','scipy','scikit-learn','xgboost','torch','pymatgen','ase','matplotlib','nbformat','nbclient','ipykernel']:
        try:versions[package]=importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:versions[package]='unavailable'
    (OUT/'environment_main.json').write_text(json.dumps(dict(python=sys.version,platform=platform.platform(),packages=versions,no_dependency_installations=True),indent=2)+'\n');command=[str(ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN/.venv/bin/python'),'-c','import torch,dgl,numpy,json,sys;print(json.dumps(dict(python=sys.version,torch=torch.__version__,dgl=dgl.__version__,numpy=numpy.__version__,CUDA=torch.cuda.is_available())))'];env=subprocess.check_output(command,cwd=ROOT,text=True,env=dict(os.environ,DGLBACKEND='pytorch',XDG_CACHE_HOME=str(OUT/'.cache'),MPLCONFIGDIR=str(OUT/'.mpl_cache'),DGL_DOWNLOAD_DIR=str(OUT/'.cache')));(OUT/'environment_encoder.json').write_text(env)
    now=datetime.now(timezone.utc);begin=datetime.fromisoformat(frozen['first_observed_activity_UTC']);elapsed=(now-begin).total_seconds()/3600;log('checkpoint21_controlled_execution_finalized',actual_elapsed_wall_hours=elapsed,old_files_verified=len(frozen['files']),git_HEAD=head,no_commit_push=True,full122k_backbone_training=False,no_transport_simulation=True)
    timing=dict(first_activity_UTC=begin.isoformat(),final_verification_UTC=now.isoformat(),local_time=now.astimezone(ZoneInfo('America/Chicago')).isoformat(),actual_elapsed_wall_hours=elapsed,requested_productive_hours='35–45;not claimed completed',parallel_process_times_are_not_additive_productive_time=True)
    (OUT/'execution_timing_v1.json').write_text(json.dumps(timing,indent=2)+'\n')
    events=[json.loads(line) for line in (OUT/'execution_events.jsonl').read_text().splitlines()];lines=['# Actual execution log','',f'Started {begin.isoformat()} UTC; final verification {now.isoformat()} UTC ({now.astimezone(ZoneInfo("America/Chicago")).strftime("%Y-%m-%d %H:%M %Z")}). Actual elapsed wall time: {elapsed:.3f} hours. This is early execution on December 2, not a claim of 35–45 productive hours or work on the future December 3–10 dates. CPU processes overlap; their durations are not additive productive effort.','', 'No package installation, new transport simulation, commit or push was performed. The source bulk weights, all 1572 prior frozen files and existing datasets are preserved. The pre-existing CP19 cleared-notebook-output discrepancy was documented at entry.','', '| UTC | Event | Measured process seconds (when available) |','|---|---|---|']
    for e in events:lines.append('| '+e['UTC']+' | '+e['event']+' | '+str(e.get('seconds',''))+' |')
    lines+=['','Configurations, seeds, input/output hashes, task contracts, group memberships, published-source access scope and software versions are preserved in their associated versioned manifests. Raw ZIP caches are ignored by Git, while their URLs, hashes and processed scientific supplements remain reviewable.','']
    (OUT/'Checkpoint21_Execution_Log.md').write_text('\n'.join(lines))
    files={}
    for path in sorted(OUT.rglob('*')):
        if not path.is_file() or path.name=='Checkpoint21_Artifact_Manifest.json':continue
        relative=path.relative_to(OUT)
        if any(part.startswith('.') or part=='__pycache__' for part in relative.parts) or path.suffix=='.pyc':continue
        files[str(relative)]=dict(sha256=sha(path),bytes=path.stat().st_size,git_ignored_source_cache=relative.as_posix() in ['Data/sources/nebBVSE122k.zip','Data/sources/nebDFT2k.zip'])
    manifest=dict(version='CP21_controlled_execution_v1',status='executed_with_documented_NO_GO_gates',finalized_UTC=now.isoformat(),actual_elapsed_wall_hours=elapsed,requested_productive_hours='35–45;not claimed completed',git_HEAD=head,no_commit_push=True,preserved_input_count=len(frozen['files']),prior_checkpoint_bytes_unchanged=True,main_test_status=tests['status'],files=files);(OUT/'Checkpoint21_Artifact_Manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps({k:v for k,v in manifest.items() if k!='files'},indent=2));print('Scientific/source/model artifacts',len(files))
if __name__=='__main__':main()
