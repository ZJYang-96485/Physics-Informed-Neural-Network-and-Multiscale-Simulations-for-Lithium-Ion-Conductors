from batches import *
from sklearn.linear_model import Ridge
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error
feats=['coarse','Mxx','Myy','gb_density','L','ng','beta','exposure']
def inputs(key):
 with np.load(D/'inputs'/(key+'.npz')) as v:
  lab=v['labels'];rot=v['R'];b=float(v['L_um'])
 g=np.bincount(lab[lab>=0]);m=np.average(rot[:,:,2]**2,axis=0,weights=g)
 gb=0
 for i in range(3):
  a=np.moveaxis(lab,i,0);t=a[1:];u=a[:-1]
  gb+=np.sum((t!=u)&(t>=0)&(u>=0))
 return dict(Mxx=m[0],Myy=m[1],gb_density=gb/(len(lab)**2*b),ng=len(g),L=b)
def legacy():
 z=pd.read_csv(OLD/'data/run_ledger.csv')
 z=z.query("beta==0.06 and bi==1 and tau==0.003 and ratio==8 and group in ('nominal','reserve','fresh') and ((kind=='cap' and n==32) or (kind=='bath' and dt==.00125 and n in (16,32)))")
 out=[]
 for k,q in z.groupby('key'):
  common=dict(key=k,**inputs(k),beta=.06)
  a=row(job(k,16));r=q[q.kind=='cap'].iloc[0]
  assert a['passed'] and r.passed
  out.append(dict(**common,target='G',coarse=a['G'],truth=r.coarse_G,exposure=0))
  r=q[q.kind=='bath'].set_index('n');assert r.passed.all()
  out.append(dict(**common,target='sd_peak',coarse=r.loc[16,'peak_sd'],truth=r.loc[32,'peak_sd'],exposure=r.loc[16,'area']))
 return pd.DataFrame(out)
def data(z,fine=False):
 rows=[]
 for r in z.itertuples():
  co=build(r,'coarse');a=row(co);target='G' if r.load=='directional' else 'sd_peak'
  u=dict(key=r.key,block=r.block,case_id=r.case_id,**inputs(r.key),beta=r.beta,exposure=0 if r.load=='directional' else a['area'],coarse=a[target],admissible=a['passed'],target=target,coarse_s=a['cpu'],coarse_receipt=sha(path(co)))
  if fine:
   j=build(r,'fine');b=row(j)
   u.update(truth=b[target],reference_pass=b['passed'],reference_receipt=sha(path(j)))
  rows.append(u)
 return pd.DataFrame(rows)
def forecast(tag):
 p=K/(tag+'_predictions.json');assert not p.exists()
 t=time.time();cpu=time.process_time()
 z=cases(tag)
 if tag in ('size','pilot'):z=z[~z.case_id.isin(cases('bench').case_id)]
 assert not any(path(build(r,'fine')).exists() or (r.load=='bath' and path(build(r,'time')).exists()) for r in z.itertuples())
 train=legacy() if tag in ['bench','pilot','size'] else data(cases('pilot'),True).query('admissible and reference_pass')
 test=data(z);files=[S/'forecast.py',S/'batches.py',K/'input.json',K/'historical_training.json',S/'engine.py',S/'diag.py']
 for tt,g in test.groupby('target'):
  u=train[train.target==tt]
  sc=StandardScaler().fit(u[feats])
  # Constant channels carry no training information, remove them.
  use=sc.var_>1.e-14
  tx=sc.transform(u[feats])[:,use];vx=sc.transform(g[feats])[:,use];v=u.truth-u.coarse
  test.loc[g.index,'ridge']=g.coarse+Ridge(alpha=1.).fit(tx,v).predict(vx)
  gp=GaussianProcessRegressor(kernel=Matern(3.,length_scale_bounds='fixed',nu=2.5),alpha=.1**2,normalize_y=True,optimizer=None).fit(tx,v)
  m,s=gp.predict(vx,return_std=True)
  test.loc[g.index,'GP']=g.coarse+m;test.loc[g.index,'GP_sd']=s
  test.loc[g.index,'ntrain']=len(u)
  test.loc[g.index,'OOD_features']=((g[feats]<u[feats].min()-1.e-9)|(g[feats]>u[feats].max()+1.e-9)).sum(1)
 for k,v in [('forecasts',test),('training',train)]:
  a=D/f'{tag}_{k}.csv';v.to_csv(a,index=False);files.append(a)
 save(p,dict(utc=stamp(),n=len(test),inputs={a.relative_to(X).as_posix():sha(a) for a in files},wall=time.time()-t,cpu=time.process_time()-cpu,features=feats,version='all prior data seen, scalar residuals only'))
 print(tag,len(test),test.groupby('target').admissible.sum().to_dict())
if __name__=='__main__':forecast(sys.argv[1])
