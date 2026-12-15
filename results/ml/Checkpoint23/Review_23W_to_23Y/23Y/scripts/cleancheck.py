"""Run in a newly extracted package. No original archive or network required."""
from pathlib import Path
import os,sys,tempfile,shutil
os.environ.update({n:'1' for n in ['REPRO_23Y','MKL_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS']})
from batches import *
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from optical import stat,stages
from forecast import feats
from fieldaudit import audit as verify_field
def check():
 t=time.time();cpu=time.process_time();manifest=read(X/'SHA256.json');assert all(sha(X/k)==v for k,v in manifest.items())
 z=pd.read_csv(D/'loads.csv');assert z.case_id.nunique()==len(z)==657
 def table(s):return pd.read_csv(D/(s+'.csv'))
 assert set(table('load_status').case_id)==set(z.case_id)
 p=table('observed_predictions')
 tr=table('cell1_ledger').query("cycle==1 and status=='accepted' and branch=='charge' and 3.8<=V<=4.30")
 model=p.query("source=='raw'");x=tr.V.to_numpy();y=np.log10(tr.D_m2_s.to_numpy());v=model.V.to_numpy()
 def cov(u,w):
  r=np.sqrt(5)*np.abs(np.subtract.outer(u,w))/.05
  return .25**2*(1+r+r*r/3)*np.exp(-r)
 A1=cov(x,x)+np.eye(len(x))*.08**2
 pred=y.mean()+cov(v,x)@np.linalg.solve(A1,y-y.mean())
 eg=float(abs(pred-model.GP).max());assert eg<1e-8
 scores=table('experimental_scores')
 for r in scores.itertuples():
  a=p[(p.source==r.source)&(p.branch==r.branch)]
  if r.scope=='inside':a=a[a.in_charge_span]
  v=a[r.model]-a.log10_D_m2_s
  assert len(v)==r.n_test and abs(v.abs().mean()-r.MAE_dex)<1.e-9 and abs(v.mean()-r.bias_dex)<1.e-9
 obs=table('observed_delay')
 for key,rate,m,n in stages:
  q=stat(np.linspace(0,m,n),table('profile_'+key).values,key,'optical',rate)
  assert np.allclose(pd.DataFrame(q).delay_min,obs[obs.key==key].delay_min,equal_nan=True)
 # Refit both labels in a detached working tree, using only the sealed training rows.
 err=0.
 for tag in ['bench','pilot','size','hold','option','pilot64','hold64']:
  if not (D/(tag+'_forecasts.csv')).exists():continue
  tr=table(tag+'_training');test=table(tag+'_forecasts')
  for (target,block),g in test.groupby(['target','block']):
   u=tr[tr.target==target]
   if tag=='option':u=u[u.block!=block]
   assert not set(g.key).intersection(u.key)
   sc=StandardScaler().fit(u[feats]);idx=sc.var_>1.e-14
   a=sc.transform(u[feats])[:,idx];b=sc.transform(g[feats])[:,idx]
   for k,reg in [('ridge',Ridge(alpha=1.)),('GP',GaussianProcessRegressor(kernel=Matern(3.,length_scale_bounds='fixed',nu=2.5),alpha=.01,normalize_y=True,optimizer=None))]:
    rebuilt=g.coarse+reg.fit(a,u.truth-u.coarse).predict(b);err=max(err,float(abs(rebuilt-g[k]).max()))
 assert err<1.e-8
 assert not set(table('hold_training').key)&set(table('hold_forecasts').key)
 for file in table('field_recovery').itertuples():
  path_=X/'fields'/file.filename
  assert sha(path_)==file.sha256 and max(verify_field(path_).values())<1.e-10
  with np.load(path_,allow_pickle=False) as u:
   assert np.isclose(u['c'].mean(),.5,rtol=0,atol=1.e-10)
   assert np.allclose(np.hypot(np.hypot(u['Jx'],u['Jy']),u['Jz']),u['Jmag'])
 assert len(table('second_margins'))==96
 assert len(table('slice_final'))==100 and table('slice_final').up2_only.all()
 assert len(table('all_access_checks'))==116
 assert len(table('predictions_scored'))==657
 assert len(table('second_forecasts_scored'))==192
 margins=pd.concat([table('margins'),table('second_margins'),table('resolution_pairs')]);v=margins[margins.decision.isin(['negative','positive'])]
 assert v.stable.all() and v.qualified.all() and (v.gap.abs()>v.movement).all()
 assert np.array_equal(v.gap>0,v.decision=='positive')
 assert np.allclose(v.movement,v[['mesh_plus','mesh_minus','time_plus','time_minus']].abs().sum(1))
 tests=[]
 # Recompute selected steady and transient results from primitive masks, without saved fields.
 with tempfile.TemporaryDirectory(dir=X) as td:
  for block,design,size,load,access,stage in [('O09','V9430',4,'directional','inherit_23X','fine'),('O09','V9548',4,'bath','inherit_23X','coarse'),('S01','V9430',4,'bath','connected','fine')]:
   u=z[(z.block==block)&(z.design_template==design)&(z.box_um==size)&(z.load==load)&(z.internal_exchange==access)&(z.rn_level=='reference')].iloc[0]
   j=build(u,stage);j['full']=False;out=Path(td)/j['name'];out.mkdir()
   val=integrate(j,out);r=table('states').query('case_id==@u.case_id and state in ("cap","peak")').iloc[0]
   d=abs(val[r.target]-r[stage]);assert d<1.e-8 and val['passed']
   tests.append(dict(name=j['name'],diff=d,target=r.target))
 return dict(verified=True,utc=stamp(),hashes=len(manifest),plans=len(z),scores=len(scores),margins=len(margins),raw_GP_error=eg,simulation_ML_max=err,replays=tests,wall=time.time()-t,cpu=time.process_time()-cpu)
if __name__=='__main__':print(json.dumps(check()))

