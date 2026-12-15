from quality import *
from scipy.stats import spearmanr
def analyze():
 q=pd.read_csv(D/'states.csv');q=q[q.phase.str.startswith('size')].copy()
 t=q[q.state=='fill80'].copy();s=[]
 for r in t.itertuples():
  a,b,c=[read(A/(p+'.json'))['result']['time_fill80'] for p in [r.source,r.coarse_name,r.time_name]]
  s.append(dict(block=r.block,design=r.design_template,L=r.box_um,access=r.internal_exchange,fine=a,space=b,temporal=c,qualified=r.qualified,shift=abs(a-b)+abs(a-c),clock=a*r.box_um**2,clock_shift=(abs(a-b)+abs(a-c))*r.box_um**2))
 a=pd.DataFrame(s);a.to_csv(D/'clock.csv',index=False)
 records=[]
 for (bl,des,Lg),g in a.groupby(['block','design','L']):
  if len(g)!=2:continue
  x=g.set_index('access');u=x.loc['sealed'];v=x.loc['connected']
  gap=v.fine-u.fine;limit=v['shift']+u['shift']
  ok=(u.qualified and v.qualified and (v.space-u.space)*gap>0 and (v.temporal-u.temporal)*gap>0 and abs(gap)>limit)
  records.append(dict(block=bl,design=des,L=Lg,sealed=u.fine,connected=v.fine,change_pct=100*gap/u.fine,margin=gap,allowance=limit,supported=ok))
 pd.DataFrame(records).to_csv(D/'access_decision.csv',index=False)
 q=pd.read_csv(D/'margins.csv');p=pd.read_csv(D/'input_parameters.csv').set_index('key')
 a=[];b=[]
 for r in q.query("phase in ('reserved','pilot') and state=='cap'").itertuples():
  if r.decision=='missing':continue
  u=p.loc[r.block+'_V9430'];v=p.loc[r.block+'_V9548']
  a.append(dict(block=r.block,phase=r.phase,level=r.rn_level,gap=r.gap,projection=u.fast-v.fast,gb_x_diff=u.gbx-v.gbx,decision=r.decision))
 z=pd.DataFrame(a);z.to_csv(D/'texture_effects.csv',index=False)
 for (ph,lv),g in z.groupby(['phase','level']):
  rho,pval=spearmanr(g.projection,g.gap)
  b.append(dict(phase=ph,level=lv,blocks=len(g),rho=rho,min_dxx=g.projection.min(),max_dxx=g.projection.max(),gb_area_diff=g.gb_x_diff.mean()))
 pd.DataFrame(b).to_csv(D/'texture_summary.csv',index=False)
 # Match shifts across beta within a block. Block bootstrap across independent draws, no stacking levels.
 rng=np.random.default_rng(231012);out=[]
 for (ph,st),g in q[q.phase.isin(['reserved','pilot'])].groupby(['phase','state']):
  a=g.pivot(index='block',columns='rn_level',values='gap').dropna()
  for name,x in [('reference',a.reference),('triple minus one third',a.triple-a.one_third)]:
   ix=rng.integers(0,len(x),(10000,len(x)))
   lo,hi=np.quantile(np.array(x)[ix].mean(1),[.025,.975])
   out.append(dict(phase=ph,state=st,test=name,blocks=len(x),mean=x.mean(),lo=lo,hi=hi))
 pd.DataFrame(out).to_csv(D/'paired_distribution.csv',index=False)
if __name__=='__main__':analyze()
