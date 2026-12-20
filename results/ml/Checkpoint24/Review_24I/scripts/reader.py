"""Portable independent checks against issued tables. Requires Python, pandas, NumPy 2."""
from pathlib import Path
import pandas as pd,numpy as np,json,hashlib
F=Path(__file__).resolve().parents[1];R=F/'results'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf8'))
def checks():
 seal=sha(F/'locked/seal.json')
 assert seal==read(F/'protocol/issued.json')['seal']==read(F/'scored/score_inputs.json')['seal']
 assert sha(F/'References900.csv')==read(F/'scored/score_inputs.json')['references']
 a=read(F/'locked/seal.json')
 for path,k in [('locked/issued.csv','predictions'),('Forecasts.csv','source'),('roster.csv','roster'),('kit/tables/frozen.json','model'),('kit/lag_model.py','inference'),('kit/prospective.py','script')]:assert sha(F/path)==a[k]
 for p in ['plan','issued','eligibility','NCA_design','NCA_predictions','extension','recovery','mechanism','continuation','projection','pretest','baseline']:
  f=F/'protocol'/(p+'.json');assert sha(f)==f.with_suffix('.sha256').read_text().strip()
 for p in (F/'receipts').glob('*.json'):
  x=read(p)
  if x['start']>=read(F/'protocol/issued.json')['time']:assert x['seal']==seal
 for p,h in read(F/'protocol/NCA_predictions.json')['files'].items():
  if p.startswith(('results/','protocol/')):assert sha(F/p)==h,p
 levels=pd.read_csv(R/'Levels.csv')
 u=levels[(levels.group!='weak')|(levels.form=='p')]
 assert u.code.nunique()==120 and u.parent.nunique()==12 and len(u)==600 and u.admitted.sum()==598
 assert len(u[~u.admitted & (u.t>100)])==0
 x=pd.read_csv(F/'locked/issued.csv');r=pd.read_csv(F/'References900.csv');assert r.admitted.eq(1).all() and len(r)==96
 d=r.merge(x,on=['parent','cohort','hist','form','texture','t'],validate='one_to_one')
 assert len(d)==96
 d['rad']=abs(d.high-d.low)+abs(d.half-d.low)
 by=pd.read_csv(F/'scored/by_history.csv')
 for s in by.itertuples():
  q=d[(d.cohort==s.cohort)&(d['hist']==s.hist)].copy()
  if s.kind=='interaction':
   w=q.texture.map({'F':1,'R':-1})*q.form.map({'o':1,'b':-1})
   cols=['high','ridge','slope','physics']
   a=q[cols].mul(w,axis=0).groupby(q.parent).sum()
   a['rad']=q.groupby('parent').rad.sum();q=a.reset_index()
  g=lambda y:abs(q[s.baseline]-y)-abs(q[s.challenger]-y)
  gain=g(q.high).groupby(q.parent).mean();worst=np.minimum(g(q.high-q.rad),g(q.high+q.rad)).groupby(q.parent).mean()
  assert len(gain)==6 and (gain>0).sum()==s.parent_wins
  assert abs(gain.mean()-s.gain)<1e-8 and abs(worst.mean()-s.gain_floor)<1e-8
  assert (gain.mean()>0 and worst.mean()>0 and s.parent_wins>=5)==(s.status=='pass')
 p=pd.read_csv(R/'Persistence.csv');p=p[p.effect.isin(['history_B','history_O'])]
 assert len(p)==48 and p.resolved_900.all() and p.decay_within.all() and p.inventory.max()<1e-6
 assert np.allclose(p.persistence,p.rms_900/p.rms_800) and np.all(p.rms_900>p.J_allow_900)
 q=pd.read_csv(R/'Quarter.csv').query("t==900 and quantity=='ext_lag'")
 assert len(q)==24 and np.allclose(q.C,q.P-.75*q.B-.25*q.O) and np.allclose(q.f,(q.P-q.B)/(q.O-q.B)) and np.all(q.C+q.C_a<0)
 tr=pd.read_csv(R/'Trace_health.csv');assert tr.valid.all() and len(tr)==600
 recovery=pd.read_csv(R/'Recovered_digests.csv');assert len(recovery)==15 and recovery.equal.all()
 print('Verified',seal,'| 120 trajectories, 598/600 states, 24 matched score tests, 48 resolved history differences, 24 quarter-wall comparisons')
def measurements():
 d=pd.read_csv(R/'NCA_measured.csv');p=pd.read_csv(R/'NCA_forecasts.csv')
 m=p.merge(d,on=['id','t'],suffixes=('_p','_o'),validate='many_to_one')
 scores=pd.read_csv(R/'NCA_scores.csv')
 assert len(m)==8400 and m.id.nunique()==35
 for s in scores.itertuples():
  a=m[(m.id==s.id)&(m.model==s.model)&(m.t<=s.stop)]
  for k,u in [('V',1000),('I',1),('Q',1000)]:
   y=(a[k+'_p']-a[k+'_o'])*u
   for h,v in [('MAE',abs(y)),('bias',y)]:
    assert abs(np.trapezoid(v,a.t)/(s.stop-10)-getattr(s,k+'_'+h))<1e-7
 assert pd.read_csv(R/'MJ1_pairs.csv').groupby('offset_Ah').win.sum().tolist()==[67,0,0]
 hist=pd.read_csv(R/'Native_charging.csv.gz',float_precision='round_trip')
 s=pd.read_csv(R/'Cell_qualification.csv').set_index('tag')
 for tag,z in hist.groupby('tag'):
  t=z.t_s.to_numpy();i=z.I_A.to_numpy()
  q=np.r_[0,np.cumsum((i[1:]+i[:-1])*np.diff(t)/7200)]
  assert abs(np.interp(900,t,q)-2.5)<1e-5 and abs(np.interp(.7*5.153198326,q,t)-s.loc[tag,'t80_s'])<1e-5
 assert hist.tag.nunique()==21
 print('Verified conditional 3C scores, historical MJ1 outcomes and first passage for 21 native simulated traces')
if __name__=='__main__':checks();measurements()
