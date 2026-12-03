"""CP22F byte-preservation baseline using current HEAD, never historical mains."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess,sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
E=OUT.parent/'22E_External_DFT_Validation'

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()

def dump(name,obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,default=str,allow_nan=False)+'\n')

def initialize():
    import pandas as pd
    if (OUT/'preservation_baseline.json').exists():return json.loads((OUT/'preservation_baseline.json').read_text())
    started=datetime.now(timezone.utc).isoformat();checks=[];cache={}
    for manifest in ['input_provenance_manifest.csv','artifact_provenance_manifest.csv']:
        for row in pd.read_csv(E/manifest).itertuples():
            p=ROOT/row.path
            if str(p) not in cache:cache[str(p)]=sha(p)
            checks.append(dict(manifest='CP22E/'+manifest,path=row.path,expected_sha256=row.sha256,
                               actual_sha256=cache[str(p)],passed=cache[str(p)]==row.sha256))
    old=json.loads((E/'preservation_baseline.json').read_text())
    for name,digest in old['files'].items():
        p=ROOT/name
        if str(p) not in cache:cache[str(p)]=sha(p) if p.is_file() else None
        checks.append(dict(manifest='CP22E/preservation_baseline.json',path=name,expected_sha256=digest,
                           actual_sha256=cache[str(p)],passed=cache[str(p)]==digest))
    pd.DataFrame(checks).to_csv(OUT/'prior_manifest_verification.csv',index=False)
    assert all(r['passed'] for r in checks),[r for r in checks if not r['passed']]
    names=set(old['files'])|set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0'))
    names.update(str(p.relative_to(ROOT)) for p in E.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    files={}
    for name in sorted(names-{''}):
        p=ROOT/name
        if p.is_file() and not p.is_relative_to(OUT):files[name]=cache.get(str(p)) or sha(p)
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    assert head=='356758cc4a7aac15276d03e892f4352aa24e4234',head
    result=dict(started_UTC=started,git_HEAD=head,initial_worktree_before_new_folder='clean',
      worktree_at_baseline=subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True),
      files=files,prior_checks=len(checks),historical_HEAD_assertions_called=False,
      inherited_historical_discrepancies=old.get('inherited_historical_discrepancies',[]))
    dump('preservation_baseline.json',result);return result

def verify():
    b=initialize();changed=[n for n,v in b['files'].items() if not (ROOT/n).is_file() or sha(ROOT/n)!=v]
    status=subprocess.check_output(['git','status','--short','--untracked-files=all'],cwd=ROOT,text=True)
    outside=[s for s in status.splitlines() if str(OUT.relative_to(ROOT)) not in s]
    result=dict(protected_files=len(b['files']),changed_prior_files=changed,outside_22F_changes=outside,
      HEAD_unchanged=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==b['git_HEAD'])
    dump('preservation_verification.json',result)
    assert not changed and not outside and result['HEAD_unchanged'],result
    return result

if __name__=='__main__':
    b=initialize();print(json.dumps({k:v for k,v in b.items() if k not in ['files','inherited_historical_discrepancies']},indent=2))
