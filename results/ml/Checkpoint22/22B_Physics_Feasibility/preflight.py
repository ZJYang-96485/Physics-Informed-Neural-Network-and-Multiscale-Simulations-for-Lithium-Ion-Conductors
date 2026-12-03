"""CP22B preservation,execution bounds and source verification; read-only inputs."""
from pathlib import Path
import sys,json,hashlib,subprocess,shutil
from datetime import datetime,timezone
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
A=OUT.parent/'22A_Dataset_Audit'

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()

def log(event,**kw):
    with (OUT/'execution_log.jsonl').open('a') as f:f.write(json.dumps(dict(UTC=datetime.now(timezone.utc).isoformat(),event=event,**kw),default=str)+'\n')

def verify():
    b=json.loads((OUT/'preservation_baseline.json').read_text());bad=[]
    for n,h in b['files'].items():
        p=ROOT/n
        if not p.is_file() or sha(p)!=h:bad.append(n)
    if bad:raise RuntimeError('Protected earlier files changed: '+str(bad))
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==b['git_HEAD']
    return b

def main():
    file=OUT/'preservation_baseline.json'
    if file.exists():verify();print('Existing baseline verified');return
    import pandas as pd
    manifest=pd.read_csv(A/'data_provenance_manifest.csv');errors=[]
    for v in manifest.itertuples():
        if not (ROOT/v.path).is_file() or sha(ROOT/v.path)!=v.sha256:errors.append(v.path)
    assert not errors,errors
    names=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0'))-{''}
    names.update(str(p.relative_to(ROOT)) for p in (ROOT/'data').rglob('*') if p.is_file() and not any(x.startswith('.') for x in p.relative_to(ROOT/'data').parts))
    names.update(str(p.relative_to(ROOT)) for p in A.rglob('*') if p.is_file() and not any(x in p.relative_to(A).parts for x in ['runtime','__pycache__','.ipynb_checkpoints']))
    names.update(manifest.path.tolist());prefix=str(OUT.relative_to(ROOT))+'/'
    names={n for n in names if not n.startswith(prefix) and (ROOT/n).is_file()}
    result=dict(started_UTC=datetime.now(timezone.utc).isoformat(),git_HEAD=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),git_initial_status='clean before CP22B creation',CP22A_manifest_rows_verified=len(manifest),disk_free_bytes=shutil.disk_usage(OUT).free,files={n:sha(ROOT/n) for n in sorted(names)},boundaries=dict(all_new_outputs=str(OUT.relative_to(ROOT)),training=False,real_material_KMC_unless_all_input_gates_pass=False,broad_simulations=False,commit_push=False))
    file.write_text(json.dumps(result,indent=2)+'\n');log('preflight_frozen',protected_files=len(names),CP22A_verified=len(manifest),git_HEAD=result['git_HEAD']);print(json.dumps({k:v for k,v in result.items() if k!='files'},indent=2))
if __name__=='__main__':main()
