"""Checkpoint 22I paths, immutable inputs, and read-only CP22D adapters."""
import os,sys,json,hashlib,subprocess,importlib.util
from pathlib import Path
from datetime import datetime,timezone
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
D=OUT.parent/'22D_Model_Generalization'
F=OUT.parent/'22F_Provenance_and_Cathode_Qualification'
G=OUT.parent/'22G_Li2MnSiO4_Electronic_Qualification'
H=OUT.parent/'22H_QE_Qualification'
CP21=ROOT/'results/ml/Checkpoint21'
GROUP='parent_equivalence_6e1cd91494b2'
SEEDS=[22041,22042,22043]
KNOWN=['LiTrajDFT:mp-559240_3_5_0_0_0','LiTrajDFT:mp-559240_4_6_0_0_0']
def now():return datetime.now(timezone.utc).isoformat()
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()
def dump(name,data):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,indent=2,allow_nan=False,default=str)+'\n')
def js(path):return json.loads(Path(path).read_text())
def baseline():
    p=OUT/'preservation_baseline.json'
    if p.exists():return js(p)
    import pandas as pd
    stamp=now();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    status=subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True)
    assert head=='5dd535798a9b429f09443a3477205154c358e88d',head
    assert all(str(OUT.relative_to(ROOT)) in line for line in status.splitlines()),status
    expected=js(H/'preservation_baseline.json')['files'].copy()
    for r in pd.read_csv(H/'artifact_provenance_manifest.csv').itertuples():expected[r.path]=r.sha256
    for r in pd.read_csv(H/'local_payload_provenance_manifest.csv').itertuples():expected[str(Path(r.path).relative_to(ROOT))]=r.sha256
    expected[str((H/'artifact_provenance_manifest.csv').relative_to(ROOT))]=sha(H/'artifact_provenance_manifest.csv')
    tracked=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0'))-{''}
    files={};bad=[]
    for name in sorted(tracked|set(expected)):
        f=ROOT/name
        if f.is_file() and not f.is_relative_to(OUT):
            files[name]=sha(f)
            if name in expected and files[name]!=expected[name]:bad.append(name)
        elif name in expected:bad.append(name)
    assert not bad,bad
    result=dict(started_UTC=stamp,git_HEAD=head,initial_worktree_before_checkpoint='clean',
       verified_inherited_inputs=len(expected),inherited_mismatches=bad,files=files,
       previous_checkpoint_mains_executed=False)
    dump(p.name,result);return result
def preserve():
    b=baseline();changed=[n for n,v in b['files'].items() if not (ROOT/n).is_file() or sha(ROOT/n)!=v]
    status=subprocess.check_output(['git','status','--short','--untracked-files=all'],cwd=ROOT,text=True)
    outside=[s for s in status.splitlines() if not s[3:].startswith(str(OUT.relative_to(ROOT))+'/')]
    same=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==b['git_HEAD']
    result=dict(verified_UTC=now(),protected_files=len(b['files']),changed_prior_files=changed,
        outside_checkpoint_changes=outside,HEAD_unchanged=same)
    dump('preservation_verification.json',result);assert not changed and not outside and same,result
    return result
def model_folder(seed,family):
    p=D/'jobs'/f'B_outer2_seed{seed}'/f'models_seed{seed}'/family
    assert p.is_dir() and '/models/Task' not in str(p);return p
def inference_module():
    sys.path[:0]=[str(D),str(ROOT)]
    spec=importlib.util.spec_from_file_location('cp22d_saved_inference',D/'inference.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    # Only the runtime root changes in memory. CP22D code/weights remain read-only.
    # Its encoder helper is byte-identical in this checkpoint, so __file__ sends
    # all encoder caches to 22I rather than writing into a previous checkpoint.
    helper=OUT/'encode_candidate.py';original=(D/'encode_candidate.py').read_bytes()
    if not helper.exists():helper.write_bytes(original)
    assert helper.read_bytes()==original
    module.OUT=OUT
    return module
def environment():
    for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
    for k in ['MPLCONFIGDIR','XDG_CACHE_HOME','DGL_DOWNLOAD_DIR','IPYTHONDIR','JUPYTER_RUNTIME_DIR']:
        os.environ[k]=str(OUT/'runtime'/k.lower())
    os.environ['PYTHONDONTWRITEBYTECODE']='1'
if __name__=='__main__':
    b=baseline();print(json.dumps({k:v for k,v in b.items() if k!='files'}))
