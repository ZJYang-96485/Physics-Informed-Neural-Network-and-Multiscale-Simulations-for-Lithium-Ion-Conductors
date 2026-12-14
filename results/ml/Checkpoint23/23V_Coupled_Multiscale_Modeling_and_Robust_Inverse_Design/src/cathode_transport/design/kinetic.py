"""Unwrap periodic fractional increments and guard the observable boundary."""
import numpy as np
from ..fields.transfer import md_tensor
def relative(x,cell,Z):
    steps=np.diff(x,axis=0)@np.linalg.inv(cell)
    steps-=np.rint(steps)
    assert np.max(abs(steps))<.35
    delta=np.concatenate([np.zeros_like(x[:1]),np.cumsum(steps@cell,axis=0)])
    m=np.where(Z==27,58.933,15.999)
    host=np.average(delta[:,Z!=3],axis=1,weights=m[Z!=3])
    return delta[:,Z==3]-host[:,None],host
def tensors(dx,lag):
    delta=dx[lag:]-dx[:-lag]
    summed=delta.sum(1)
    return (np.einsum('tij,tik->jk',delta,delta)/(len(delta)*delta.shape[1]),summed.T@summed/(len(delta)*delta.shape[1]))
def transfer(tensor,kind,state,T,x,source,validation,correlations,uncertainty):
    if not all(validation.get(k,False) for k in ['potential','multiple_hops','time_plateau','independent_replicas','stable_host']):raise ValueError('unqualified MD')
    if not (T>0 and 0<=x<=1 and correlations and source and uncertainty):raise ValueError('missing state')
    return md_tensor(tensor,kind,source,f'{state} at {T} K x={x} '+correlations,uncertainty)

