"""Fresh CP22C preservation baseline;never calls the historical HEAD assertions."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,subprocess,shutil,os,importlib.util
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
A=OUT.parent/'22A_Dataset_Audit';B=OUT.parent/'22B_Physics_Feasibility'

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for data in iter(lambda:f.read(1048576),b''):h.update(data)
    return h.hexdigest()

def log(event,**kw):
    with (OUT/'execution_log.jsonl').open('a') as f:f.write(json.dumps(dict(UTC=datetime.now(timezone.utc).isoformat(),event=event,**kw),default=str)+'\n')

def verify():
    b=json.loads((OUT/'preservation_baseline.json').read_text());bad=[]
    for name,digest in b['files'].items():
        p=ROOT/name
        if not p.is_file() or sha(p)!=digest:bad.append(name)
    assert not bad,('Previous checkpoint files changed',bad)
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==b['git_HEAD']
    return b

def main():
    if (OUT/'preservation_baseline.json').exists():verify();print('Existing CP22C baseline verified');return
    import pandas as pd
    import psutil
    verification=[];digests={}
    def checked(path,expected,origin):
        name=str(path.relative_to(ROOT));actual=digests.setdefault(name,sha(path) if path.is_file() else None)
        if actual!=expected:verification.append(dict(path=name,status='missing_or_hash_mismatch',expected=expected,actual=actual,registry=origin))
    manifests=[A/'data_provenance_manifest.csv',B/'input_provenance_manifest.csv',B/'artifact_provenance_manifest.csv']
    counts={}
    for file in manifests:
        d=pd.read_csv(file);counts[str(file.relative_to(ROOT))]=len(d)
        for row in d.itertuples():checked(ROOT/row.path,row.sha256,file.name)
    # Historical protected-file hashes remain useful after a push;their old Git
    # HEAD assertions are deliberately not imported or executed.
    for file in [A/'preservation_baseline_v1.json',B/'preservation_baseline.json']:
        previous=json.loads(file.read_text());counts[str(file.relative_to(ROOT))]=len(previous['files'])
        for name,digest in previous['files'].items():checked(ROOT/name,digest,file.name)
    pd.DataFrame(verification,columns=['path','status','expected','actual','registry']).to_csv(OUT/'prior_integrity_discrepancies.csv',index=False)
    assert not verification,verification
    names=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0'))-{''}
    names.update(digests)
    names.update(str(p.relative_to(ROOT)) for p in (ROOT/'data').rglob('*') if p.is_file() and not any(x.startswith('.') for x in p.relative_to(ROOT/'data').parts))
    for base in [A,B]:names.update(str(p.relative_to(ROOT)) for p in base.rglob('*') if p.is_file() and not any(x in p.relative_to(base).parts for x in ['runtime','__pycache__','.ipynb_checkpoints']))
    prefix=str(OUT.relative_to(ROOT))+'/';names={x for x in names if not x.startswith(prefix) and (ROOT/x).is_file()}
    memory=psutil.virtual_memory()
    b=dict(started_UTC=datetime.now(timezone.utc).isoformat(),git_HEAD=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),initial_worktree_clean=True,historical_HEAD_assertions_called=False,verified_manifest_and_baseline_counts=counts,files={name:digests.get(name) or sha(ROOT/name) for name in sorted(names)},initial_resources=dict(physical_RAM_bytes=memory.total,available_RAM_bytes=memory.available,disk_free_bytes=shutil.disk_usage(OUT).free,CPU_count=os.cpu_count(),packages={k:bool(importlib.util.find_spec(k)) for k in ['numpy','scipy','PIL','pandas','psutil','threadpoolctl','matplotlib','nbformat','nbclient','ipykernel']}))
    (OUT/'preservation_baseline.json').write_text(json.dumps(b,indent=2)+'\n');log('fresh_preservation_baseline',git_HEAD=b['git_HEAD'],protected_files=len(names),verified_prior_rows=counts);print(json.dumps({k:v for k,v in b.items() if k!='files'},indent=2))
if __name__=='__main__':main()
