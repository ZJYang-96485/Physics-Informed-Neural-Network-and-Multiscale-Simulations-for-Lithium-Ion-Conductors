"""Predict the signed effect of wall exchange on an orientation contrast.
Run with frozen parameters and a 24I-schema coarse table filtered to 900 s.
The first orientation is labelled R, the second F, even on challenge pairs.
"""
from pathlib import Path
import json,sys
import pandas as pd
import numpy as np

K=0.9696430102077334
def features(d):
    cols=['parent','hist','texture','form','t','n','dt','ext_lag','wet_share','current_A','slot_A']
    d=d[cols].copy()
    if d.empty or d.isna().any().any() or not (d.t.eq(900)&d.n.eq(32)&d.dt.eq(5)).all():
        raise ValueError("Expected complete 32^3 forecasts with 5 s nominal step at 900 s")
    if not np.isfinite(d[cols[4:]].to_numpy(float)).all() or (d.current_A<=0).any():
        raise ValueError("Invalid coarse values or zero endpoint current")
    if not np.allclose(d.slot_A/d.current_A,d.wet_share,atol=2e-6,rtol=2e-6):
        raise ValueError("Check slot current convention")
    if not d.texture.isin(['R','F']).all() or not d.form.isin(['b','o']).all():
        raise ValueError("Binary wall conditions only")
    d['arm']=d.texture+d.form
    g=d.pivot(index=['parent','hist'],columns='arm',values=['ext_lag','wet_share'])
    if set(g.ext_lag.columns)!=set(['Rb','Ro','Fb','Fo']) or g.isna().any().any():
        raise ValueError("Missing arm")
    a=g.ext_lag
    z=pd.DataFrame(index=a.index)
    z['physics']=a.Fo-a.Ro-a.Fb+a.Rb
    z['slot_term']=.5*(a.Fb+a.Rb)*(g.wet_share.Fo-g.wet_share.Ro)
    z['slope']=K*z.physics
    return z.reset_index()

def fit(d):
    if set(d['hist'])!={'Rb'} or not d.parent.is_unique:raise ValueError("Train using one Rb row per network")
    X=d[['physics','slot_term']].to_numpy()
    s=np.sqrt(np.mean(X**2,axis=0))
    if (s<=0).any():raise ValueError("Degenerate feature")
    Z=X/s
    w=np.linalg.solve(Z.T@Z+np.eye(2),Z.T@(d['ref']-d.slope).to_numpy())
    return dict(training=sorted(d.parent),target='I, fixed exterior lag, mol/m^3 at 900 s',
                history='Rb',K=K,rms=s.tolist(),coeff=w.tolist(),lambda_sum_squares=1,
                features=['physics','slot_term'])

def predict(d,m):
    if set(d.parent)&set(m['training']):raise ValueError('Seen parent in evaluation')
    if m['K']!=K or m['features']!=['physics','slot_term']:raise ValueError('Check model version')
    return d.slope.to_numpy()+d[m['features']].to_numpy()@(np.array(m['coeff'])/m['rms'])

if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit('python -B paired.py locked_pair.json binary_900.csv new_pair_forecasts.csv')
    m=json.loads(Path(sys.argv[1]).read_bytes())
    z=features(pd.read_csv(sys.argv[2]))
    if not z.parent.str.fullmatch(r'D[1-9][0-9]*').all() or (z.parent.str[1:].astype(int)<=44).any():
        raise ValueError('Use new numbered IDs above D44. Check actual geometry lineage separately.')
    if set(z['hist'])!={'Rb','M'} or not z.groupby('parent').size().eq(2).all():
        raise ValueError('Expected both histories for every new binary pair')
    z['challenger']=predict(z,m)
    z.to_csv(sys.argv[3],mode='x',index=False,lineterminator='\n')
