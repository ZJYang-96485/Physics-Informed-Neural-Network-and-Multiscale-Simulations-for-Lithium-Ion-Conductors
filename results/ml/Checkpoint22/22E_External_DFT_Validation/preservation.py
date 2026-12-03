"""Fresh CP22E preservation audit; never executes historical checkpoint mains."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, subprocess, sys
sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
D = OUT.parent / '22D_Model_Generalization'

def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as handle:
        for block in iter(lambda: handle.read(1048576), b''):
            h.update(block)
    return h.hexdigest()

def dump(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=2, default=str, allow_nan=False) + '\n')

def initialize():
    import pandas as pd
    if (OUT / 'preservation_baseline.json').exists():
        return json.loads((OUT / 'preservation_baseline.json').read_text())
    checks, cache = [], {}
    for name in ['input_provenance_manifest.csv', 'artifact_provenance_manifest.csv']:
        for row in pd.read_csv(D / name).itertuples():
            path = ROOT / row.path
            actual = cache.setdefault(str(path), sha(path))
            checks.append(dict(registry='22D/' + name, path=row.path,
                               expected_sha256=row.sha256, actual_sha256=actual,
                               passed=actual == row.sha256))
    old = json.loads((D / 'preservation_baseline.json').read_text())
    for name, digest in old['files'].items():
        path = ROOT / name
        if str(path) not in cache:
            cache[str(path)] = sha(path) if path.is_file() else None
        actual = cache[str(path)]
        checks.append(dict(registry='22D/preservation_baseline.json', path=name,
                           expected_sha256=digest, actual_sha256=actual, passed=actual == digest))
    pd.DataFrame(checks).to_csv(OUT / 'prior_manifest_verification.csv', index=False)
    assert all(x['passed'] for x in checks), [x for x in checks if not x['passed']]
    names = set(old['files'])
    names.update(subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0'))
    names.update(str(p.relative_to(ROOT)) for p in D.rglob('*') if p.is_file()
                 and '__pycache__' not in p.parts)
    files = {}
    for name in sorted(names - {''}):
        path = ROOT / name
        if path.is_file() and not path.is_relative_to(OUT):
            files[name] = cache.get(str(path)) or sha(path)
    result = dict(started_UTC=datetime.now(timezone.utc).isoformat(),
                  git_HEAD=subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip(),
                  initial_worktree=subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True),
                  verified_manifest_checks=len(checks), files=files,
                  inherited_historical_discrepancies=old['documented_historical_discrepancies'],
                  historical_HEAD_assertions_called=False)
    assert result['git_HEAD'] == 'a3e67f8b5fa7ce976213623183a71eea762d7659'
    dump('preservation_baseline.json', result)
    return result

def verify():
    baseline = initialize()
    changes = [name for name, value in baseline['files'].items()
               if not (ROOT / name).is_file() or sha(ROOT / name) != value]
    status = subprocess.check_output(['git','status','--short','--untracked-files=all'],cwd=ROOT,text=True)
    outside = [line for line in status.splitlines() if str(OUT.relative_to(ROOT)) not in line]
    result = dict(protected_files=len(baseline['files']), changed_prior_files=changes,
                  working_tree_changes_outside_22E=outside,
                  HEAD_unchanged=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==baseline['git_HEAD'])
    dump('preservation_verification_report.json', result)
    assert not changes and not outside and result['HEAD_unchanged'], result
    return result

if __name__ == '__main__':
    print(json.dumps({k:v for k,v in initialize().items() if k not in ['files','inherited_historical_discrepancies']},indent=2))
