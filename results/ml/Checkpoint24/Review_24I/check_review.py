"""Run from an extracted GitHub review. Requires Python 3.11+, NumPy 2 and pandas."""
from pathlib import Path
import csv,hashlib,json,sys,subprocess,tempfile,os
root=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check():
 if not __debug__:raise RuntimeError('Enable assertions to run this check.')
 with (root/'Review_manifest.csv').open(encoding='utf8',newline='') as f: items=list(csv.DictReader(f))
 for x in items:
  p=root/x['path']
  assert p.resolve().is_relative_to(root) and p.is_file() and p.stat().st_size==int(x['bytes']) and digest(p)==x['sha256'],p
 print('Verified',len(items),'published files')
 read=lambda p:json.loads((root/p).read_text('utf8'))
 issue=read('protocol/issued.json')
 assert issue['time']<read('receipts/core33.json')['start']
 assert issue['seal'] in (root/'logs/ISSUE.txt').read_text('utf8')
 for k in ('Forecasts.csv','roster.csv','locked/issued.csv','locked/seal.json','results/Weak_issued.csv','results/Drive.csv','results/Lineage.csv','logs/ISSUE.txt'):
  assert digest(root/k)==issue['files'][k],k
 with tempfile.TemporaryDirectory() as tmp:
  dest=Path(tmp)/'score'
  subprocess.run([sys.executable,'-B','kit/prospective.py','score','locked','References900.csv',str(dest)],cwd=root,check=True,stdout=subprocess.DEVNULL)
  for p in (root/'scored').iterdir():
   if p.is_file():assert digest(dest/p.name)==digest(p),p
 print('All five score outputs regenerated from the frozen forecasts and reference intervals')
 sys.path.insert(0,str(root/'scripts'))
 import reader
 reader.checks()
 reader.measurements()
 with (root/'results/Exports.csv').open(encoding='utf8') as f:figs=list(csv.DictReader(f))
 assert len(figs)==12
 for x in figs:
  for suffix in ('pdf','svg','png'):
   assert digest(root/'figures'/(x['stem']+'.'+suffix))==x[suffix+'_sha']
 print('Verified all 12 figures in PDF, SVG and PNG')
if __name__=='__main__':check()
