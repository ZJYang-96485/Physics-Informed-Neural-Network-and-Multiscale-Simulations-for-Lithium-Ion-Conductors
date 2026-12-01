"""Record the current CP19 test suite without retraining an estimator."""
import io,json,sys,time,unittest
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint19_preflight import verify,sha


def main():
    verify();sources=list((ROOT/'src/models').glob('checkpoint19*.py'))+[ROOT/'src/models/migration_barrier_predictor.py']
    sources+=list((ROOT/'tests/models').glob('test_checkpoint19*.py'))
    before={str(p.relative_to(ROOT)):sha(p) for p in sources}
    suite=unittest.defaultTestLoader.discover(str(ROOT/'tests/models'),pattern='test_checkpoint19*.py')
    log=io.StringIO();started=time.monotonic()
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    unchanged=all(sha(ROOT/name)==digest for name,digest in before.items())
    record=dict(status='passed' if result.wasSuccessful() and unchanged else 'failed',
        tests_run=result.testsRun,failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),
        tested_file_sha256=before,files_unchanged_during_tests=unchanged,
        finished_UTC=datetime.now(timezone.utc).isoformat(),wall_seconds=time.monotonic()-started,
        scope='Analytic geometry, grouped selection guards and functional prediction/serialization on real records. Deliberately invalid test payloads are not material observations.',
        model_fit_calls_in_this_test_run=0)
    (R/'checkpoint19_tests.log').write_text(log.getvalue())
    (R/'checkpoint19_test_results.json').write_text(json.dumps(record,indent=2)+'\n')
    if record['status']=='passed':
        path=R/'checkpoint19_final_model_run_manifest.json';manifest=json.loads(path.read_text())
        key='src/models/migration_barrier_predictor.py'
        manifest['prediction_interface_validation']=dict(previous_source_sha256=manifest['source_code_sha256'][key],
            validated_source_sha256=before[key],test_results_sha256=sha(R/'checkpoint19_test_results.json'),
            no_model_refit=True,scope='Strict input/metadata/numerical validation updated before final presentation; model bytes and training data unchanged.')
        manifest['source_code_sha256'][key]=before[key]
        path.write_text(json.dumps(manifest,indent=2,allow_nan=False)+'\n')
    verify();print(json.dumps({k:record[k] for k in ['status','tests_run','failures','errors','wall_seconds']},indent=2))
    if record['status']!='passed':print(log.getvalue());raise SystemExit(1)


if __name__=='__main__':main()
