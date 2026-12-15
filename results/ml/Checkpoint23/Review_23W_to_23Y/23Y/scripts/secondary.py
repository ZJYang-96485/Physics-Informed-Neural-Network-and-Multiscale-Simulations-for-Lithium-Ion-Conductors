"""Supplementary paired refinements, matched access and refinement-value checks."""
from quality import *
def finer():
 rng=np.random.default_rng(231215)
 data=[];scores=[];margins=[]
 for tag in ['pilot64','hold64']:
  validate(tag);p=pd.read_csv(D/(tag+'_forecasts.csv'));sel=pd.read_csv(D/(tag+'_quality.csv'))
  t=read(K/(tag+'_predictions.json'))['utc']
  assert all(read(A/(r.source+'.json'))['start']>t and sha(A/(r.coarse_name+'.json'))==p.set_index('case_id').loc[r.case_id].coarse_receipt for r in sel.itertuples())
  q=sel.merge(p[['case_id','coarse','GP','ridge','GP_sd']],on='case_id',suffixes=('','_frozen'),validate='one_to_one')
  assert np.allclose(q.coarse,q.coarse_frozen)
  data.append(q);margins.append(pd.read_csv(D/(tag+'_decisions.csv')))
  for group,sub in [('all',q),('supported',q[q.qualified])]:
   if sub.empty:continue
   e=sub[['coarse','ridge','GP']].sub(sub.fine,axis=0).abs().groupby(sub.block).mean()
   ix=rng.integers(0,len(e),(10000,len(e)))
   for model in e:
    g=e.coarse-e[model];lo,hi=np.quantile(g.values[ix].mean(1),[.025,.975])
    scores.append(dict(stage=tag,subset=group,n=len(sub),model=model,mae=e[model].mean(),gain=g.mean(),lo=lo,hi=hi,blocks=len(e)))
 q=pd.concat(data);q.to_csv(D/'second_forecasts_scored.csv',index=False);pd.DataFrame(scores).to_csv(D/'second_scores.csv',index=False)
 v=pd.concat(margins);g=pd.read_csv(D/'margins.csv').query("phase in ('pilot','reserved') and state=='cap'")
 v=v.merge(g[['block','rn_level','decision','gap','movement']],on=['block','rn_level'],suffixes=('','_32'),validate='one_to_one')
 v['both_definitive']=v.decision.isin(['positive','negative'])&v.decision_32.isin(['positive','negative'])
 v['disagreed']=v.both_definitive&(v.decision_32!=v.decision)
 v.to_csv(D/'second_margins.csv',index=False)
 v.groupby(['phase','rn_level','decision']).size().unstack(fill_value=0).to_csv(D/'second_counts.csv')
 print('Transitions');print(pd.crosstab(v[v.phase=='reserved'].decision_32,v[v.phase=='reserved'].decision))
def access():
 # Create a separate sealed/open comparison of spread with exactly the same numerical decision rule.
 v=pd.read_csv(D/'states.csv');w=pd.read_csv(D/'resolution_values.csv')
 aa=v[v.phase.str.startswith('size')&(v.load=='bath')].copy();aa['pitch_nm']=125.
 ab=w[(w.phase=='62.5nm')&(w.state!='cap')].copy();ab['block']='S01';ab['pitch_nm']=62.5
 aa=pd.concat([aa,ab]);rows=[]
 for (pitch,block,des,size,s),u in aa.groupby(['pitch_nm','block','design_template','box_um','state']):
  g=u.set_index('internal_exchange')
  a=g.loc['sealed'];b=g.loc['connected'];e=paired(a,b)
  rec=dict(pitch_nm=pitch,block=block,family=des,L=size,state=s,sd_sealed=a.fine,sd_connected=b.fine,spread_delta=e['gap'],spread_movement=e['movement'],spread_decision=e['decision'])
  if s=='fill80':
   def vals(q):
    return np.array([read(A/(k+'.json'))['result']['time_fill80'] for k in [q.source,q.coarse_name,q.time_name]])
   U,V=vals(a),vals(b);gap=U-V;movement=np.abs(U[1:]-U[0]).sum()+np.abs(V[1:]-V[0]).sum()
   rec.update(t_sealed=U[0],t_connected=V[0],time_movement=movement,time_gap=gap[0],time_savings=100*gap[0]/U[0],time_decision=bool(a.qualified and b.qualified and min(gap)>0 and gap[0]>movement))
  rows.append(rec)
 df=pd.DataFrame(rows);assert len(df)==116
 df.to_csv(D/'all_access_checks.csv',index=False)
 a=pd.read_csv(D/'access_decision.csv').sort_values(['block','design','L'])
 b=df[(df.pitch_nm==125)&(df.state=='fill80')].sort_values(['block','family','L'])
 assert np.allclose(a.change_pct,-b.time_savings) and np.array_equal(a.supported,b.time_decision)
 # Only nine observations per size, paired within the three realization blocks.
 b.groupby(['family','L']).agg(n=('block','size'),mean_savings=('time_savings','mean'),sd_savings=('time_savings','std'),min_savings=('time_savings','min'),max_savings=('time_savings','max')).to_csv(D/'access_by_family.csv')
 r=pd.read_csv(D/'margins.csv');r[r.phase.str.startswith('size')].groupby(['box_um','internal_exchange','state','decision']).size().unstack(fill_value=0).to_csv(D/'size_rank_counts.csv')
def efficiency():
 r=pd.read_csv(D/'active_ranks.csv')
 rows=[]
 for (target,model),z in r.groupby(['target','model']):
  agg=z.groupby('block').agg(score=('score','min'),cpu=('cpu','sum'),changed=('changed','sum'),signflip=('signflip','sum'),invalid=('ineligible','sum'))
  agg=agg.sort_values('score',kind='stable');assert len(agg)==24
  for frac in [.25,.5,1]:
   lim=frac*agg.cpu.sum()
   q=agg[agg.cpu.cumsum()<=lim+1.e-8]
   rows.append(dict(target=target,model=model,fraction=frac,limit_h=lim/3600,billed_h=q.cpu.sum()/3600,changes=q.changed.sum(),flips=q.signflip.sum(),invalid=q.invalid.sum(),n=len(q),blocks=' '.join(q.index)))
 pd.DataFrame(rows).to_csv(D/'equal_time_budget.csv',index=False)
def summarize():
 for fn in ['prediction_scores','paired_distribution','orientation_counts','second_counts','texture_summary','active_cost','second_scores']:
  v=pd.read_csv(D/(fn+'.csv'))
  if 'phase' in v:v=v[v.phase=='reserved']
  if 'subset' in v:v=v[v.subset=='supported']
  if 'budget' in v:v=v[v.budget==.25].drop(columns=['ids'])
  print(fn);print(v.round(7).to_string(index=False))
if __name__=='__main__':
 for op in sys.argv[1:]:globals()[op]()

