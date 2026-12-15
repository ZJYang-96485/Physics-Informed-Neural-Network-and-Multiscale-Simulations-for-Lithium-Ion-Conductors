"""Secondary, exhaustive conductance check. Does not replace the 16 to 32 screen."""
from quality import *
from forecast import feats,inputs,legacy,StandardScaler,Ridge,GaussianProcessRegressor,Matern
from late_start import finejob
def subset(tag):
 z=cases('pilot' if tag=='pilot64' else 'hold')
 return z[(z.load=='directional')&z.design_template.isin(['V9430','V9548'])].sort_values(['block','rn_level','design_template'])
def data64(z,fit=False):
 rows=[]
 for r in z.itertuples():
  a=build(r,'fine');val=row(a)
  u=dict(key=r.key,block=r.block,case_id=r.case_id,**inputs(r.key),beta=r.beta,exposure=0.,coarse=val['G'],admissible=val['passed'],target='G',coarse_s=val['cpu'],coarse_receipt=sha(path(a)))
  if fit:
   j=build(r,'extra');v=row(j);u.update(truth=v['G'],reference_pass=v['passed'],reference_receipt=sha(path(j)))
  rows.append(u)
 return pd.DataFrame(rows)
def freeze(tag):
 p=K/(tag+'_predictions.json')
 if p.is_file():validate(tag);return
 t=time.time();cpu=time.process_time();z=subset(tag)
 assert not any(path(build(r,'extra')).exists() for r in z.itertuples())
 train=legacy().query("target=='G'") if tag=='pilot64' else data64(subset('pilot64'),True).query('admissible and reference_pass')
 test=data64(z)
 assert set(test.key).isdisjoint(train.key)
 sc=StandardScaler().fit(train[feats]);use=sc.var_>1.e-14
 tx=sc.transform(train[feats])[:,use];vx=sc.transform(test[feats])[:,use];v=train.truth-train.coarse
 test['ridge']=test.coarse+Ridge(alpha=1.).fit(tx,v).predict(vx)
 gp=GaussianProcessRegressor(kernel=Matern(3.,length_scale_bounds='fixed',nu=2.5),alpha=.01,normalize_y=True,optimizer=None).fit(tx,v)
 m,s=gp.predict(vx,return_std=True);test['GP']=test.coarse+m;test['GP_sd']=s
 test['ntrain']=len(train);test['OOD_features']=((test[feats]<train[feats].min()-1.e-9)|(test[feats]>train[feats].max()+1.e-9)).sum(1)
 files=[Path(__file__),S/'engine.py',S/'batches.py',S/'forecast.py',S/'quality.py',K/'input.json',K/'supplement.json']
 for k,u in [('forecasts',test),('training',train)]:
  a=D/(tag+'_'+k+'.csv');u.to_csv(a,index=False);files.append(a)
 save(p,dict(utc=stamp(),n=len(test),inputs={a.relative_to(X).as_posix():sha(a) for a in files},wall=time.time()-t,cpu=time.process_time()-cpu,features=feats))
def score(tag):
 validate(tag);j=read(K/(tag+'_predictions.json'))
 z=subset(tag);rows=[];changes=[]
 for r in z.itertuples():
  a=build(r,'fine');b=build(r,'extra')
  assert read(path(b))['start']>j['utc']
  rows.extend(states(r._asdict(),(a,b,None),changes))
 result=pd.DataFrame(rows);assert len(result)==len(z)
 result.to_csv(D/(tag+'_quality.csv'),index=False);pd.DataFrame(changes).to_csv(D/(tag+'_changes.csv'),index=False)
 v=decisions(result);v.to_csv(D/(tag+'_decisions.csv'),index=False);print(tag,pd.crosstab(v.rn_level,v.decision))
def batch64(tag):
 z=subset(tag)
 for r in z.itertuples():
  a=build(r,'fine')
  while not path(a).is_file():guard(2,1800);time.sleep(10)
 freeze(tag)
 if tag=='pilot64':
  while not path(finejob('R06_12',128,.000625)).exists():guard(2,1800);time.sleep(8)
 for i in range(0,len(z),24):
  validate(tag);guard(8.5,900)
  final=(L/'hold_ref_27_32_O.json')
  w=8 if final.exists() and len(read(final)['finished'])==162 else 5
  run(tag+'_'+str(i//6+1),[build(r,'extra') for r in z.iloc[i:i+24].itertuples()],w)
 score(tag)
if __name__=='__main__':
 p=K/'supplement.json'
 if not p.exists():save(p,dict(utc=stamp(),code=sha(Path(__file__)),purpose='Secondary check prompted by 16 to 32 pilot abstentions. Exact V9430 and V9548 conductance comparison on all 32 matched blocks and 3 resistance levels. No outcome selection. Same 5%, 10%, signed mesh movement and local gates. Do not amend primary screen. 32 to 64. Pilot64 extrapolates from 23X 16 to 32 with unchanged estimator. O09 to O32 use only O01 to O08 paired 32 to 64 training. No additional independent samples.',plan={k:list(subset(k).case_id) for k in ['pilot64','hold64']}))
 assert sha(Path(__file__))==read(p)['code']
 for tag in ['pilot64','hold64']:batch64(tag)

