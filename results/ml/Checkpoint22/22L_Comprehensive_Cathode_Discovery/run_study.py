"""Offline, resumable CP22L execution. No historical mains or network requests."""
import argparse
from common import *
environment()
SCRIPTS=['reconstruct.py','discovery.py','literature_database.py','model_audit.py',
         'prepare_inference.py','encode_endpoints.py','run_inference.py',
         'compare_and_harmonize.py','selection_validation_micro.py','make_figures.py','write_reports.py']

def verify_stages():
    records=[]
    for name,row in js(OUT/'stage_state.json').items():
        errors=[]
        if row['status']!='complete':errors.append('stage incomplete')
        for path,expected in row['input_hashes'].items():
            p=Path(path)
            if not p.is_file() or sha(p)!=expected:errors.append('input: '+path)
        for path,expected in row.get('output_hashes',{}).items():
            p=OUT/path
            if not p.is_file() or sha(p)!=expected:errors.append('output: '+path)
        records.append(dict(stage=name,verified=not errors,errors=errors))
    return records

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--verify-only',action='store_true');args=a.parse_args()
    baseline();started=now();tick=time.monotonic()
    if not args.verify_only:
        for name in SCRIPTS:subprocess.run([sys.executable,str(OUT/name)],cwd=ROOT,env=os.environ.copy(),check=True)
    records=verify_stages()
    dump('resume_verification.json',dict(started_UTC=started,finished_UTC=now(),actual_seconds=time.monotonic()-tick,
        verify_only=args.verify_only,all_verified=all(r['verified'] for r in records),stages=records,
        network_requests=0,new_fits=0,new_physical_calculations=0))
    assert all(r['verified'] for r in records),records
    print(json.dumps(dict(verified_stages=len(records),actual_seconds=time.monotonic()-tick)))
