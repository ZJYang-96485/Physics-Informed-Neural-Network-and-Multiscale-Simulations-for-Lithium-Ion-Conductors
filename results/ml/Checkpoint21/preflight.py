"""CP21 immutable inputs, task contracts and honest execution records."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess,sys,os,platform,shutil
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
PREVIOUS=ROOT/'results/ml/Checkpoint20B';DFT_ARCHIVE=OUT/'Data/sources/nebDFT2k.zip' if (OUT/'Data/sources/nebDFT2k.zip').exists() else Path('/tmp/checkpoint17_nebDFT2k.zip');BVEL_ARCHIVE=ROOT/'data/raw/litraj_BVEL13k.zip'

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for b in iter(lambda:stream.read(1048576),b''):h.update(b)
    return h.hexdigest()
def log(event,**details):
    row=dict(UTC=datetime.now(timezone.utc).isoformat(),event=event,**details)
    with (OUT/'execution_events.jsonl').open('a') as stream:stream.write(json.dumps(row,default=str)+'\n')
def verify():
    m=json.loads((OUT/'frozen_inputs_v1.json').read_text())
    for file,digest in m['files'].items():
        if not (ROOT/file).is_file() or sha(ROOT/file)!=digest:raise RuntimeError('Preserved input changed: '+file)
    for file,digest in m['external_inputs'].items():
        actual=Path(file)
        if not actual.is_file():
            aliases=json.loads((OUT/'Data/source_alias_registry_v1.json').read_text()) if (OUT/'Data/source_alias_registry_v1.json').exists() else {}
            if file in aliases and aliases[file]['SHA256']==digest:actual=OUT/aliases[file]['preserved_relative_path']
        if not actual.is_file() or sha(actual)!=digest:raise RuntimeError('Preserved external input changed/unavailable: '+file)
    return m
def initialize():
    path=OUT/'frozen_inputs_v1.json'
    if path.exists():return verify()
    names=set(subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=ROOT).decode().split('\0'))-{''};differences={}
    for label,file in [('CP19','results/ml/checkpoint19_bundle_manifest.json'),('CP20A','results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_Artifact_Manifest.json'),('CP20B','results/ml/Checkpoint20B/Checkpoint20B_Artifact_Manifest.json')]:
        m=json.loads((ROOT/file).read_text());names.update(m['files']);differences[label]=[n for n,h in m['files'].items() if not (ROOT/n).is_file() or sha(ROOT/n)!=h]
    if differences!={'CP19':['XGBoost_Appendix.ipynb'],'CP20A':[],'CP20B':[]}:raise RuntimeError('Prior manifests require review: '+str(differences))
    names.update(str(p.relative_to(ROOT)) for p in (ROOT/'data').rglob('*') if p.is_file() and not p.name.startswith('.'))
    prefix=str(OUT.relative_to(ROOT))+'/'
    names={n for n in names if not n.startswith(prefix) and (ROOT/n).is_file()}
    resources=dict(platform=platform.platform(),python=sys.version,CPU_cores=os.cpu_count(),storage_free_bytes=shutil.disk_usage(ROOT).free)
    try:
        import psutil
        resources['RAM_total_bytes']=psutil.virtual_memory().total;resources['RAM_available_bytes']=psutil.virtual_memory().available
    except Exception as e:resources['RAM_query_error']=str(e)
    m=dict(version='CP21_inputs_v1',first_observed_activity_UTC='2026-12-02T07:44:09+00:00',frozen_UTC=datetime.now(timezone.utc).isoformat(),
      requested_calendar_period='2026-12-03 to 2026-12-10 America/Chicago',target_productive_hours='35–45; actual elapsed/commands recorded, not assumed',
      git_HEAD=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),initial_worktree=subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True),latest_commits=subprocess.check_output(['git','log','-5','--oneline'],cwd=ROOT,text=True),
      prior_manifest_discrepancies=differences,resources=resources,files={n:sha(ROOT/n) for n in sorted(names)},external_inputs={str(DFT_ARCHIVE):sha(DFT_ARCHIVE)},
      preservation='Preserve current bytes including documented cleared Appendix outputs; no commit/push; all new work under Checkpoint21',request='/Users/zhy/.codex/attachments/839dbbf1-b801-48f2-8bf1-09608f437314/Pasted text.txt')
    path.write_text(json.dumps(m,indent=2)+'\n');log('preflight_complete',frozen_files=len(names),HEAD=m['git_HEAD'],prior_manifest_discrepancies=differences,resources=resources);verify();return m

if __name__=='__main__':
    m=initialize();print('Frozen',len(m['files']),'files; HEAD',m['git_HEAD']);print(json.dumps(m['resources'],indent=2))
