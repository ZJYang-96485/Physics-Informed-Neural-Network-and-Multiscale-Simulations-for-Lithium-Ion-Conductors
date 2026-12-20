from pathlib import Path
import csv,hashlib,sys,runpy
root=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Run without -O so the assertions execute')
with (root/'Review_manifest.csv').open(encoding='utf8',newline='') as f:
    entries=list(csv.DictReader(f))
for r in entries:
    p=(root/r['path']).resolve()
    assert p.is_relative_to(root) and p.stat().st_size==int(r['bytes']),r['path']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],r['path']
print('Verified',len(entries),'files')
runpy.run_path(str(root/'scripts/reader.py'),run_name='__main__')
