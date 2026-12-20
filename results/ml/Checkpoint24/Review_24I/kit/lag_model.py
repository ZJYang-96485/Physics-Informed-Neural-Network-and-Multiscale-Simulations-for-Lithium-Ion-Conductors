"""Fit/apply two scalar exterior-gap calibrations. Inference sees coarse inputs only."""
from pathlib import Path
import json,sys
import numpy as np
import pandas as pd

def descriptors(d):
    assert set(d.form).issubset({'b','o'})
    z=np.column_stack([(d.form=='o').astype(float),d.v0-d.v2,d.v1-d.v2])
    if not np.isfinite(z).all():raise ValueError('Nonfinite coarse descriptors')
    return z

def fit(d):
    """Four rows per network. Use only 900 s reference-history training rows."""
    assert set(d['hist'])=={'Rb'} and set(d.t)=={900} and set(d.n)=={32}
    assert d.groupby('parent').size().eq(4).all()
    z=descriptors(d);mu=z.mean(0);sd=z.std(0)
    assert (sd>0).all()
    x=d.ext_lag.to_numpy();y=d.reference.to_numpy()
    k=float((x@y)/(x@x))
    # Divide X and y by training coarse RMS. Unpenalized common multiplier.
    X=x[:,None]*np.column_stack([np.ones(len(x)),(z-mu)/sd])
    w=np.linalg.solve(X.T@X+np.diag([0.,1.,1.,1.])*np.mean(x*x),X.T@y)
    return dict(target='fixed exterior lag, mol/m^3',training=sorted(d.parent.unique()),
                fit_history='Rb',fit_seconds=900,mesh=32,slope=k,features=['open','v0-v2','v1-v2'],
                mean=mu.tolist(),std=sd.tolist(),weights=w.tolist())

def predict(d,model):
    if not d.n.eq(model['mesh']).all():raise ValueError('Need 32^3 forecasts')
    z=(descriptors(d)-model['mean'])/model['std']
    x=d.ext_lag.to_numpy()
    if not np.isfinite(x).all():raise ValueError('Check exterior lag')
    return dict(physics=x,slope=x*model['slope'],ridge=x*(model['weights'][0]+z@model['weights'][1:]),
                max_abs_standardized_feature=np.max(abs(z),axis=1))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions must be enabled')
    if len(sys.argv)!=4:raise SystemExit('python lag_model.py frozen.json Forecasts.csv new_predictions.csv')
    model=json.loads(Path(sys.argv[1]).read_text())
    d=pd.read_csv(sys.argv[2],usecols=['parent','code','hist','event','t','n','form','ext_lag','v0','v1','v2'])
    assert not d.duplicated(['code','event']).any()
    y=d[['parent','code','hist','event','t']].copy()
    y['in_training_set']=y.parent.isin(model['training'])
    for k,v in predict(d,model).items():y[k]=v
    y.to_csv(sys.argv[3],mode='x',index=False,lineterminator='\n')
