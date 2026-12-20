"""Run with the Python standard library from a compact extraction or the original run."""
from pathlib import Path
import csv,io,gzip,hashlib,statistics,json
def load(t):
 p=root/'results'/t
 with (gzip.open(p,'rt',encoding='utf-8-sig') if p.suffix=='.gz' else p.open(encoding='utf-8-sig')) as f:return list(csv.DictReader(f))
def verify():
 k=root/'protocol/issued.json';h=hashlib.sha256(k.read_bytes()).hexdigest()
 assert h==k.with_suffix('.sha256').read_text().strip()=='80726f5caf0fb3e6029809450126a5288dbfadc1fbeddbba148cee54127bc2c9'
 data={f:v for f,v in json.loads(k.read_text())['files'].items() if f.startswith(('protocol/','results/'))}
 assert len(data)==6
 for path,v in data.items():assert hashlib.sha256((root/path).read_bytes()).hexdigest()==v,path
 print('Frozen forecasts, split, calibration and plan verified',h[:14])
def coverage():
 a=[r for r in load('Certificates.csv') if r['phase']=='W']
 assert len(a)==504 and sum(r['initial']=='True' for r in a)==453
 for key in ('early','equal','deadline'):
  sel=[r for r in a if r['event']==key and r['group']=='base']
  print(key,len(sel),sum(r['initial']=='True' for r in sel),sum(r['qualified']=='True' for r in sel))
 assert sum(r['qualified']=='True' for r in a)==479
def score():
 y=load('Contrasts.csv.gz');p=load('Performance.csv.gz')
 print('Test             n     Coarse    Scaled     Gain limits')
 for name in ['level','level-N1','wall-Hb','wall-Ho','wall-N1','texture-Rb','texture-N1']:
  def keep(t):return t['set']=='qualified' and t['event']=='deadline' and t['contrast']==name and t['target']=='raw_rms'
  rows=[r for r in y if keep(r) and r['admit']=='True']
  ids=sorted(set(t['parent'] for t in rows));assert len(ids)==6
  agg=lambda f:statistics.mean(statistics.mean(f(r) for r in rows if r['parent']==b) for b in ids)
  def err(r,m):return abs(float(r[m])-float(r['truth']))
  coarse=agg(lambda r:err(r,'coarse'));scaled=agg(lambda r:err(r,'gain'))
  w=next(r for r in p if keep(r) and r['model']=='gain')
  assert abs(scaled-float(w['MAE']))<1e-10
  assert abs(coarse-scaled-float(w['vs_coarse']))<1e-10
  print('%-14s %3d   %.5f   %.5f   [%+.5f,%+.5f]'%(name,len(rows),coarse,scaled,float(w['lower']),float(w['upper'])))
def physics():
 d=load('Plane.csv');m=load('Plane_moves.csv')
 for t in ['cut','stair']:
  a=[r for r in d if r['method']==t and r['mode']=='transient']
  b=[r for r in m if r['method']==t and r['mode']=='transient']
  print(t,'transient analytic',sum(r['analytical_pass']=='True' for r in a),'of',len(a),'joint movement',sum(r['accuracy']=='True' and min(float(r['hot']),float(r['cold']))>=.5 and float(r['hot_move'])<.1 for r in b),'of',len(b))
 print('Maximum signed identity residual',max(max(abs(float(r['err1'])),abs(float(r['err2']))) for r in load('Identities.csv')))
def cells():
 a=load('Current_windows.csv')
 for label in ['native','common','shared900']:
  print(label,'empirical and particle MAE in A',*[round(statistics.mean(float(r['MAE_A']) for r in a if r['window']==label and r['model']==m),5) for m in ['rate','particle']])
 print('Ideal duration in s',.7*5.153198326/10*3600)
def path():
 global root
 here=Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
 root=next(p for p in (here,*here.parents) if (p/'protocol/issued.json').is_file())
path()
if __name__=='__main__':
 if not __debug__:raise SystemExit("Run Python without -O for these checks.")
 entries=list(csv.DictReader(io.StringIO((root/'Review_manifest.csv').read_text(encoding='utf8'))))
 for meta in entries:
  b=(root/meta['path']).read_bytes()
  assert len(b)==int(meta['bytes']) and hashlib.sha256(b).hexdigest()==meta['sha256'],meta['path']
 print('Verified',len(entries),'files')
 verify();coverage();score();physics();cells()
