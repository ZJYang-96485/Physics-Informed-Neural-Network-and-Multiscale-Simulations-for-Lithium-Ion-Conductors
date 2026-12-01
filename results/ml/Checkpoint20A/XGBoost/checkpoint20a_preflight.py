"""Preserve the complete working tree as received; never repair CP19 artifacts."""
import hashlib,json,subprocess
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
LOCAL_SOURCE=OUT/'sources/devi2025_original_619.json'
SOURCE=LOCAL_SOURCE if LOCAL_SOURCE.exists() else Path('/tmp/EM-COMPLETE-DATASET.json')
MANIFEST=OUT/'Checkpoint20A_XGB_Frozen_Inputs.json'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify():
    m=json.loads(MANIFEST.read_text())
    for name,digest in m['files'].items():
        p=ROOT/name
        if not p.exists() or sha(p)!=digest:raise RuntimeError('Preserved input changed: '+name)
    if sha(SOURCE)!=m['upstream_sha256']:raise RuntimeError('Source JSON changed')
    return m

def initialize():
    if MANIFEST.exists():return verify()
    names=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=ROOT).decode().split('\0')
    names=set(n for n in names if n and (ROOT/n).is_file() and not n.startswith(str(OUT.relative_to(ROOT))) and n!='Checkpoint20A_XGBoost_Investigation.ipynb')
    historical=json.loads((ROOT/'results/ml/checkpoint19_bundle_manifest.json').read_text())
    differences=[n for n,h in historical['files'].items() if not (ROOT/n).is_file() or sha(ROOT/n)!=h]
    result=dict(started_UTC=datetime.now(timezone.utc).isoformat(),git_HEAD=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
      worktree_at_start=subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True),
      files={n:sha(ROOT/n) for n in sorted(names)},upstream_path=str(SOURCE),upstream_sha256=sha(SOURCE),
      CP19_historical_bundle_differences_at_start=differences,
      preservation='Current bytes, including user-cleared Appendix outputs, are authoritative for this checkpoint. No historical files are repaired.',
      scope='Audit, feature construction and next controlled training preparation; no new comparison training requested.',no_commit_push=True)
    MANIFEST.write_text(json.dumps(result,indent=2)+'\n');verify();return result

if __name__=='__main__':
    m=initialize();print('Frozen/verified',len(m['files']),'project inputs; CP19 historical differences:',m['CP19_historical_bundle_differences_at_start'])
