"""Portable audit. Execute python -I -B scripts/reader.py in the extracted release."""
from pathlib import Path
import sys,os
base=Path(__file__).resolve().parents[1];sys.path[:]=[p for p in sys.path if Path(p or '.').resolve()!=base/'scripts']
import hashlib,json,subprocess,tempfile
import numpy as np,pandas as pd
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(k):return pd.read_csv(base/'results'/k)
def verify():
 assert __debug__
 for p in (base/'protocol').glob('*.sha256'):
  assert sha(p.with_suffix('.json'))==p.read_text().strip()
 seal=base/'locked/seal.json';k=json.loads(seal.read_bytes())
 assert len(k['predictions'])==387 and sha(seal)==seal.with_suffix('.sha256').read_text().strip() and k['original_sha256']==json.loads((base/'protocol/issued.json').read_bytes())['seal'] and k['original_sha256'] in (base/'logs/ISSUE.txt').read_text()
 for key,h in k['predictions'].items():
  if key.endswith('.csv'):assert sha(base/key)==h
 for key,h in json.loads((base/'protocol/cell_issue.json').read_bytes())['files'].items():
  if key.startswith('results/'):assert sha(base/key)==h,key
 a=load('primary/Certificates.csv').query('registered')
 assert len(a)==540 and len(a[a.panel=='M'])==480 and a.admitted.all() and a.code.nunique()==108 and not a.duplicated(['code','t']).any()
 assert a.initial.sum()==494
 assert len(load('extension/Certificates.csv'))==80
 with tempfile.TemporaryDirectory() as w:
  out=Path(w)/'fresh.csv'
  subprocess.run([sys.executable,'-I','-B',str(base/'kit/paired.py'),str(base/'kit/locked_pair.json'),str(base/'forecasts/binary_900.csv'),str(out)],check=True,cwd=w)
  assert sha(out)==sha(base/'forecasts/issued_pair.csv')
 print('Issued tables and all 24 paired predictions reproduced. 480 primary states and 60 W states admitted.')
 x=load('primary/Levels.csv').query("t==900 and panel=='M'").copy()
 x['arm']=x.texture+x.form
 d=load('primary/Mechanism.csv').query("hist!='W'").set_index(['parent','hist']).sort_index()
 z=x.pivot(index=['parent','hist'],columns='arm',values='ext_lag')
 assert np.allclose(z.Fo-z.Ro-z.Fb+z.Rb,d.reference)
 assert np.allclose(x.groupby(['parent','hist']).ext_lag_a.sum(),d.a)
 for key,r in d.groupby(['cohort','hist']):
  q=load('primary/Decision.csv')
  q=q[(q.cohort==key[0])&(q['hist']==key[1])&(q.t==900)&(q.target=='ext_lag')]
  assert len(r)==6 and q.query("task=='level' and model=='slope'").pass_history.item()
  for mode in ['direct','slope']:
   b=r.coarse if mode=='direct' else r.slope
   gain=lambda y:abs(b-y)-abs(r.candidate-y)
   k1=q.query("model=='candidate' and baseline==@mode").iloc[0]
   assert np.isclose(gain(r.reference).mean(),k1.gain)
   assert np.isclose(np.minimum(gain(r.reference+r.a),gain(r.reference-r.a)).mean(),k1.worst)
   assert (gain(r.reference)>0).sum()==k1.wins and not k1.pass_history
  print(key,'resolved',r.resolved.sum(),'exterior hits',r.ext_hit.sum(),'slot hits',r.slot_hit.sum())
 a=load('primary/Fields.csv')
 assert np.allclose(a.abs_rms**2,a.x_rmse**2+a.y_rmse**2+a.z_rmse**2)
 assert np.allclose(a.conservative_upper,(a.abs_rms+a.allow)/(a.ref_rms-a.allow))
 assert a.resolved.all() and not a.query("region=='all' and t==900 and model!='zero'").upper10.any()
 assert load('primary/Damping.csv').query("region=='all' and t==900").clear.all()
 assert not load('Refinement.csv').resolved_192.any()
 assert len(load('Cell_integral.csv'))==53
 assert len(load('Reference.csv'))==21
 v=load('Reference_effects.csv')
 assert (v.t_neg>0).all() and (v.t80<0).all() and len(v)==7
 p=load('natural/Precision.csv').query("texture=='R'")
 assert p.groupby('wall').robust25.sum().to_dict()=={'B':6,'O':2}
 for r in load('Exports.csv').itertuples():
  for k in ('pdf','png','svg'):assert sha(base/'figures'/f'{r.stem}.{k}')==getattr(r,k+'_sha')
 print('Validated scalar decisions, vector decomposition, wall damping, imaging requirements, reference warnings and 48 exports.')
if __name__=='__main__':verify()
