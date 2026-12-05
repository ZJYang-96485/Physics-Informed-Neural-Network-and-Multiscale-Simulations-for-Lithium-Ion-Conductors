"""Isolated CP22L paths, strict provenance and resumable research stages."""
import sys,os,json,hashlib,subprocess,time
from pathlib import Path
from datetime import datetime,timezone
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3];R=ROOT/'results/ml'
K=OUT.parent/'22K_Multi_Material_Cathode_Study';I=OUT.parent/'22I_Li2MnSiO4_Prospective_Screening'
J=OUT.parent/'22J_Pathway_Structural_Qualification';D=OUT.parent/'22D_Model_Generalization'
E=OUT.parent/'22E_External_DFT_Validation';F=OUT.parent/'22F_Provenance_and_Cathode_Qualification';C21=R/'Checkpoint21';CP21=C21
SEEDS=[22041,22042,22043]
def now():return datetime.now(timezone.utc).isoformat()
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()
def js(p):return json.loads(Path(p).read_text())
def dump(name,value):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,indent=2,allow_nan=False,default=str)+'\n')
def environment():
    for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
    for k in ['MPLCONFIGDIR','XDG_CACHE_HOME','DGL_DOWNLOAD_DIR','IPYTHONDIR','JUPYTER_RUNTIME_DIR']:
        os.environ[k]=str(OUT/'runtime'/k.lower())
    os.environ['PYTHONDONTWRITEBYTECODE']='1'
def baseline():
    if (OUT/'preservation_baseline.json').exists():return js(OUT/'preservation_baseline.json')
    import pandas as pd
    stamp=now();expected=js(K/'preservation_baseline.json')['files'].copy()
    for r in pd.read_csv(K/'artifact_provenance_manifest.csv').itertuples():expected[r.path]=r.sha256
    expected[str((K/'artifact_provenance_manifest.csv').relative_to(ROOT))]=sha(K/'artifact_provenance_manifest.csv')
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
    assert all(n[3:].startswith(str(OUT.relative_to(ROOT))+'/') for n in status.splitlines()),status
    data=dict(started_UTC=stamp,git_HEAD=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        initial_worktree='clean before CP22L',inherited_files_verified=len(expected),files=files,
        historical_mains_executed=False,model_fitting_authorized=False,frozen_inference_authorized=True)
    dump('preservation_baseline.json',data);return data
def preserve():
    b=baseline();changed=[n for n,v in b['files'].items() if not (ROOT/n).is_file() or sha(ROOT/n)!=v]
    status=subprocess.check_output(['git','status','--short','--untracked-files=all'],cwd=ROOT,text=True)
    outside=[n for n in status.splitlines() if not n[3:].startswith(str(OUT.relative_to(ROOT))+'/')]
    same=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==b['git_HEAD']
    data=dict(verified_UTC=now(),protected_files=len(b['files']),changed_prior_files=changed,outside_checkpoint_changes=outside,HEAD_unchanged=same)
    dump('preservation_verification.json',data);assert not changed and not outside and same,data;return data
def stage(name,inputs,outputs,work):
    path=OUT/'stage_state.json';state=js(path) if path.exists() else {};old=state.get(name,{})
    hashes={str(Path(p)):sha(p) for p in inputs}
    names=outputs() if callable(outputs) else outputs
    if old.get('status')=='complete' and old.get('input_hashes')==hashes and set(old.get('output_hashes',{}))==set(names) and all((OUT/p).is_file() and sha(OUT/p)==v for p,v in old['output_hashes'].items()):
        print(json.dumps(dict(stage=name,status='resumed_verified',outputs=len(names))),flush=True);return
    history=old.get('attempt_history',[])
    if old:history.append({k:old.get(k) for k in ['started_UTC','finished_UTC','actual_seconds','status','error']})
    started=now();tick=time.monotonic();record=dict(status='running',started_UTC=started,input_hashes=hashes,attempt_history=history)
    state[name]=record;dump('stage_state.json',state)
    try:
        work();names=outputs() if callable(outputs) else outputs
        record.update(status='complete',output_hashes={p:sha(OUT/p) for p in names})
    except BaseException as exc:
        record.update(status='incomplete',error=type(exc).__name__+': '+str(exc));raise
    finally:
        record.update(finished_UTC=now(),actual_seconds=time.monotonic()-tick);state=js(path);state[name]=record;dump('stage_state.json',state)
    print(json.dumps(dict(stage=name,status='complete',seconds=record['actual_seconds'],outputs=len(names))),flush=True)
if __name__=='__main__':
    b=baseline();print(json.dumps({k:v for k,v in b.items() if k!='files'}))
