"""Local synthetic sensitivity on nominal V9548. No experimental parameter fitting."""
from analyse import *
from scipy.special import ndtr
key='N_9548';delta=.18;axes=['beta','bi','tau','ratio']
def configs():
 for i,x in enumerate(axes):
  for sign in (-1,1):
   for n,t in [(32,.00125),(24,.00125),(32,.0025)]:
    yield job(key,n,t,full=True,**{x:[.06,1.,.003,8.][i]*np.exp(sign*delta)})
def vec(j):
 r=read(A/(j['name']+'.json'));assert r['status']=='complete' and r['result']['passed']
 p=R/j['name'];hist=pd.read_csv(p/'history.csv')
 # Inventory at five fixed times normalized by active solid.
 m=np.interp([.025,.05,.1,.20,.25],hist.time,hist['mean'])
 with np.load(p/'time.npz') as f,np.load(p/'mesh.npz') as g:
  c=f['c'];u=g['ix'][:,0]//(j['n']//8);profile=np.bincount(u,c)/np.bincount(u)
  idx=np.flatnonzero(g['gb']);a,b=g['adj'][idx].T
  F=g['F'];i=np.argmax(F[a]==idx[:,None],axis=1);l=np.argmax(F[b]==idx[:,None],axis=1)
  # oriented along increasing index axis on each face, mean normal flux
  jump=f['wall'][a,i]-f['wall'][b,l];normal=(f['face_flow'][a,i]-f['face_flow'][b,l])*.5*j['n']**2
  assert abs(jump-normal*j['beta']).max()<1e-9
  return np.r_[m,profile,np.sqrt(np.mean(jump**2)),np.sqrt(np.mean(normal**2))]
def launch():
 q=pd.read_csv(D/'qualification.csv').query("stage=='primary' & key==@key & beta==.06");assert len(q)==1 and q.iloc[0].field
 jobs=list(configs());save(L/'Sensitivity_protocol.json',dict(utc=stamp(),code=sha(__file__),baseline=q.iloc[0].to_dict(),jobs=jobs,design='central log perturbation 0.18. Four log parameters beta, Bi, tau, ratio. Noise scales in normalized c and flux 0.002, 0.02. Geometric mean and Fourier time reference held fixed except change of slow eigenvalue with ratio. No noise realization or physical fit.'))
 run('information',jobs,2,300)
def infer():
 z=ledger();obs=[];rows=[];qual=[]
 for j in list(configs()):
  r=z.loc[j['name']]
  if r.n!=32 or r['dt']!=.00125:continue
  for n,dt in [(24,.00125),(32,.0025)]:
   c=z.loc[job(key,n,dt,**{k:j[k] for k in axes})['name']]
   passed=bool(r.passed and c.passed and abs(c.t80/r.t80-1)<.05 and abs(c.peak_sd/r.peak_sd-1)<.1)
   for state in ['time','fill']:
    d=measure(fields(c,state),restrict(fields(r,state),key,n,32))
    qual.append(dict(name=r.name,before=c.name,state=state,both=passed,**d))
 table('sensitivity_checks',pd.DataFrame(qual))
 assert all(e['both'] and e['field'] for e in qual)
 for n,t in [(32,.00125),(24,.00125),(32,.0025)]:
  a=np.stack([vec(j) for j in configs() if j['n']==n and j['dt']==t]).reshape(4,2,-1)
  M=(a[:,1]-a[:,0]).T/(2*delta)
  names=['mean_'+v for v in ['025','050','100','200','250']]+[f'bin{i}' for i in range(8)]+['rms_jump','rms_flux']
  for name,u in zip(names,M):rows.append(dict(n=n,dt=t,observable=name,**dict(zip(axes,u))))
  for label,k in [('inventory',5),('+profile',13),('+jump',14),('+flux',15)]:
   noise=np.r_[np.repeat(.002,14),.02][:k];H=M[:k]/noise[:,None]
   sv=np.linalg.svd(H,compute_uv=False);v=H[:,0];b=np.linalg.lstsq(H[:,1:],v,rcond=None)[0]
   sep=np.linalg.norm(v-H[:,1:]@b)
   obs.append(dict(n=n,dt=t,design=label,count=k,smallest=sv.min(),largest=sv.max(),condition=sv.max()/sv.min(),profiled_beta_norm=sep,linearized_sigma_log_beta=1/sep,profiled_dchi2_local=(.1*sep)**2))
 table('sensitivity_jacobian',pd.DataFrame(rows));q=pd.DataFrame(obs);table('sensitivity_summary',q);print(q.iloc[:4].to_string(index=False))
if __name__=='__main__':
 if sys.argv[1]=='launch':launch()
 else:infer()

