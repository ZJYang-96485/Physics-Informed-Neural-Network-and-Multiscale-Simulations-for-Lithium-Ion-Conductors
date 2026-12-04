"""Offline static audit stages; resume or verify without model/physical jobs."""
import argparse,importlib.util,subprocess
from common import *
environment()
STAGES=['inventory','candidates','literature','readiness','microstructure','history','reports']
def verify_stages():
    state=js(OUT/'stage_state.json');rows=[]
    for name,record in state.items():
        assert record['status']=='complete',(name,record.get('error'))
        for p,digest in record['input_hashes'].items():assert sha(p)==digest,(name,p,'input changed')
        for p,digest in record['output_hashes'].items():assert sha(OUT/p)==digest,(name,p,'output changed')
        rows.append(dict(stage=name,inputs=len(record['input_hashes']),outputs=len(record['output_hashes']),verified=True))
    return rows
def run():
    parser=argparse.ArgumentParser();parser.add_argument('--verify-only',action='store_true');args=parser.parse_args()
    if args.verify_only:
        print(json.dumps(dict(verified_stages=verify_stages(),models_fitted=0,physical_jobs=0)));return
    baseline()
    for name in STAGES:
        result=subprocess.run([sys.executable,str(OUT/(name+'.py'))],cwd=ROOT,env=os.environ,timeout=1200)
        if result.returncode:raise SystemExit(result.returncode)
    print(json.dumps(dict(status='static study stages complete; execute the review notebook and verify',stages=len(STAGES))))
if __name__=='__main__':run()
