"""Isolated CP22J geometry audit and byte-preservation helpers."""
import sys,os,json,hashlib,subprocess
from pathlib import Path
from datetime import datetime,timezone
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3];R=ROOT/'results/ml'
I=OUT.parent/'22I_Li2MnSiO4_Prospective_Screening'
G=OUT.parent/'22G_Li2MnSiO4_Electronic_Qualification'
F=OUT.parent/'22F_Provenance_and_Cathode_Qualification'
H=OUT.parent/'22H_QE_Qualification'
CANDIDATES=['CP22I_P08','CP22I_P16','CP22I_P18','CP22I_P25']
def now():return datetime.now(timezone.utc).isoformat()
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()
def js(path):return json.loads(Path(path).read_text())
def dump(name,value):
    path=OUT/name;path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,allow_nan=False,default=str)+'\n')
def environment():
    os.environ['PYTHONDONTWRITEBYTECODE']='1'
    for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[key]='1'
    for key in ['MPLCONFIGDIR','IPYTHONDIR','JUPYTER_RUNTIME_DIR','XDG_CACHE_HOME']:os.environ[key]=str(OUT/'runtime'/key.lower())
def baseline():
    if (OUT/'preservation_baseline.json').exists():return js(OUT/'preservation_baseline.json')
    import pandas as pd
    stamp=now();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    assert head=='0a15b69911153199280777998f621bcc91ad0c53',head
    status=subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True)
    assert all(str(OUT.relative_to(ROOT)) in line for line in status.splitlines()),status
    expected=js(I/'preservation_baseline.json')['files'].copy()
    for row in pd.read_csv(I/'artifact_provenance_manifest.csv').itertuples():expected[row.path]=row.sha256
    expected[str((I/'artifact_provenance_manifest.csv').relative_to(ROOT))]=sha(I/'artifact_provenance_manifest.csv')
    tracked=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0'))-{''}
    files={};bad=[]
    for name in sorted(tracked|set(expected)):
        p=ROOT/name
        if p.is_file() and not p.is_relative_to(OUT):
            files[name]=sha(p)
            if name in expected and files[name]!=expected[name]:bad.append(name)
        elif name in expected:bad.append(name)
    assert not bad,bad
    result=dict(started_UTC=stamp,git_HEAD=head,initial_worktree='clean before CP22J',
        inherited_artifacts_verified=len(expected),files=files,prior_checkpoint_mains_executed=False)
    dump('preservation_baseline.json',result);return result
def preserve():
    b=baseline();changed=[n for n,v in b['files'].items() if not (ROOT/n).is_file() or sha(ROOT/n)!=v]
    status=subprocess.check_output(['git','status','--short','--untracked-files=all'],cwd=ROOT,text=True)
    outside=[line for line in status.splitlines() if not line[3:].startswith(str(OUT.relative_to(ROOT))+'/')]
    same=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==b['git_HEAD']
    result=dict(verified_UTC=now(),protected_files=len(b['files']),changed_prior_files=changed,
        outside_checkpoint_changes=outside,HEAD_unchanged=same)
    dump('preservation_verification.json',result);assert not changed and not outside and same,result
    return result
if __name__=='__main__':
    b=baseline();print(json.dumps({k:v for k,v in b.items() if k!='files'}))
