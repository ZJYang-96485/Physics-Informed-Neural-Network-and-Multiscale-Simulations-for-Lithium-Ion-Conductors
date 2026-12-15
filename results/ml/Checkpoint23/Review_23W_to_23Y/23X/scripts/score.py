from experimental import *
from benchmark import scores
def compare_scores():
 lock=readlock();t=time.time();cpu=time.process_time()
 a=pd.read_csv(B/'cell2.csv')
 p=pd.read_csv(B/'cell2_pilot/predictions.csv')
 train=pd.read_csv(B/'locked/cell1.csv').query("branch=='charge' and 3.8<=V<=4.30")
 out=[];models=['median','linear_interp','ridge','GP'];tables=[]
 for source in ['pilot','raw']:
  v=p.copy()
  if source=='raw':
   pred,sd=fit(train.V.to_numpy(),np.log10(train.D_m2_s.to_numpy()),v.V.to_numpy())
   for k,y in pred.items():v[k]=y
   v['GP_sd_dex']=sd
   v['in_charge_span']=v.V.between(train.V.min(),train.V.max())
  v['source']=source;v['width']=2*1.644853627*v.GP_sd_dex
  for m in models:v['err_'+m]=v[m]-v.log10_D_m2_s
  v['covered']=abs(v.err_GP)<=v.width/2
  tables.append(v)
  for branch,g in v.groupby('branch'):
   for scope,sub in [('all',g),('inside',g[g.in_charge_span])]:
    for row in scores(g,models,scope):
     gp=row['model']=='GP'
     out.append(dict(source=source,branch=branch,n_valid=int(a.branch.eq(branch).sum()),**row,
         interval_width_dex=sub.width.mean() if gp else np.nan,n_covered=int(sub.covered.sum()) if gp else np.nan,
         n_factor2=int((abs(sub['err_'+row['model']])<=np.log10(2)).sum())))
 r=pd.DataFrame(out)
 for tag,tab in [('observed_predictions',pd.concat(tables)),('experimental_scores',r)]:write(D/(tag+'.csv'),tab.to_csv(index=False))
 q=pd.read_csv(B/'cell2_pilot/metrics.csv')
 for k in ['MAE_dex','RMSE_dex','bias_dex','GM_factor','within_factor_two','coverage90_diagnostic']:
  np.testing.assert_allclose(q[k],r.query("source=='pilot'")[k],equal_nan=True,atol=1e-11)
 save(A/'score.json',dict(key='Cell2',lock=sha(B/'locked.lock.json'),time=stamp(),cpu=time.process_time()-cpu,wall=time.time()-t,
       data=sha(B/'cell2.csv'),outputs={k.name:sha(k) for k in list((B/'cell2_pilot').glob('*'))+[D/'experimental_scores.csv',D/'observed_predictions.csv']},status='scored'))
 print(r.pivot_table(index=['source','branch','scope'],columns='model',values='MAE_dex').round(5))
 print(r[r.model=='GP'][['source','branch','scope','n_test','n_covered','interval_width_dex']])
if __name__=='__main__':compare_scores()
