"""Optional 16 µm family, after 4/8 µm checks. No size-block leakage."""
from forecast import *
from quality import cuda,states,decisions
PY=Path(sys.executable)
def assign(r,stage):
 n=64 if stage=='coarse' else 128
 dt=0 if r.load=='directional' else .0025 if stage=='time' else .00125
 return cuda(r.key,n,dt,r.beta,r.internal_exchange)
def gpu_phase(stage):
 cfg=[]
 for r in cases('option').itertuples():
  j=assign(r,stage)
  steps=[[0,0]] if r.load=='directional' else [[.00125,0]] if stage=='coarse' else [[.0025,0],[.00125,0]]
  cfg.append([j['key'],j['n'],j['beta'],j['ex'],steps])
 p=K/f'cuda_option_{stage}.json'
 if p.exists():assert read(p)==cfg
 else:save(p,cfg)
 subprocess.run([str(PY),'-B','-u',str(S/'cuda_check.py'),str(p)],check=True,cwd=X)
def freeze():
 p=K/'option_predictions.json'
 if p.exists():validate('option');return
 t=time.time();a=time.process_time();train=data(cases('size'),True);train=train[train.reference_pass&train.admissible]
 rows=[]
 for r in cases('option').itertuples():
  assert not path(assign(r,'fine')).exists()
  b=assign(r,'coarse');u=row(b);target='G' if r.load=='directional' else 'sd_peak'
  rows.append(dict(key=r.key,block=r.block,case_id=r.case_id,**inputs(r.key),beta=r.beta,exposure=0 if r.load=='directional' else u['area'],coarse=u[target],admissible=u['passed'],target=target,coarse_s=u['cpu'],coarse_receipt=sha(path(b))))
 test=pd.DataFrame(rows)
 for (block,tt),g in test.groupby(['block','target']):
  u=train[(train.target==tt)&(train.block!=block)]
  sc=StandardScaler().fit(u[feats]);use=sc.var_>1.e-14;tx=sc.transform(u[feats])[:,use];vx=sc.transform(g[feats])[:,use];v=u.truth-u.coarse
  test.loc[g.index,'ridge']=g.coarse+Ridge(alpha=1.).fit(tx,v).predict(vx)
  gp=GaussianProcessRegressor(kernel=Matern(3.,length_scale_bounds='fixed',nu=2.5),alpha=.01,normalize_y=True,optimizer=None).fit(tx,v)
  m,s=gp.predict(vx,return_std=True);test.loc[g.index,'GP']=g.coarse+m;test.loc[g.index,'GP_sd']=s;test.loc[g.index,'ntrain']=len(u)
  test.loc[g.index,'OOD_features']=((g[feats]<u[feats].min()-1.e-9)|(g[feats]>u[feats].max()+1.e-9)).sum(1)
 test.to_csv(D/'option_forecasts.csv',index=False);train.to_csv(D/'option_training.csv',index=False)
 files=[S/'expand.py',S/'cuda_check.py',K/'input.json',D/'option_forecasts.csv',D/'option_training.csv',D/'size_quality.csv']
 save(p,dict(inputs={p.relative_to(X).as_posix():sha(p) for p in files},utc=stamp(),wall=time.time()-t,cpu=time.process_time()-a,n=len(test),rule='Leave out same S block, train on other two blocks of 4/8 um only. Extrapolation.'))
def evaluate():
 rows=[];cc=[];t=time.time();a=time.process_time()
 for r in cases('option').itertuples():
  jobs=[assign(r,k) if r.load=='bath' or k!='time' else None for k in ['coarse','fine','time']]
  rows+=states(r._asdict(),jobs,cc)
 z=pd.DataFrame(rows);z.to_csv(D/'option_quality.csv',index=False)
 pd.DataFrame(cc).to_csv(D/'option_changes.csv',index=False);decisions(z).to_csv(D/'option_decisions.csv',index=False)
 save(L/'option_checks.json',dict(utc=stamp(),wall=time.time()-t,cpu=time.process_time()-a,ncases=z.case_id.nunique(),supported=int(z.qualified.sum())))
 print(z.groupby('state').qualified.agg(['sum','count']))
if __name__=='__main__':
 q=pd.read_csv(D/'size_quality.csv')
 assert len(q)==162 and q.qualified.all() and q.case_id.nunique()==54
 guard(6.,2800)
 if not (K/'option_go.json').exists():save(K/'option_go.json',dict(utc=stamp(),size=sha(D/'size_quality.csv'),code=sha(Path(__file__)),decision='all 54 core loads and all 162 state screens passed, 128 cubed device check feasible. 16 um optional.'))
 gpu_phase('coarse');freeze();validate('option');gpu_phase('fine');evaluate()
