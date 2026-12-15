"""Verify only the reduced NPZ files, independent of simulation histories and model code."""
import numpy as np
from pathlib import Path
def audit(p):
 with np.load(p,allow_pickle=False) as f:
  def get(*keys): return [f[k] for k in keys]
  lab,inc,q,z,sheet,flow,beta,gb,tracewall,u=get('labels','F','face_flow','trace','sheet','sheet_current','beta','gb_faces','wall','half_jump')
  h=1/len(lab);D=np.zeros(len(z))
  np.add.at(D,inc.ravel(),q.ravel())
  np.add.at(D,sheet[:,0],-flow);np.add.at(D,sheet[:,1],flow)
  D-=f['external']
  J=np.column_stack(get('Jx','Jy','Jz'))
  vector=(q[:,1::2]-q[:,::2])/(2*h*h)
  a,b=f['adj'][gb].T
  assert (a>=0).all() and (b>=0).all()
  i=(inc[a,:]==gb[:,None]).argmax(1);j=(inc[b,:]==gb[:,None]).argmax(1)
  assert np.all(inc[a,i]==gb) and np.all(inc[b,j]==gb)
  test={'flow_balance':D,'sheet_law':flow+(np.diff(z[sheet],axis=1).ravel()*f['tau']),
        'wall_trace':tracewall-z[inc]-u,'half_law':beta[inc]*q/(2*h*h)-u,
        'jump':tracewall[a,i]-tracewall[b,j]-f['gb_jump'],
        'through':.5*(q[a,i]-q[b,j])-f['gb_through_current'],
        'contact_law':f['gb_jump']-beta[gb]*f['gb_through_current']/h**2,
        'exchange':f['external']-f['access']*f['Bi']*(z-1)*h*h,
        'J':J-vector,'magnitude':np.linalg.norm(J,axis=1)-f['Jmag'],'mean':f['c'].mean()-.5}
  return {k:float(np.max(abs(v))) for k,v in test.items()}
if __name__=='__main__':
 import pandas as pd
 base=Path(__file__).resolve().parents[1]
 df=pd.DataFrame([dict(filename=p.name,**audit(p)) for p in sorted((base/'fields').glob('*.npz'))])
 print(df.iloc[:,1:].max())
 assert len(df)==4 and df.iloc[:,1:].values.max()<1.e-10
 df.to_csv(base/'data/field_independent.csv',index=False)

