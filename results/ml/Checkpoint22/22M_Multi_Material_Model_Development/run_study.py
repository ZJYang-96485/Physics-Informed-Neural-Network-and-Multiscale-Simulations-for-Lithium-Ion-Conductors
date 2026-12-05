"""Offline CP22M resumption and exact stage verification."""
import argparse
from common import *
environment()
SCRIPTS=['recount_authoritative_sources.py','prepare_data.py','lock_protocol.py','train_models.py','additional_experiments.py','analyze_results.py','predict_candidates.py',
         'literature_figure_research.py','interpret_models.py','make_figures.py','write_reports.py','presentation_packet.py']
def verify_stages():
    result=[]
    for name,r in js(OUT/'stage_state.json').items():
        bad=[]
        if r['status']!='complete':bad.append('incomplete')
        for n,v in r['input_hashes'].items():
            if not Path(n).is_file() or sha(n)!=v:bad.append('input '+n)
        for n,v in r.get('output_hashes',{}).items():
            if not (OUT/n).is_file() or sha(OUT/n)!=v:bad.append('output '+n)
        result.append(dict(stage=name,verified=not bad,errors=bad))
    return result
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--verify-only',action='store_true');args=a.parse_args();baseline();tick=time.monotonic()
    if not args.verify_only:
        for script in SCRIPTS:subprocess.run([sys.executable,str(OUT/script)],cwd=ROOT,env=os.environ.copy(),check=True)
    result=verify_stages();dump('resume_verification.json',dict(verified_UTC=now(),actual_seconds=time.monotonic()-tick,verify_only=args.verify_only,
        all_verified=all(r['verified'] for r in result),stages=result,network_requests=0,physical_calculations=0))
    assert all(r['verified'] for r in result),result
    print(json.dumps(dict(verified_stages=len(result),actual_seconds=time.monotonic()-tick)))
