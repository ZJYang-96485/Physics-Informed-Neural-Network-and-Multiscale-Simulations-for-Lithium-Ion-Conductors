"""Synthetic examples only. No observations or real forecasts are read."""
from pathlib import Path
import json,tempfile,subprocess,sys
import numpy as np
import pandas as pd
from itertools import product
from paired import features,predict
if not __debug__:raise RuntimeError('Enable assertions')
s=Path(__file__).resolve().parent
m=json.loads((s/'locked_pair.json').read_bytes())
rows=[]
for hist,tex,wall in product(('Rb','M'),('F','R'),('b','o')):
    k=1. if hist=='Rb' else .96
    l=k*{('R','b'):3400,('R','o'):2700,('F','b'):3000,('F','o'):2500}[tex,wall]
    f=(.13 if tex=='F' else .16) if wall=='o' else 0.
    rows.append(dict(parent='D9999',hist=hist,texture=tex,form=wall,t=900,n=32,dt=5,
                     ext_lag=l,wet_share=f,current_A=1e-10,slot_A=f*1.e-10))
d=pd.DataFrame(rows)
expected=predict(features(d),m)
assert np.allclose(expected,-predict(features(d.assign(texture=d.texture.map({'R':'F','F':'R'}))),m))
for bad in (d.iloc[:-1],pd.concat([d,d]),d.assign(n=128),d.assign(form='p'),d.assign(current_A=0),d.assign(parent='D34')):
    try:predict(features(bad),m)
    except ValueError:continue
    raise AssertionError('Accepted invalid fixture')
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)
    d.to_csv(p/'x.csv',index=False)
    subprocess.run([sys.executable,'-B',s/'paired.py',s/'locked_pair.json',p/'x.csv',p/'y.csv'],check=True,cwd=p)
    assert np.allclose(pd.read_csv(p/'y.csv').challenger,expected)
print('Synthetic input checks, command-line prediction and orientation symmetry passed')
