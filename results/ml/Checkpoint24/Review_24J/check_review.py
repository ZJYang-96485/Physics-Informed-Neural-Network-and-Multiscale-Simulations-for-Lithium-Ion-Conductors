"""Verify the published 24J review in an extracted directory. Requires NumPy 2 and pandas."""
from pathlib import Path
import csv,hashlib,sys,subprocess,json
import numpy as np
import pandas as pd
if not __debug__: raise RuntimeError('Enable Python assertions')
root=Path(__file__).resolve().parent
def read(k):
    return pd.read_csv(root/'results'/(k+'.csv'))
with (root/'Review_manifest.csv').open(encoding='utf8',newline='') as f:
    manifest=list(csv.DictReader(f))
assert len(set(r['file']for r in manifest))==len(manifest)
for r in manifest:
    p=(root/r['file']).resolve()
    assert root in p.parents and p.stat().st_size==int(r['bytes']),p
    assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],p
print('Verified',len(manifest),'files',flush=True)
subprocess.run([sys.executable,'-I','-B',str(root/'scripts/reader.py')],check=True)
# Reconstruct changes of the full signed response from its stored native RMS values.
d=read('primary/Native')
d=d[(d.region=='all')&(d.t==900)]
a=d.pivot(index=['cohort','parent','texture','hist'],columns='effect',values=['rms','j_allow'])
drop=a.rms.B-a.rms.O
assert (drop>a.j_allow.B+a.j_allow.O).all()
pct=(100*drop/a.rms.B).groupby(level=['cohort','hist']).median()
assert np.allclose(pct.loc[[('natural','M'),('mechanism','M'),('natural','W')]],[31.096842,30.496777,32.495695],atol=1e-5)
print('Recomputed reductions in the RMS history response',pct.to_dict())
# Recheck scalar gains directly from the issued levels and admitted arms.
x=read('primary/Levels').query("registered and t==900 and panel=='M'")
y=pd.read_csv(root/'forecasts/Forecasts.csv').query("t==900 and hist!='W'")
z=x.merge(y[['code','ext_lag','slope']],on='code',suffixes=('','_32'),validate='one_to_one')
assert len(z)==96
for g,v in z.groupby(['cohort','hist']):
    e=abs(v.ext_lag_32-v.ext_lag)-abs(v.slope-v.ext_lag)
    agg=e.groupby(v.parent).mean()
    assert len(agg)==6 and (agg>0).all()
    u=v.ext_lag-v.ext_lag_a
    w=v.ext_lag+v.ext_lag_a
    worst=np.minimum(abs(v.ext_lag_32-u)-abs(v.slope-u),abs(v.ext_lag_32-w)-abs(v.slope-w))
    assert worst.mean()>0
    print(g,'mean level gain and conservative gain',round(e.mean(),3),round(worst.mean(),3))
# Held time series are checked against all 106 through-900 s rows.
obs=read('held_measured')
pred=read('Issued_charge')
scores=read('Cell_scores').query('stop==900').set_index(['id','model'])
assert len(scores)==106 and obs.id.nunique()==53
for (key,m),r in scores.iterrows():
    p=pred[(pred.id==key)&(pred.model==m)&pred.t.between(10,900)].set_index('t')
    q=obs[(obs.id==key)&obs.t.between(10,900)].set_index('t')
    assert p.index.equals(q.index) and len(p)==90
    for k,factor in [('V',1000),('I',1),('Q',1000)]:
        mae=np.trapezoid(abs(p[k]-q[k]),p.index)*factor/890
        assert np.isclose(mae,r[k+'_MAE'],atol=1e-8)
    assert np.isclose(1000*(p.Q.iloc[-1]-q.Q.iloc[-1]),r.err900_mAh,atol=1e-8)
print('Verified 53 held files, 106 model scores and the 900 s charge errors.')
