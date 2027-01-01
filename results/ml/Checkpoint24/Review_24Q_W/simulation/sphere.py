"""Equal area/volume-ratio sphere. Positive mA leaves solid. No fit to electrode voltage."""
import numpy as np
from scipy.optimize import brentq
from functools import lru_cache
VP=4.866523462787968e-17
A0=7.484315843209741e-11
SLOT=1.4978108850165544e-11
F=96485.33212;C=63104.;V=np.pi*.009**2*74e-6*.77*.92
x0=.7949617296261753;B=2*8.31446261815324*298.15/F
@lru_cache(None)
def roots(m):return np.array([brentq(lambda x:np.tan(x)-x,i*np.pi,(i+.5)*np.pi-1e-9)for i in range(1,m+1)])
@lru_cache(None)
def predict(wall,hist,step=.5,m=256):
 assert wall in 'BO' and hist in 'AB' and step in (.25,.5)
 area=A0+SLOT*(wall=='O');radius=3*VP/area;w=4e-15/radius**2
 tau=1/(w*roots(m)**2);weights=2*tau/3
 tail=1/(15*w)-weights.sum()
 z=np.zeros(m);q=0.;events=[];b=step/(step+tau)
 def one(t,I):
  lag=z@weights+tail*I/(V*F*C);x=x0-q-lag
  assert 0<x<1
  j=I*VP/(V*area)
  y=4000+1000*(x0-x+B*np.arcsinh(j/(4*np.sqrt(x*(1-x)))))
  return dict(event=t,mV=y,lag=lag*C,I_A=I,qfrac=q,particle_A=I*VP/V,mean_j=j,surface_mol_m3=x*C)
 for k in range(1,int(360/step)+1):
  t=k*step
  I=.0005 if 180<t<=240 else 0. if t>240 else .001 if (t<=90)==(hist=='A') else .00025
  v=I/(V*F*C);z+=b*(v-z);q+=step*v
  if t in (90,180,240,242,250,270,300,360):events.append(one(t,I))
  if t==240:events.append(one('zero',0.))
 assert abs(q-.1425/(F*C*V))<1e-12
 return events
