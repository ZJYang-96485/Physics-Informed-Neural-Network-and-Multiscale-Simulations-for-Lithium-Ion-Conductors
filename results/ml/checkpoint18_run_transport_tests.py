"""Run existing and new transport tests, preserving historical artifacts."""
import json,sys,time,unittest
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def main():
    verify();paths=sorted((ROOT/'src/transport').glob('*.py'))+sorted((ROOT/'tests/transport').glob('test_*.py'))
    before={str(p.relative_to(ROOT)):sha(p) for p in paths};started=time.monotonic()
    # Historical test directories are namespace packages without __init__.py.
    # Discover from the start directory, matching the existing CLI convention.
    suite=unittest.defaultTestLoader.discover(str(ROOT/'tests/transport'),pattern='test_*.py')
    with (R/'checkpoint18_transport_tests.log').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    unchanged=all(sha(ROOT/name)==digest for name,digest in before.items())
    summary=dict(status='passed' if result.wasSuccessful() and unchanged else 'failed',tests_run=result.testsRun,
        failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),
        wall_seconds=time.monotonic()-started,finished_UTC=datetime.now(timezone.utc).isoformat(),
        tested_file_sha256=before,tested_files_unchanged_during_run=unchanged,
        scope='frozen and versioned transport tests, synthetic physics and static feature/split contracts; no ML fitting or DFT execution')
    (R/'checkpoint18_transport_test_results.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps({k:v for k,v in summary.items() if k!='tested_file_sha256'},indent=2))
    if summary['status']!='passed':raise SystemExit(1)


if __name__=='__main__':main()
