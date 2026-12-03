"""Fresh CP22D immutable-input baseline, independent of historical HEAD checks."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,subprocess,os,shutil
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3];CP21=ROOT/'results/ml/Checkpoint21'

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def dump(path,data):
    path=Path(path);temporary=path.with_name(path.name+'.tmp')
    temporary.write_text(json.dumps(data,indent=2,default=str,allow_nan=False)+'\n');temporary.replace(path)
def log(event,**data):
    with (OUT/'execution_log.jsonl').open('a') as f:f.write(json.dumps({'UTC':datetime.now(timezone.utc).isoformat(),'event':event,**data},default=str)+'\n')
def verify():
    baseline=json.loads((OUT/'preservation_baseline.json').read_text())
    changed=[k for k,v in baseline['files'].items() if not (ROOT/k).is_file() or sha(ROOT/k)!=v]
    assert not changed,changed
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==baseline['git_HEAD']
    return baseline
def initialize():
    if (OUT/'preservation_baseline.json').exists():return verify()
    import pandas as pd,psutil
    before=datetime.now(timezone.utc).isoformat();checks=[];historical=[];cache={}
    def check(path,digest,registry):
        key=str(path)
        if key not in cache:cache[key]=sha(path) if path.is_file() else None
        checks.append(dict(registry=str(registry.relative_to(ROOT)),path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),expected_sha256=digest,actual_sha256=cache[key],passed=cache[key]==digest))
    # Canonical artifact manifests and preservation baselines, not obsolete mains.
    canonical=[ROOT/'results/ml/checkpoint19_bundle_manifest.json',ROOT/'results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_Artifact_Manifest.json',ROOT/'results/ml/Checkpoint20B/Checkpoint20B_Artifact_Manifest.json',CP21/'Checkpoint21_Artifact_Manifest.json']
    known=json.loads((CP21/'frozen_inputs_v1.json').read_text())['prior_manifest_discrepancies']
    for file in canonical:
        data=json.loads(file.read_text())
        for name,value in data['files'].items():
            digest=value['sha256'] if isinstance(value,dict) else value
            path=(CP21/name) if file.parent==CP21 else ROOT/name
            check(path,digest,file)
            if not checks[-1]['passed'] and file.name=='checkpoint19_bundle_manifest.json' and name in known['CP19']:
                historical.append(checks.pop()|dict(disposition='Previously documented CP19 Appendix output clearing,already recorded in CP21 baseline;preserve current bytes.'))
    previous=[CP21/'frozen_inputs_v1.json']
    for folder in ['22A_Dataset_Audit','22B_Physics_Feasibility','22C_RVE_Qualification']:
        base=OUT.parent/folder
        previous.extend(base.glob('preservation_baseline*.json'))
        for file in base.glob('*provenance_manifest.csv'):
            for row in pd.read_csv(file).itertuples():check(ROOT/row.path,row.sha256,file)
    for file in previous:
        for name,digest in json.loads(file.read_text())['files'].items():check(ROOT/name,digest,file)
    pd.DataFrame(checks).to_csv(OUT/'prior_manifest_verification.csv',index=False)
    dump(OUT/'documented_historical_manifest_discrepancies.json',historical)
    bad=[r for r in checks if not r['passed']];assert not bad,bad
    tracked=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0'))-{''}
    tracked.update(r['path'] for r in checks if not Path(r['path']).is_absolute())
    for base in [ROOT/'data',ROOT/'results/ml',ROOT/'src']:
        tracked.update(str(p.relative_to(ROOT)) for p in base.rglob('*') if p.is_file() and not p.is_relative_to(OUT) and not any(x in ['__pycache__','runtime','.ipynb_checkpoints'] for x in p.relative_to(base).parts))
    baseline=dict(started_UTC=before,git_HEAD=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),initial_worktree=subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True),verified_manifest_checks=len(checks),documented_historical_discrepancies=historical,files={k:cache.get(str(ROOT/k)) or sha(ROOT/k) for k in sorted(tracked) if (ROOT/k).is_file() and not (ROOT/k).is_relative_to(OUT)},resources=dict(RAM_total_bytes=psutil.virtual_memory().total,RAM_available_bytes=psutil.virtual_memory().available,CPU_count=os.cpu_count(),free_disk_bytes=shutil.disk_usage(OUT).free),historical_HEAD_assertions_called=False)
    dump(OUT/'preservation_baseline.json',baseline);log('fresh_preservation_baseline',protected=len(baseline['files']),manifest_checks=len(checks),HEAD=baseline['git_HEAD']);return baseline
if __name__=='__main__':
    b=initialize();print(json.dumps({k:v for k,v in b.items() if k not in ['files','documented_historical_discrepancies']},indent=2))
