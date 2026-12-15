"""Local profile in log physical parameters with clock, current scale and nuisance couplings."""
from solver import *
import pandas as pd
def derivative(n,dt):
 op=make('N_9548',n,dt);fac=Factor(op.M);prev=np.zeros(len(op.g))
 v=[];hist=[];times=np.array([.025,.05,.10,.2,.25]);inv=0
 try:
  idx=np.flatnonzero(op.gb);a,b=op.adj[idx].T;F=op.F
  i=np.argmax(F[a]==idx[:,None],axis=1);j=np.argmax(F[b]==idx[:,None],axis=1)
  u=op.ix[:,0]//(n//8)
  for k in range(1,round(.25/dt)+2):
   if k%20==0:guard(1.8,10)
   f,w,d=solve_step(op,prev,fac);z=f['c'];t=k*dt
   inv+=dt*f['uptake']/(len(z)/n**3)
   assert (max(d[s] for s in ['local','sheet','ordinary','external','law','jump'])<1e-6 and d['balance']<.001 and abs(inv-z.mean())<.001 and min(z.min(),w.min(),f['trace'].min())>=-1e-7 and max(z.max(),w.max(),f['trace'].max())<=1+1.e-7)
   if abs(t-.1)<=dt*1.001:
    profile=np.bincount(u,z)/np.bincount(u)
    jump=w[a,i]-w[b,j];normal=.5*(f['q'][a,i]-f['q'][b,j])*n**2
    assert abs(jump-.06*normal).max()<1.e-10
    v.append(np.r_[profile,np.sqrt(np.mean(jump**2)),np.sqrt(np.mean(normal**2))])
   hist.append(z.mean());prev=z
 finally:fac.close()
 iv=np.rint(times/dt).astype(int)-1
 h=np.asarray(hist);response=np.r_[h[iv],v[1]]
 clock=np.r_[times*(h[iv+1]-h[iv-1]),.1*(v[2]-v[0])]/(2*dt)
 # current reported in fixed reference units includes the physical D0 prefactor.
 clock[-1]+=response[-1]
 return clock,response
def profile():
 guard();start=time.time();a=time.process_time();rows=[];out=[];jac=[]
 prior=OLD/'data/sensitivity_jacobian.csv';q=pd.read_csv(prior)
 for (n,dt),u in q.groupby(['n','dt']):
  print(n,dt,flush=True);T,y=derivative(n,dt);raw=u[['beta','bi','tau','ratio']].to_numpy();b,s,p,r=raw.T
  J=np.column_stack([b,T+b-s-p,s,p,r])
  for name,v,w,z in zip(u.observable,J,T,y):jac.append(dict(n=n,dt=dt,observable=name,value=z,clock=w,ln_R=v[0],ln_D=v[1],ln_k=v[2],ln_P=v[3],ln_ratio=v[4]))
  for noiselevel in [1.,3.]:
   for label,k in [('mean',5),('depth',13),('jump',14),('current',15),('bulk_surface',15)]:
    H=J[:k]/(noiselevel*np.r_[np.repeat(.002,14),.02][:k,None])
    if label=='bulk_surface':H=np.vstack([H,np.eye(5)[[1,2]]/.1])
    target=H[:,0];Z=H[:,1:];shift=-np.linalg.lstsq(Z,target,rcond=None)[0];sep=np.linalg.norm(target+Z@shift)
    sigma=1/max(sep,1.e-15)
    rows.append(dict(n=n,dt=dt,noise=noiselevel,measurements=label,rank=np.linalg.matrix_rank(H),separation=sep,sigma_lnR=sigma,half95_lnR=1.96*sigma,crosses_in_local_range=bool(1.96*sigma<=.18 and np.max(np.abs(1.96*sigma*shift))<=.18)))
    for z in np.linspace(-.18,.18,37):
     d=shift*z;out.append(dict(n=n,dt=dt,noise=noiselevel,measurements=label,dln_R=z,profile_delta_chi2=(z*sep)**2,dln_D=d[0],dln_k=d[1],dln_P=d[2],dln_ratio=d[3],in_range=np.max(abs(d))<=.18+1.e-9))
 for k,v in [('sensitivity_physical',jac),('joint_profile',out),('profile_summary',rows)]:pd.DataFrame(v).to_csv(D/(k+'.csv'),index=False)
 save(L/'profile.json',dict(utc=stamp(),wall=time.time()-start,cpu=time.process_time()-a,peak_MB=psutil.Process().memory_info().peak_wset/1e6,code=sha(Path(__file__)),jac=sha(prior),physical_evidence=False))
if __name__=='__main__':profile()
