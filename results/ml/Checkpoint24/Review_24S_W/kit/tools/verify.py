"""Read-only kit and historical manifest audit. No solver or campaign started."""
import argparse,hashlib,json,sys
from pathlib import Path
import space_guard
ROOT=Path(__file__).resolve().parents[1]

def check(ok,msg):
    if not ok: raise ValueError(msg)

def sha(path):
    b=hashlib.sha256()
    with path.open('rb') as reader:
        for block in iter(lambda:reader.read(512*1024),b''):b.update(block)
    return b.hexdigest()

def manifest(root,expected=None):
    root=root.resolve()
    f=root/'SHA256SUMS.txt'
    if expected:check(sha(f)==expected['sha256'],f'Wrong manifest bytes in {root}')
    seen=set()
    for line in f.read_text(encoding='utf8').splitlines():
        digest,name=line.split('  ',1)
        target=(root/name).resolve()
        check(target.is_relative_to(root) and target not in seen,'Bad or repeated path '+name)
        check(sha(target)==digest,'Byte mismatch '+name)
        seen.add(target)
    if expected:check(len(seen)==expected['count'],'Count mismatch')
    return len(seen)

def pin_solver(q):
    spec=json.loads((ROOT/'inputs.json').read_text('utf-8'))
    for k,h in spec['solver'].items():
        check(sha(q/k)==h,'24Q solver or data changed '+k)
    return q.resolve()/'ebsd'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--q',type=Path);p.add_argument('--r',type=Path)
    a=p.parse_args()
    check(__debug__ and sys.version_info>=(3,10),'Use Python 3.10+ without -O')
    print('Kit files OK',manifest(ROOT))
    print(space_guard.self_test()['status'],'synthetic only')
    expected=json.loads((ROOT/'inputs.json').read_text('utf8'))['manifests']
    for k,path in [('24Q',a.q),('24R',a.r)]:
        print(k, 'not checked' if path is None else str(manifest(path,expected[k]))+' entries match pinned manifest')
    print('No live resource check. Use space_guard.py on the Windows laptop.')
if __name__=='__main__':main()
