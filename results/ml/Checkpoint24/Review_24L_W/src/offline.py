"""Independent CPU verification of signed bins, geometry masks, physical faults and microscope contrasts."""
import csv,json,sys,hashlib
from pathlib import Path
import numpy as np
from scipy.sparse.linalg import spsolve
import junction as j
P=Path(__file__).resolve().parents[1];R=P/'results';V=P/'witness'
def read(p):
 with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def validate(z):
 r,e,m,s,f=(float(z[k])for k in ('R','e','mesh','step','floor'))
 a=m+s+f;assert abs(a-float(z['a']))<2e-12
 bound=(e+a)/(r-a)if r>a else np.inf
 if np.isfinite(bound):assert abs(bound-float(z['conservative']))<1e-11
 expected='inadmissible'if z['admitted']!='True'else 'unresolved'if r<=11*a else 'pass'if e<.1*r-1.1*a else 'miss'
 assert expected==z.get('numeric',z['decision']),(z,expected)
def vector(p,source,archive,table,n):
 d=np.load(archive);x,y,z=(np.array(np.unravel_index(d['id'],(32,)*3))+.5)/8-2
 slot=np.hypot(np.hypot(np.maximum(abs(x)-1.5,0),np.maximum(-.25-y,0)),np.maximum(abs(z)-.125,0))<=.25
 checked=0
 for row in table:
  if row['p']!=p or int(row['upper'])!=n or row['method']not in ('direct64','coarse'):continue
  v=d['vol']*(slot if row['region']=='near'else 1)
  def rms(q):return np.sqrt(np.sum(q*q*v[:,None])/v.sum())
  a,b,h=d['high'],d['low'],d['half'];pred=d[row['method']]
  values=[rms(a),rms(pred-a),rms(a-b),rms(h-b)]
  np.testing.assert_allclose(values,[float(row[k]) for k in ['R','e','mesh','step']],rtol=1e-10,atol=1e-12)
  checked+=1
 assert checked==4
 print(source,p,n,'verified vector decisions',checked)
def main():
 if not __debug__:raise RuntimeError('Use enabled assertions')
 if (P/'INDEX.sha256').exists():
  hs=(P/'INDEX.sha256').read_text('utf8').splitlines()
  for z in hs:
   with (P/z[66:]).open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==z[:64],z
  print('verified file hashes',len(hs))
 old=read(P/'inputs/B/results/Benchmark.csv');assert len(old)==96
 for row in old:validate(row)
 for n in [128,160]:vector('D48F','archived',P/f'inputs/B/data/bins{n}.npz',old,n)
 with np.load(V/'junction.npz')as d:
  g=j.graph(partial=True);dt,dq,old=d['dt'].item(),d['dq'].item(),d['old'];A,m=j.matrix(g,dt)
  b=j.rhs(g,m,old,dq);u=spsolve(A,b)
  assert j.peak(u-d['u'])<1e-9
  for k,l in [(0,0),(1,0),(-1,1),(0,2)]:
   fn,count=j.schur(g,A,k,l);other,it=fn(b)
   assert j.peak(other-u)<1e-9
  q=j.flux(g,u)
  test=j.audit(g,u,old,dt,dq,q);assert test['pass_all']
  faults=list(j.fault(g,u,old,dt,dq));assert len(faults)==4
  print('patch local',test['local'],'loop incidence',faults[0]['incidence'],'loop law error',faults[0]['law'])
 # Independent offset pairing directly on the source rows.
 a={(v['wall'],int(v['shift_z_nm'])):v for v in read(P/'inputs/J/results/natural/Projections.csv')if v['network']=='D45R'}
 def amount(w,d):
  z=a[w,d];c,b,h=[float(z[k])for k in ('contrast','low','half')]
  return c,abs(c-b)+abs(h-b)
 cases=[]
 for i in [-25,-10,-5,0,5,10,25]:
  for k in [-25,-10,-5,0,5,10,25]:
   co,x=amount('O',i);cb,y=amount('B',k);cases.append((co-cb-x-y,i,k))
 value,i,k=min(cases)
 assert abs(value-36.31946)<1e-5 and (i,k)==(-25,25)
 print('D45R minimum, offsets, SE',value,i,k,value/3)
 if '--old' in sys.argv:return
 new=read(R/'benchmark.csv')
 for r in new:validate(r)
 for r in read(R/'factorial.csv'):validate(r)
 fixed=read(R/'nested.csv')
 for row in fixed:validate(row)
 assert len(fixed)==192
 mat=[z for z in fixed if z['selected']=='True' and z['reference']=='fix'and z['method']=='matched64']
 assert len(mat)==24 and all(z['decision']=='pass'for z in mat)
 assert len(read(R/'grain_retests.csv'))==91 and max(float(z['refined'])for z in read(R/'grain_retests.csv'))<1e-6
 print('secondary matched',len(mat),'passing regions. All 91 tighter diagnostics below limit')
 ref=json.loads((V/'replay_case.json').read_text('utf8'))
 vector(ref['case'],'new',V/'fresh_bins.npz',new,ref['grid'])
 a=read(P/'spatial_contrast.csv')
 for r in a:
  assert abs(float(r['S_O'])-float(r['S_B'])-float(r['delta_S']))<1e-9
 for r in read(R/'fresh_offsets.csv'):
  if r['regime']!='independent'or int(r['limit'])!=25:continue
  sel=[x for x in a if x['source']==r['source']and x['parent']+x['texture']==r['p']and x['clock_s']==r['t']]
  assert len(sel)==49
  low=min(np.sign(float(r['nominal']))*float(x['delta_S'])-float(x['a_O'])-float(x['a_B'])for x in sel)
  assert abs(low-float(r['margin']))<1e-8
 print('verified',len(new),'new benchmark rows and',len(a),'spatial pairs')
 print('PASS')
if __name__=='__main__':main()
