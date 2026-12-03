"""CP22G paths and byte preservation. No historical checkpoint mains executed."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess,sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
F=OUT.parent/'22F_Provenance_and_Cathode_Qualification'
def now():return datetime.now(timezone.utc).isoformat()
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def dump(name,x):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,allow_nan=False,default=str)+'\n')
def baseline():
    file=OUT/'preservation_baseline.json'
    if file.exists():return json.loads(file.read_text())
    import pandas as pd
    start=now();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    assert head=='e5ddad57a4ae8938768230bec01309da7751da81',head
    expected=json.loads((F/'preservation_baseline.json').read_text())['files']
    for r in pd.read_csv(F/'artifact_provenance_manifest.csv').itertuples():
        if r.path in expected:assert expected[r.path]==r.sha256
        expected[r.path]=r.sha256
    names=set(expected)|set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0'))
    files={};mismatch=[]
    for n in sorted(names-{''}):
        p=ROOT/n
        if p.is_file() and not p.is_relative_to(OUT):
            actual=sha(p);files[n]=actual
            if n in expected and actual!=expected[n]:mismatch.append(n)
    assert not mismatch,mismatch
    status=subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True)
    assert all(str(OUT.relative_to(ROOT)) in s for s in status.splitlines()),status
    b=dict(started_UTC=start,git_HEAD=head,initial_worktree_before_new_folder='clean',files=files,
           inherited_manifest_checks=len(expected),inherited_mismatches=mismatch,checkpoint_mains_executed=False)
    dump(file.name,b);return b
def verify_preservation():
    b=baseline();changed=[n for n,h in b['files'].items() if not (ROOT/n).is_file() or sha(ROOT/n)!=h]
    status=subprocess.check_output(['git','status','--short','--untracked-files=all'],cwd=ROOT,text=True)
    outside=[s for s in status.splitlines() if str(OUT.relative_to(ROOT)) not in s]
    same=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==b['git_HEAD']
    result=dict(verified_UTC=now(),protected_files=len(b['files']),changed_prior_files=changed,
       outside_checkpoint_changes=outside,HEAD_unchanged=same)
    dump('preservation_verification.json',result);assert not changed and not outside and same,result
    return result
if __name__=='__main__':
    b=baseline();print(json.dumps({k:v for k,v in b.items() if k!='files'}))
