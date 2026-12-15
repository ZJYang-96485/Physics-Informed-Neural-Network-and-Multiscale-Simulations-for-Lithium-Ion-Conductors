"""Rebuild the seen cells, preserve digitized and raw training arms."""
from replay import *
from core import read,S,L
from score_cell2 import score
from benchmark import scores
def run():
 files=[pilot/k for k in ['score_cell2.py','benchmark.py','frozen_charge_predictions.csv']]+[OLD/'scripts/experimental.py',OLD/'work/locked.lock.json',OLD/'data/observed_predictions.csv',OLD/'data/experimental_scores.csv',S/'replay.py',S/'recheck.py']
 z=read(OLD/'work/locked.lock.json');assert all(sha(OLD/'work/locked'/k)==v for k,v in z['files'].items())
 if not (K/'regression.json').exists():save(K/'regression.json',dict(utc=stamp(),originals={str(p.relative_to(X.parents[1])):sha(p) for p in files},history='both cells seen; no holdout extension'))
 train=extract(1).query("branch=='charge' and 3.8<=V<=4.30");a=extract(2)
 _,p,_=score(B/'cell2.csv')
 out=[];models=['median','linear_interp','ridge','GP'];tables=[]
 for source in ['pilot','raw']:
  v=p.copy()
  if source=='raw':
   pred,sd=fit(train.V.to_numpy(),np.log10(train.D_m2_s.to_numpy()),v.V.to_numpy())
   for k,y in pred.items():v[k]=y
   v['GP_sd_dex']=sd;v['in_charge_span']=v.V.between(train.V.min(),train.V.max())
  v['source']=source;v['width']=2*1.644853627*v.GP_sd_dex
  for m in models:v['err_'+m]=v[m]-v.log10_D_m2_s
  v['covered']=abs(v.err_GP)<=v.width/2;tables.append(v)
  for branch,g in v.groupby('branch'):
   for scope,sub in [('all',g),('inside',g[g.in_charge_span])]:
    for t in scores(g,models,scope):
     gp=t['model']=='GP'
     out.append(dict(source=source,branch=branch,n_valid=int(a.branch.eq(branch).sum()),**t,interval_width_dex=sub.width.mean() if gp else np.nan,n_covered=int(sub.covered.sum()) if gp else np.nan,n_factor2=int((abs(sub['err_'+t['model']])<=np.log10(2)).sum())))
 for z,base,key,cols in [(pd.concat(tables),'observed_predictions',['source','branch','point_id'],models+['log10_D_m2_s','GP_sd_dex']),(pd.DataFrame(out),'experimental_scores',['source','branch','scope','model'],['n_test','MAE_dex','bias_dex','n_covered','within_factor_two','interval_width_dex'])]:
  z.to_csv(D/f'{base}.csv',index=False)
  old=pd.read_csv(OLD/f'data/{base}.csv').set_index(key).sort_index();new=z.set_index(key).sort_index()
  assert old.index.equals(new.index)
  print(base,len(z),np.nanmax(abs(old[cols].values-new[cols].values)))
  assert np.allclose(old[cols],new[cols],atol=1e-9,rtol=1e-10,equal_nan=True)
 print(pd.DataFrame(out).query("model=='GP'")[['source','branch','scope','n_test','MAE_dex','n_covered']])
if __name__=='__main__':run()
