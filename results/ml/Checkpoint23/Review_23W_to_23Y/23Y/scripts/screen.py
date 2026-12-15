"""Block-held scalar forecast comparisons. Unit is paired orientation block, never a resistance or an individual load."""
from quality import *
from scipy.stats import binomtest
def tables(stage='hold'):
 tags=['bench','pilot','size','hold','option']
 z=pd.read_csv(D/'loads.csv');assert len(z)==657
 load_files=lambda name:pd.concat([pd.read_csv(D/(k+'_'+name+'.csv')) for k in tags if (D/(k+'_'+name+'.csv')).exists()],ignore_index=True)
 q=load_files('quality').drop_duplicates(['case_id','state'],keep='last')
 dec=decisions(q);dec.to_csv(D/'margins.csv',index=False)
 q.to_csv(D/'states.csv',index=False)
 f=load_files('forecasts');assert not f.case_id.duplicated().any()
 w=q.query("state in ('cap','peak')");result=z[['case_id','phase','load','block','box_um','rn_level','design_template','internal_exchange']].copy()
 result['predicted']=result.case_id.isin(f.case_id);result=result.merge(w[['case_id','all_steps','qualified','source','fine','target']],on='case_id',how='left')
 result['status']=np.select([result.all_steps.isna(),result.all_steps.eq(False),result.qualified.eq(False)],['pending','failed','unresolved fields'],default='supported screen')
 result.to_csv(D/'load_status.csv',index=False)
 a=w.merge(f,on=['block','case_id','key','target'],suffixes=('','_frozen'),validate='one_to_one')
 assert np.max(abs(a.coarse-a.coarse_frozen))<1.e-10
 for col in ['coarse','ridge','GP']:a['err_'+col]=a[col]-a.fine
 a['gp_90']=a.err_GP.abs()<=1.644853627*a.GP_sd
 a.to_csv(D/'predictions_scored.csv',index=False)
 errors=[];rr=np.random.default_rng(23774)
 for (phase,target),u in a.groupby(['phase','target']):
  for eligibility,b in [('computed',u),('supported',u[u.qualified])]:
   if b.empty:continue
   e=b.set_index('block')[['err_coarse','err_ridge','err_GP']].abs().groupby(level=0).mean()
   index=rr.integers(0,len(e),(10000,len(e)))
   for model in ['coarse','ridge','GP']:
    delta=e.err_coarse-e['err_'+model]
    ci=np.quantile(delta.to_numpy()[index].mean(1),[.025,.975]) if len(e)>=8 else [np.nan,np.nan]
    errors.append(dict(phase=phase,target=target,subset=eligibility,model=model,blocks=len(e),n=len(b),mae=e['err_'+model].mean(),bias=b['err_'+model].mean(),gain=delta.mean(),lo=ci[0],hi=ci[1],coverage90=b.gp_90.mean() if model=='GP' else np.nan,width90=2*1.644853627*b.GP_sd.mean() if model=='GP' else np.nan,ood=b.OOD_features.gt(0).sum()))
 pd.DataFrame(errors).to_csv(D/'prediction_scores.csv',index=False)
 ranks=[];cost=[]
 for target,st in [('G','cap'),('sd_peak','peak')]:
  test=dec.query("phase=='reserved' and state==@st and decision!='missing'")
  sel=a.query("phase=='reserved' and target==@target").set_index('case_id')
  if not len(test):continue
  for model in ['coarse','ridge','GP']:
   container=[]
   for r in test.itertuples():
    p=sel.loc[r.plus_case];m=sel.loc[r.minus_case]
    gap=p[model]-m[model];u=abs(p[model]-p.coarse)+abs(m[model]-m.coarse)
    changed=(r.decision in ['sign flip','abstain']) or (r.qualified and r.gap*r.space_gap<0)
    container.append(dict(target=target,model=model,block=r.block,beta=p.beta,gap=gap,score=abs(gap)-u,cpu=r.cost_s,changed=bool(changed),signflip=r.space_gap*r.gap<0,final=r.decision,ineligible=not r.qualified))
   ranks.extend(container)
   # Sequential replay selects whole matched blocks at fixed block count, reports realized CPU expenditure.
   b=pd.DataFrame(container).groupby('block').agg(dict(score='min',cpu='sum',changed='sum',signflip='sum',ineligible='sum',beta='size'))
   b=b[b.beta==3].sort_values('score',kind='stable')
   for fraction in [.25,.5,1.]:
    top=b.iloc[:int(len(b)*fraction)];hrs=top.cpu.sum()/3600
    if not hrs:continue
    cost.append(dict(target=target,model=model,budget=fraction,nblocks=len(top),ids=' '.join(top.index),cpu_h=hrs,changed=top.changed.sum(),flips=top.signflip.sum(),invalid=top.ineligible.sum(),changes_per_h=top.changed.sum()/hrs,flips_per_h=top.signflip.sum()/hrs))
 if ranks:
  pd.DataFrame(ranks).to_csv(D/'active_ranks.csv',index=False)
  pd.DataFrame(cost).to_csv(D/'active_cost.csv',index=False)
 orientation=dec[dec.phase.isin(['pilot','reserved'])]
 q1=orientation.groupby(['phase','rn_level','state','decision']).size().unstack(fill_value=0).reset_index()
 q1.to_csv(D/'orientation_counts.csv',index=False)
 by=[]
 for (ph,st),u in orientation.groupby(['phase','state']):
  piv=u.pivot(index='block',columns='rn_level',values='decision').dropna()
  for bl,m in piv.iterrows():by.append(dict(phase=ph,state=st,block=bl,positive_all=(m=='positive').all(),negative_all=(m=='negative').all(),opposite_supported=('positive' in m.values and 'negative' in m.values),**m.to_dict()))
 pd.DataFrame(by).to_csv(D/'robust_across_beta.csv',index=False)
 print(result.groupby(['phase','status']).size().to_string())
 if 'reserved' in a.phase.unique():print(pd.DataFrame(errors).query("phase=='reserved' and subset=='supported'")[['target','model','mae','lo','hi']].round(6).to_string(index=False))
def scale():
 q=pd.read_csv(D/'states.csv').query("phase in ('size_core','size_optional')")
 q=q.merge(pd.read_csv(D/'input_parameters.csv')[['key','ng','solid','internal_um2','gbx','gby','gbz','dmean','dstd','d50','nearest_p95_um','sealed_p95_um']])
 q.to_csv(D/'physical_scale.csv',index=False)
 by=['block','design_template','box_um','state'];v=q[q.load=='bath']
 a=v.query("internal_exchange=='sealed'").set_index(by);b=v.query("internal_exchange=='connected'").set_index(by)
 r=pd.DataFrame(dict(sealed=a.fine,open=b.fine,gap=b.fine-a.fine,allowance=b.allowance+a.allowance,lower=(a.fine-b.fine)>(a.allowance+b.allowance),higher=(b.fine-a.fine)>(a.allowance+b.allowance),both=a.qualified&b.qualified,access_um2=b.area_um2-a.area_um2,actual=a.internal_um2,change_pct=100*(b.fine/a.fine-1.),time_open=b.t_star,time_sealed=a.t_star,clock_open=b.t_L2,clock_sealed=a.t_L2,time_change_pct=100*(b.t_star/a.t_star-1.))).reset_index()
 r['access_ok']=(r.access_um2-r.actual).abs()<1.e-9
 assert r.access_ok.all()
 r.to_csv(D/'exchange.csv',index=False)
 agg=q.groupby(['design_template','box_um','internal_exchange','state']).agg(n=('case_id','size'),pass_count=('qualified','sum'),response=('fine','mean'),sd=('fine','std'),time=('t_star','mean'),clock=('t_L2','mean'),clock_sd=('t_L2','std'),ngrains=('ng','mean'),solid=('solid','mean'),diameter=('dmean','mean'))
 agg.to_csv(D/'scale_summary.csv')
 keys=['block','design_template','internal_exchange','state']
 dif=[]
 for m in [8,16]:
  if not (q.box_um==m).any():continue
  a=q[q.box_um==m].set_index(keys);b=q[q.box_um==m//2].set_index(keys)
  df=pd.DataFrame(dict(response_shift=a.fine-b.fine,t_shift=a.t_star-b.t_star,tL2_ratio=a.t_L2/b.t_L2,solid_shift=a.solid-b.solid,diam_shift=a.dmean-b.dmean,both=a.qualified&b.qualified)).reset_index()
  df['upper_L']=m;dif.append(df)
 pd.concat(dif).to_csv(D/'scale_deltas.csv',index=False)
if __name__=='__main__':
 tables()
 if (D/'size_quality.csv').exists():scale()
