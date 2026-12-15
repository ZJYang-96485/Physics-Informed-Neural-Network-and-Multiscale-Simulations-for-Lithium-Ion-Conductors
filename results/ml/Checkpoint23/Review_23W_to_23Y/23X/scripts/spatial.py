from core import *
import numpy as np,pandas as pd,zipfile,io
from scipy.ndimage import distance_transform_edt as edt,label
from scipy.linalg import solve_banded
t0=time.time();a0=time.process_time();p=B/'xu/source.zip';lock=L/'Optical_lock.json';a=pd.read_csv(D/'Xu_inventory.csv')
assert read(lock)['source']==sha(p)
with zipfile.ZipFile(p) as z:
 def arr(i):return np.loadtxt(z.read(a.file.iloc[i]).splitlines(),delimiter=',' if i!=11 else None,skiprows=int(i==11))
 t,v,i,_=arr(11).T
 mins=np.array([10,19.67,32,48])
 maps=np.stack([arr(j) for j in range(12,16)])
 dev=np.stack([arr(j) for j in [9,6,7,8]])
 optical=arr(10)
g=i>.05*i[t<1500].max();start=np.where(g)[0][0];stop=start+np.where(~g[start:])[0][0];t=t-t[start];off=t[stop]
assert np.max(np.abs(i[(t>=off)&(t<=48*60)]))<1e-8
def calc(y,m,stage):
 l,n=label(y[0]!=0);mask=l==np.argmax(np.bincount(l.ravel())[1:])+1
 assert np.all((y!=0)==(y[0]!=0)) # 2 isolated singletons remain outside the locked largest component
 d=edt(mask);d/=d.max();z=[]
 for r,c in [(.25,.60),(.15,.70),(.35,.50)]:
  core=d>=c;rim=mask&(d<=r)
  for j,b in enumerate(y):
   z.append(dict(cell=stage,minute=m[j],rim=r,core=c,core_n=core.sum(),rim_n=rim.sum(),core_mean=b[core].mean(),rim_mean=b[rim].mean(),delta=b[core].mean()-b[rim].mean(),mean=b[mask].mean(),pixels=mask.sum(),duplicate=j>0 and any(np.array_equal(b,u) for u in y[:j])))
 return z,d
train,_=calc(dev,[5,10,15,20],'G');test,d=calc(maps,mins,'F')
res=pd.DataFrame(train+test)
def disc(n,alpha):
 # normalized cumulative extraction under electrode current shape. Annular control volumes.
 e=np.linspace(0,1,n+1);rc=(e[1:]+e[:-1])/2;w=np.diff(e**2)
 tr=np.unique(np.r_[np.arange(0.,2880.,1.),off,mins*60,t[(t>=0)&(t<2880)]]);dt=np.diff(tr)
 cur=np.interp(tr,t,i);rate=.5*(cur[1:]+cur[:-1]);rate/=dt@rate
 k=2*e[1:-1]*n*alpha/off
 u=np.zeros(n);acc=0.;err=0.;out=[]
 for step,end,j in zip(dt,tr[1:],rate):
  S=k*step;rhs=u*w;rhs[-1]+=j*step;acc+=j*step
  u=solve_banded((1,1),np.array([np.r_[0,-S],w+np.r_[S,0]+np.r_[0,S],np.r_[-S,0]]),rhs)
  err=max(err,abs(u@w-acc))
  if end in mins*60:
   def avg(mask):return u[mask]@w[mask]/w[mask].sum()
   out.append(dict(minute=end/60,n=n,Fo=alpha,core_minus_rim=avg(rc<=.4)-avg(rc>=.75),relative_extraction=u@w,cumulative_error=err))
 return out
control=pd.DataFrame([r for n in [48,96] for alpha in [.03,.3,3.] for r in disc(n,alpha)])
paths=[]
for name,q in [('Xu_contrast',res),('Xu_control',control),('Xu_protocol',pd.DataFrame(dict(seconds=t,V=v,mA=i)).query('-125<seconds<3000'))]:
 f=D/(name+'.csv');write(f,q.to_csv(index=False));paths.append(f)
f=D/'Xu_maps.npz';np.savez_compressed(f,minutes=mins,maps=maps,depth=d,off=off,optical=optical[optical[:,0]<=49]);paths.append(f)
print(res.query('cell=="F"')[['minute','rim','delta','mean']].to_string(index=False));print('off',off,'current',i[g].mean(),'Fo .3',control.query('Fo==.3 and n==96').core_minus_rim.values)
print('width px',np.ptp(np.where(d>0)[1])+1,'height px',np.ptp(np.where(d>0)[0])+1)
save(A/'Optical.json',dict(utc=stamp(),code=sha(__file__),input=sha(p),lock=sha(lock),files={k.name:sha(k) for k in paths},off_s=off,mA=i[g].mean(),startV=v[start-1],endV=v[stop-1],wall_s=time.time()-t0,cpu_s=time.process_time()-a0))

