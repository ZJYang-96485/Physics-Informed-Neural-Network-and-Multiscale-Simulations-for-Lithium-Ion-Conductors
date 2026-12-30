"""Check production hashes and summarize physical values separately from calibrated predictions."""
from pathlib import Path
import json,hashlib,sys
import pandas as pd
import numpy as np
P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def raw(src,out):
 anchors=[read(p)for p in sorted((src/'anchors').glob('*.json'))]
 assert len(anchors)==48
 pd.DataFrame(anchors).to_csv(out/'anchors.csv',index=False)
 print('anchor maxima',max(y['max_lag_error']for y in anchors),max(y['max_modes_error']for y in anchors))
 z={};table=[]
 for a in ['FB','FO','RB','RO']:
  s=src/f'syn/48_{a}_coupled_48_0_1_A_0.npz'
  d=read(s.with_suffix('.json'))
  with np.load(s)as q:
   for k,v in enumerate(('load','zero','two')):
    f=q[v]
    if not z:z['facets']=f[:,:5]
    assert np.array_equal(f[:,:5],z['facets'])
    z[a+'_'+v]=f[:,5:]
    table.append(dict(arm=a,snapshot=v,**d['events'][2+k]))
 pd.DataFrame(table).to_csv(out/'maps.csv',index=False)
 np.savez_compressed(out/'facets.npz',**z)
 ref=out/'reference';ref.mkdir(exist_ok=True)
 for h in 'AB':
  path=src/f'syn/48_FB_coupled_32_0_1_{h}_0.json'
  (ref/(h+'.json')).write_bytes(path.read_bytes())
def reduce(out):
 rows=[];tabs=[];inp=read(P/'causal.json')
 for f in sorted((P/'solutions').glob('*.json')):
  m=read(f);q=f.with_suffix('.npz');assert sha(q)==m['sha']
  assert all(sha(P/k)==v for k,v in m['source'].items())
  assert m['count']==36 and m['forcing']==inp['forcing']
  with np.load(q)as z:
   a=z['events'].reshape(36,10,7)
   assert np.isfinite(a).all() and np.isfinite(z['excess']).all()
   assert np.array_equal(a[:,0,0],np.arange(1,37))
   assert np.max(abs(a[:,4:,2]-[0,2,10,30,60,120]))<1.e-6
   assert z['offsets'][-1]==z['excess'].size
   assert str(z['forcing'])==inp['forcing']
  u=m['audit'];b={k:m[k]for k in ('tag','law','arm','n','d')}
  assert max(u[k]for k in 'local sheet jump law kinetic inventory integral'.split())<1e-6
  assert max(u['balance'],u['rate'])<.001 and u['low']>=-1e-7 and u['high']<=1+1e-7
  h=a[:,5,3]-a[:,9,3]
  u['law_residual']=u.pop('law')
  rows.append(dict(**b,**u,D25_36_mV=h[24:].mean(),sha256=m['sha']))
  for i in range(36):
   tabs.append(dict(**b,pulse=i+1,D_mV=h[i],Y30_mV=a[i,5,3]-a[i,7,3],loaded_excess_mV=a[i,3,3],first_zero_excess_mV=a[i,4,3],loaded_lag_mol_m3=a[i,3,4],zero_lag_mol_m3=a[i,4,4],zero_min_A_m2=a[i,4,5],zero_max_A_m2=a[i,4,6]))
 d=pd.DataFrame(rows);assert len(d)==112
 d.to_csv(out/'numerics.csv',index=False)
 pd.DataFrame(tabs).to_csv(out/'physical.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
 print(d.groupby(['tag','law']).D25_36_mV.mean().unstack().round(7))
 print('low',d.low.min(), 'steps',d.steps.sum(),'rejects',d.rejected.sum())
 print(d.select_dtypes('number').max())
if __name__=='__main__':
 out=Path(sys.argv[1])if len(sys.argv)>1 else P
 out.mkdir(exist_ok=True,parents=True)
 reduce(out)
 if len(sys.argv)>2:raw(Path(sys.argv[2]),out)
