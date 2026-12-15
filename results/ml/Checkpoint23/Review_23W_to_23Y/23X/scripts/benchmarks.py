"""Verify frozen per-pulse summaries without refitting or rerunning the pilot scorer."""
from core import *
import numpy as np,pandas as pd
from scipy.stats import spearmanr
def table(name,df):write(D/(name+'.csv'),df.to_csv(index=False))
def rebuild():
 p=pd.read_csv(D/'observed_predictions.csv');z=pd.read_csv(D/'experimental_scores.csv');rows=[];diag=[]
 for (s,b),g in p.groupby(['source','branch']):
  for scope,t in [('all',g),('inside',g[g.in_charge_span])]:
   y=t.log10_D_m2_s
   for k in ['median','ridge','GP','linear_interp']:
    e=t[k]-y;ae=abs(e);score=ae.mean()
    rows.append(dict(source=s,branch=b,scope=scope,model=k,n_test=len(t),MAE_dex=score,RMSE_dex=np.sqrt(np.mean(e**2)),bias_dex=e.mean(),GM_factor=10**score,within_factor_two=np.mean(ae<=np.log10(2)),n_factor2=(ae<=np.log10(2)).sum(),coverage90_diagnostic=(ae<=1.644853627*t.GP_sd_dex).mean() if k=='GP' else np.nan,interval_width_dex=2*1.644853627*t.GP_sd_dex.mean() if k=='GP' else np.nan))
   for model in ['linear_interp','ridge','median']:
    diff=abs(t.GP-y)-abs(t[model]-y);loo=(diff.sum()-diff)/(len(t)-1)
    diag.append(dict(source=s,branch=b,scope=scope,reference=model,GP_minus_reference=diff.mean(),GP_closer=(diff<0).sum(),n=len(t),min_if_one_omitted=loo.min(),max_if_one_omitted=loo.max(),largest_GP_abs=t.loc[abs(t.GP-y).idxmax(),'point_id'],largest_GP_abs_dex=abs(t.GP-y).max()))
 index=['source','branch','scope','model']
 a=pd.DataFrame(rows).set_index(index).sort_index();b=z.set_index(index).sort_index()
 assert a.index.equals(b.index)
 np.testing.assert_allclose(a,b[a.columns],atol=1e-11,rtol=1e-10,equal_nan=True)
 pilot=pd.read_csv(B/'cell2_pilot/metrics.csv').set_index(index[1:]).sort_index()
 sub=a.loc['pilot'];cols=['MAE_dex','RMSE_dex','bias_dex','GM_factor','within_factor_two','coverage90_diagnostic']
 assert sub.index.equals(pilot.index)
 np.testing.assert_allclose(sub[cols],pilot[cols],atol=1.e-10,equal_nan=True)
 table('scores_rebuilt',a.reset_index());table('model_differences',pd.DataFrame(diag))
def reconcile():
 m=pd.read_csv(X/'kit/NMC811_Experimental_Pilot/markers.csv').query("method=='GITT'")
 t=pd.read_csv(D/'fig5_reconciliation.csv');rows=[]
 for _,r in t.iterrows():
  a=m[m.branch==r.branch];dv=abs(a.V-r.V)/.0021;dy=abs(a.log10_D_m2_s-r.raw)/.0065
  i=np.hypot(dv,dy).idxmin();u=a.loc[i]
  quality='matched' if pd.notna(r.fig) else 'below 0.60' if not u.keep and dv[i]<2 and dy[i]<4 else 'no distinct match'
  rows.append(dict(**r.to_dict(),classification=quality,closest_score=u.contrast,dx_pixels=dv[i],dy_pixels=dy[i]))
 t=pd.DataFrame(rows);table('Marker_audit',t);print(t.groupby(['branch','classification']).size())
 z=pd.concat([pd.read_csv(D/f'cell{n}_ledger.csv') for n in [1,2]])
 table('Pulse_counts',z.groupby(['cell','cycle','branch','scope','status']).size().reset_index(name='n'))
def historical():
 h=pd.read_csv(W/'data/HighRes.csv').query("key=='nominal'").set_index('id')
 v=pd.read_csv(V/'data/Uptake_Refinement.csv')
 rec=[]
 for _,r in v[v.id.isin([9430,9548,12])].iterrows():
  k={(24,.0025):4,(32,.0025):5,(32,.00125):6}[r.n,r["dt"]];u=h.loc[r.id]
  rec.append(dict(id=int(r.id),stage=k,n=r.n,dt=r["dt"],V_peak=r.peak_sd,W_peak=u[f'peak_sd_{k}'],V_t80=r.t80,W_t80=u[f't80_{k}'],start=u[f'started_{k}'],end=u[f'ended_{k}']))
 r=pd.DataFrame(rec);table('VW_nominal',r)
 print('W-V max',abs(r.V_peak-r.W_peak).max(),abs(r.V_t80-r.W_t80).max())
 rr=r.pivot(index='stage',columns='id',values='V_peak')
 g=rr[9548]-rr[12];print('gaps',list(g),abs(g.diff()).sum(),abs(rr[[9548,12]].diff()).sum().sum())
 for tag,fn,columns in [('W_steady','Reserve_Admission','rep id ratio coarse_G fine_G field t80_6 pulse_bound_6 pulse_pass_6 peak_sd_6'),('W_pairs','High_Reserve_Pairs','rep contrast quantity plus minus gap movement decision'),('W_transient','HighTexture','key id seed digest mesh_6 dt_6 peak_sd_6 t80_6 pulse_bound_6 pulse_pass_6')]:
  y=pd.read_csv(W/f'data/{fn}.csv');table(tag,y[columns.split()])
 z=pd.read_csv(D/'W_steady.csv').query('ratio==8').set_index(['rep','id'])
 p=pd.read_csv(D/'W_pairs.csv')
 for _,r in p.query("quantity=='G'").iterrows():
  a,b=[z.loc[(r.rep,i)] for i in (r.plus,r.minus)]
  assert abs(a.fine_G-b.fine_G-r.gap)<1e-10
  assert abs(abs(a.fine_G-a.coarse_G)+abs(b.fine_G-b.coarse_G)-r.movement)<1e-10
 assert (p.query("quantity=='peak_sd'").decision=='ineligible').all()
 print('recomputed historical G for',len(z),'cases')
if __name__=='__main__':
 rebuild();reconcile()
 if len(sys.argv)==1:historical()

