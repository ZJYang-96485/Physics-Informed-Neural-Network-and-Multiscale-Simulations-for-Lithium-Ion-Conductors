"""Checkpoint20B preservation, execution ledger and bounded-time provenance."""
from pathlib import Path
from datetime import datetime,timedelta,timezone
import hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
A=ROOT/'results/ml/Checkpoint20A/XGBoost';R=ROOT/'results/ml'
SOURCE=A/'sources/devi2025_original_619.json'
MANIFEST=OUT/'frozen_inputs_v1.json'

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def log(event,**details):
    record=dict(UTC=datetime.now(timezone.utc).isoformat(),event=event,**details)
    with (OUT/'execution_events.jsonl').open('a') as stream:stream.write(json.dumps(record,default=str)+'\n')
def verify():
    m=json.loads(MANIFEST.read_text())
    for name,digest in m['files'].items():
        if not (ROOT/name).is_file() or sha(ROOT/name)!=digest:raise RuntimeError('Preserved input changed: '+name)
    return m
def initialize():
    if MANIFEST.exists():return verify()
    names=set(subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=ROOT).decode().split('\0'))
    differences={}
    for label,path in [('CP19',R/'checkpoint19_bundle_manifest.json'),('CP20A',A/'Checkpoint20A_XGB_Artifact_Manifest.json')]:
        historical=json.loads(path.read_text());names.update(historical['files'])
        differences[label]=[name for name,h in historical['files'].items() if not (ROOT/name).is_file() or sha(ROOT/name)!=h]
    if differences['CP19']!=['XGBoost_Appendix.ipynb'] or differences['CP20A']:raise RuntimeError('Unexpected prior manifest discrepancy: '+str(differences))
    prefix=str(OUT.relative_to(ROOT))+'/'
    names={n for n in names if n and not n.startswith(prefix) and (ROOT/n).is_file()}
    began=datetime.now(timezone.utc)
    m=dict(started_UTC=began.isoformat(),latest_finish_UTC=(began+timedelta(hours=12)).isoformat(),maximum_productive_hours=12,
      git_HEAD=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
      initial_worktree=subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True),
      latest_commits=subprocess.check_output(['git','log','-5','--oneline'],cwd=ROOT,text=True),
      prior_manifest_discrepancies=differences,files={n:sha(ROOT/n) for n in sorted(names)},
      request='/Users/zhy/.codex/attachments/84f287d6-c41a-4337-adfd-af770b9d0266/Pasted text.txt',
      no_commit_push=True,preservation='Preserve current bytes, including the documented cleared Appendix outputs. All new outputs remain under Checkpoint20B.')
    MANIFEST.write_text(json.dumps(m,indent=2)+'\n');verify()
    log('preflight_complete',files=len(names),HEAD=m['git_HEAD'],prior_discrepancies=differences,
      commands_already_executed=['git status --short','git log -5 --oneline','read CP20B brief','verify CP19 and CP20A file hashes','inspect CP20A grouping/training scripts','inspect installed Python/PyTorch/DGL/ALIGNN/JARVIS and hardware'])
    return m
if __name__=='__main__':
    m=initialize();print('Verified/frozen',len(m['files']),'inputs. HEAD:',m['git_HEAD'])
