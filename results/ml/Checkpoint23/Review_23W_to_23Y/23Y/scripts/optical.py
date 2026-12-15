from core import *
import pandas as pd,numpy as np,zipfile,io
from scipy.fft import dct,idct
from scipy.ndimage import gaussian_filter1d
from itertools import product
Z=B/'source';stages=[('ai',2,62,15),('aii',1,122,35),('aiii',.5,231,60)]
def windows(a,rim=2,shift=0):
 idx=np.arange(10)+shift;idx[0]=max(0,idx[0]);idx[-1]=min(9,idx[-1]);a=a[idx]
 return np.r_[a[:rim],a[-rim:]].mean(0),a[4:6].mean(0)
def crossing(t,v,branch):
 s=1 if branch=='charge' else -1
 ii=np.where((v[:-1]*s<=0)&(v[1:]*s>0)&(((t[1:]+t[:-1])/2-t[-1]/2)*s<=0))[0]
 if not len(ii):return np.nan
 i=ii[0];return t[i]-v[i]*(t[i+1]-t[i])/(v[i+1]-v[i])
def stat(t,a,key,label,rate,**kw):
 out=[]
 for shift,r in [(0,2),(-1,2),(1,2),(0,1)]:
  e,c=windows(a,r,shift)
  for branch in ['charge','discharge']:
   te,tc=[crossing(t,v,branch) for v in (e,c)]
   out.append(dict(key=key,rate=rate,source=label,shift=shift,rim=r,branch=branch,edge_min=te,core_min=tc,delay_min=tc-te,sample_min=t[1],**kw))
 return out
def obs(t,a,key,label,rate,**kw):
 e,c=windows(a);return [dict(key=key,rate=rate,source=label,time_min=t[i],edge=e[i],core=c[i],contrast=e[i]-c[i],**kw) for i in range(len(t))]
def slab(t,D0,fwhm,n):
 h=8/n;x=(np.arange(n)+.5)*h;T=t[-1]*30
 lam=-4*D0/h**2*np.sin(np.arange(n)*np.pi/(2*n))**2
 drive=np.zeros(n);drive[[0,-1]]=.3*4/T/h;f=dct(drive,norm='ortho')
 def rise(u):
  v=f*u;v[1:]=f[1:]*np.expm1(lam[1:]*u)/lam[1:];return v
 c=.35+idct(np.array([rise(u)-2*rise(max(u-T,0)) for u in t*60]),axis=1,norm='ortho')
 target=.35+.3*(1-abs(t*60-T)/T)
 assert abs(c.mean(1)-target).max()<1e-11 and c.min()>=0 and c.max()<=1
 b=gaussian_filter1d(c,fwhm/2.35482/h,axis=1,mode='reflect')
 a=np.array([np.interp(np.linspace(0,8,10),x,q) for q in b]).T
 return 2*(a-a.min(1)[:,None])/np.ptp(a,axis=1)[:,None]-1
def predict():
 assert not (K/'optical.json').exists()
 rows=[];series=[]
 for key,rate,m,n in stages:
  t=np.linspace(0,m,n)
  for d,b,N in list(product([.005,.01,.02],[.5,.841,1.3],[160]))+[(.01,.841,320),(0,0,0)]:
   a=slab(t,d,b,N) if d else np.tile(1-2*np.abs(2*t/m-1),(10,1))
   args=(t,a,key,'slab' if d else 'uniform',rate);opt=dict(D_um2_s=d,fwhm_um=b,n=N)
   rows+=stat(*args,**opt);series+=obs(*args,**opt)
 pd.DataFrame(rows).to_csv(D/'predicted_delay.csv',index=False)
 pd.DataFrame(series).to_csv(D/'predicted_depth.csv',index=False)
 files=[K/'optical_protocol.md',Z/'Pandya.zip',Z/'Pandya.pdf',Z/'PandyaSI.pdf',Z/'Raju.pdf',S/'optical.py',D/'predicted_delay.csv',D/'predicted_depth.csv',D/'Pandya_inventory.csv']
 save(K/'optical.json',dict(utc=stamp(),files={p.relative_to(X).as_posix():sha(p) for p in files}))
def evaluate():
 assert all(sha(X/k)==v for k,v in read(K/'optical.json')['files'].items())
 rows=[];series=[]
 with zipfile.ZipFile(Z/'Pandya.zip') as q:
  for key,rate,m,n in stages:
   a=np.loadtxt(io.BytesIO(q.read('Raw data/Figure 4/figure4_'+key+'.txt')))
   print(key,a.shape,a.min(),a.max(),a.mean(0)[[0,n//2,-1]])
   assert a.shape==(10,n) and np.isfinite(a).all()
   t=np.linspace(0,m,n);args=(t,a,key,'optical',rate)
   rows+=stat(*args);series+=obs(*args)
   pd.DataFrame(a,columns=t).to_csv(D/f'profile_{key}.csv',index=False)
 pd.DataFrame(rows).to_csv(D/'observed_delay.csv',index=False)
 pd.DataFrame(series).to_csv(D/'observed_depth.csv',index=False)
 print(pd.DataFrame(rows).query('shift==0 and rim==2')[['rate','branch','delay_min','sample_min']])
if __name__=='__main__':globals()[sys.argv[1]]()
