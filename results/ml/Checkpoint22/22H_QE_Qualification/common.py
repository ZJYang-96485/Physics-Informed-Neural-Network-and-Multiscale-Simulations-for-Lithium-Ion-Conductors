"""CP22H paths and byte preservation;never execute old checkpoint mains."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess,sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
G=OUT.parent/'22G_Li2MnSiO4_Electronic_Qualification'
def now():return datetime.now(timezone.utc).isoformat()
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def dump(name,x):
    p=OUT/name;p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(x,indent=2,allow_nan=False,default=str)+'\n')
def baseline():
    p=OUT/'preservation_baseline.json'
    if p.exists():return json.loads(p.read_text())
    import pandas as pd
    stamp=now();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    assert head=='c8c66c221e7d1bf73083330ddaf0e2f746a0745d',head
    expected=json.loads((G/'preservation_baseline.json').read_text())['files']
    for r in pd.read_csv(G/'artifact_provenance_manifest.csv').itertuples():
        if r.path in expected:assert expected[r.path]==r.sha256
        expected[r.path]=r.sha256
    names=set(expected)|set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0'))
    files={};bad=[]
    for n in sorted(names-{''}):
        f=ROOT/n
        if f.is_file() and not f.is_relative_to(OUT):
            files[n]=sha(f)
            if n in expected and expected[n]!=files[n]:bad.append(n)
    assert not bad,bad
    status=subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True)
    assert all(str(OUT.relative_to(ROOT)) in s for s in status.splitlines()),status
    result=dict(started_UTC=stamp,git_HEAD=head,initial_worktree_before_new_folder='clean',files=files,
      inherited_checks=len(expected),inherited_mismatches=bad,old_checkpoint_mains_called=False)
    dump(p.name,result);return result
def preserve():
    b=baseline();changed=[n for n,h in b['files'].items() if not (ROOT/n).is_file() or sha(ROOT/n)!=h]
    status=subprocess.check_output(['git','status','--short','--untracked-files=all'],cwd=ROOT,text=True)
    outside=[s for s in status.splitlines() if str(OUT.relative_to(ROOT)) not in s]
    same=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==b['git_HEAD']
    x=dict(verified_UTC=now(),protected_files=len(b['files']),changed_prior_files=changed,outside_checkpoint_changes=outside,HEAD_unchanged=same)
    dump('preservation_verification.json',x);assert not changed and not outside and same,x;return x
if __name__=='__main__':
    b=baseline();print(json.dumps({k:v for k,v in b.items() if k!='files'}))
