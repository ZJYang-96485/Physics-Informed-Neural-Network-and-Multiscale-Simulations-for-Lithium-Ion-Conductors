"""CP22K isolation, resumable static stages and historical preservation."""
import sys,os,json,hashlib,subprocess,time
from pathlib import Path
from datetime import datetime,timezone
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3];R=ROOT/'results/ml'
C21=R/'Checkpoint21';D=OUT.parent/'22D_Model_Generalization';E=OUT.parent/'22E_External_DFT_Validation'
F=OUT.parent/'22F_Provenance_and_Cathode_Qualification';J=OUT.parent/'22J_Pathway_Structural_Qualification'
def now():return datetime.now(timezone.utc).isoformat()
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()
def js(path):return json.loads(Path(path).read_text())
def dump(name,value):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,indent=2,allow_nan=False,default=str)+'\n')
def environment():
    os.environ['PYTHONDONTWRITEBYTECODE']='1'
    for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[key]='1'
    for key in ['MPLCONFIGDIR','IPYTHONDIR','JUPYTER_RUNTIME_DIR','XDG_CACHE_HOME']:os.environ[key]=str(OUT/'runtime'/key.lower())
def baseline():
    if (OUT/'preservation_baseline.json').exists():return js(OUT/'preservation_baseline.json')
    import pandas as pd
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    expected=js(J/'preservation_baseline.json')['files'].copy()
    for row in pd.read_csv(J/'artifact_provenance_manifest.csv').itertuples():expected[row.path]=row.sha256
    expected[str((J/'artifact_provenance_manifest.csv').relative_to(ROOT))]=sha(J/'artifact_provenance_manifest.csv')
    tracked=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0'))-{''}
    files={};bad=[]
    for n in sorted(tracked|set(expected)):
        p=ROOT/n
        if p.is_file() and not p.is_relative_to(OUT):
            files[n]=sha(p)
            if n in expected and files[n]!=expected[n]:bad.append(n)
        elif n in expected:bad.append(n)
    assert not bad,bad
    status=subprocess.check_output(['git','status','--short','--untracked-files=all'],cwd=ROOT,text=True)
    assert all(line[3:].startswith(str(OUT.relative_to(ROOT))+'/') for line in status.splitlines()),status
    result=dict(started_UTC=now(),git_HEAD=head,initial_worktree='clean before CP22K',
        inherited_artifacts_verified=len(expected),files=files,prior_checkpoint_mains_executed=False)
    dump('preservation_baseline.json',result);return result
def preserve():
    b=baseline();bad=[n for n,v in b['files'].items() if not (ROOT/n).is_file() or sha(ROOT/n)!=v]
    status=subprocess.check_output(['git','status','--short','--untracked-files=all'],cwd=ROOT,text=True)
    outside=[line for line in status.splitlines() if not line[3:].startswith(str(OUT.relative_to(ROOT))+'/')]
    same=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==b['git_HEAD']
    result=dict(verified_UTC=now(),protected_files=len(b['files']),changed_prior_files=bad,outside_checkpoint_changes=outside,HEAD_unchanged=same)
    dump('preservation_verification.json',result);assert not bad and not outside and same,result
    return result
def stage(name,inputs,outputs,work,force=False):
    """Resume only when every input and output hash still matches; never fit a model."""
    path=OUT/'stage_state.json';state=js(path) if path.exists() else {}
    hashes={str(Path(p)):sha(p) for p in inputs};record=state.get(name,{})
    if not force and record.get('input_hashes')==hashes and record.get('status')=='complete' and all(
        (OUT/n).exists() and sha(OUT/n)==v for n,v in record.get('output_hashes',{}).items()) and set(record.get('output_hashes',{}))==set(outputs):
        print(json.dumps(dict(stage=name,status='resumed_verified',outputs=len(outputs))));return
    start=now();tick=time.monotonic()
    state[name]=dict(status='running',started_UTC=start,input_hashes=hashes)
    dump('stage_state.json',state)
    try:work()
    except BaseException as exc:
        state[name].update(status='incomplete',finished_UTC=now(),actual_seconds=time.monotonic()-tick,error=type(exc).__name__+': '+str(exc))
        dump('stage_state.json',state)
        raise
    state[name]=dict(status='complete',started_UTC=start,finished_UTC=now(),actual_seconds=time.monotonic()-tick,
        input_hashes=hashes,output_hashes={n:sha(OUT/n) for n in outputs})
    dump('stage_state.json',state);print(json.dumps(dict(stage=name,status='complete',seconds=state[name]['actual_seconds'])))
if __name__=='__main__':
    b=baseline();print(json.dumps({k:v for k,v in b.items() if k!='files'}))
