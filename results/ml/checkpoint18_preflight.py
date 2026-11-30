"""Record frozen tracked files and local scientific data before CP18 authoring."""
import hashlib,json,subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUTPUT=ROOT/'results/ml/checkpoint18_input_manifest.json'
START_UTC='2026-11-30T04:59:36Z'

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1048576),b''): h.update(block)
    return h.hexdigest()

def verify():
    manifest=json.loads(OUTPUT.read_text())
    changed=[name for name,digest in manifest['frozen_files'].items() if not (ROOT/name).exists() or sha(ROOT/name)!=digest]
    if changed: raise RuntimeError('Frozen historical files changed: '+str(changed))
    return manifest

def main():
    if OUTPUT.exists():
        manifest=verify(); print('Verified existing frozen baseline:',len(manifest['frozen_files'])); return
    names=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0'))-{''}
    names.update(str(p.relative_to(ROOT)) for p in (ROOT/'data').rglob('*') if p.is_file() and not p.name.startswith('.'))
    hashes={name:sha(ROOT/name) for name in sorted(names) if (ROOT/name).is_file()}
    manifest={'checkpoint':18,'sprint_start_UTC':START_UTC,'planned_end_UTC':'2026-11-30T12:59:36Z',
        'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'git_branch':subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip(),
        'frozen_files':hashes,'source_archives':{str(p):sha(p) for p in [Path('/tmp/checkpoint17_nebDFT2k.zip')] if p.exists()},
        'restrictions':['no ML fitting','no DFT jobs','no historical modifications','no commit/push']}
    OUTPUT.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print('Frozen input hashes recorded:',len(hashes))

if __name__=='__main__': main()
