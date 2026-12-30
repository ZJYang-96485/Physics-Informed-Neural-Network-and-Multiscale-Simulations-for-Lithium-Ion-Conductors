"""Read-only Windows replay. Omit all arguments for the compact table audit."""
import sys,os,subprocess as sp,json,hashlib,argparse
from pathlib import Path
root=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(*args):
 print('Checking',args[0],flush=True)
 sp.run([sys.executable,'-B',*map(str,args)],cwd=root,check=True)
def main():
 if not __debug__:raise RuntimeError('Requires assertions')
 for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[k]='1'
 os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',PYTHONIOENCODING='utf-8')
 q=argparse.ArgumentParser()
 for k in ('legacy','parquet','books'):q.add_argument('--'+k,type=Path)
 a=q.parse_args()
 assert all(vars(a).values()) or not any(vars(a).values())
 manifest=root/'SHA256SUMS.txt'
 if manifest.exists():
  for line in manifest.read_text('utf8').splitlines():
   p=root/line[66:]
   assert p.resolve().is_relative_to(root) and sha(p)==line[:64],line
  print('Package manifest verified',flush=True)
 lock=json.loads((root/'lock.json').read_bytes())
 for name,h in lock['locked'].items():assert sha(root/name)==h
 run('physics/paired.py')
 run('scoring/test_signals.py')
 run('scoring/verify_scores.py','--out','scoring/final')
 run('cell/verify.py','--review')
 if a.legacy:
  legacy=a.legacy.resolve();parquet=a.parquet.resolve();books=a.books.resolve()
  assert sha(legacy/'SHA256SUMS.txt')==lock['reference']
  assert (root/'physics/solutions').is_dir(),'Use the reproduction bundle'
  for p in (root/'physics/solutions').glob('*.json'):
   m=json.loads(p.read_bytes())
   assert m['sha']==sha(p.with_suffix('.npz'))
   assert all(sha(root/'physics'/k)==v for k,v in m['source'].items())
  assert len(list((root/'physics/solutions').glob('*.json')))==112
  os.environ['N24_ROOT']=str(legacy);os.environ['O24_STORE']=str(root/'physics/solutions')
  run('-c',"import sys;sys.path.insert(0,'physics');from kinetics import manufactured;print('Two-face check',len(manufactured()['events']))")
  for hist in 'AB':run('physics/independent.py','physics/reference/'+hist+'.json')
  run('electrode/erun.py','replay',parquet,'electrode')
  run('scoring/verify_scores.py','--out','scoring/final','--parquet',parquet,'--bundle','electrode')
  run('cell/verify.py','--books',books)
 print('PASS', 'independent D48 pair and native electrode and terminal replay'if a.legacy else 'portable table audit',flush=True)
if __name__=='__main__':main()
