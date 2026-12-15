from analyse import *
def decide():
 if (D/'proposal_outcomes.csv').exists():
  old=pd.read_csv(D/'proposal_outcomes.csv').rename(columns={'method':'initial_method'})
  lock=read(L/'stable_tail_lock.json')
  old['use']=np.where(old.seed==lock['stable_GP'],'shared by GP and smallest absolute gap','initial underflow tie diagnostic')
  table('proposal_review',old)
 z=pd.read_csv(D/'run_ledger.csv').set_index('name');q=pd.read_csv(D/'qualification.csv');p=pd.read_csv(D/'paired_design.csv')
 rows=[];weights=[]
 for seed,sub in cases.query("group=='fresh'").groupby('seed'):
  keys=dict(zip(sub.id,sub.index));frames={}
  for i,k in keys.items():
   r=sub.loc[k];weight=np.fromstring(r.volumes,sep=' ');draw=np.fromstring(r.draw,sep=' ',dtype=int)
   unique=np.unique(draw)
   vol=np.array([weight[draw==a].sum() for a in unique])/weight.sum()
   frames[i]=unique,vol
  for i,j in [(9430,9548),(9548,12)]:
   np.testing.assert_equal(frames[i][0],frames[j][0])
   weights.append(dict(seed=seed,a=i,b=j,common=len(frames[i][0]),TV=np.sum(abs(frames[i][1]-frames[j][1]))/2))
  for beta in [.02,.06,.18]:
   for metric in ['G','peak_sd']:
    scores=[];err=[];eligible=True
    for i in [9430,9548,12]:
     k=keys[i]
     if metric=='G':
      t=z.loc[resname(k,32,b=beta,kind='cap')];val=t.fine_G;change=abs(t.fine_G-t.coarse_G)
      eligible=eligible and bool(t.passed)
     else:
      h=q[(q.key==k)&(q.stage=='primary')&(q.beta==beta)].iloc[0]
      val=h.peak_sd;change=sum(abs(z.loc[name,'peak_sd']-val) for name in [h.x,h.y])
      eligible=eligible and bool(h.field and h.hotspot)
     scores.append(val);err.append(change)
    # lower loss is desirable, no mixing of incompatible objectives
    loss=np.array(scores)*(-1 if metric=='G' else 1)
    for m,i in enumerate([9430,9548,12]):
     gap=loss[m]-loss
     rest=np.arange(3)!=m
     e=np.array(err)+err[m]
     rows.append(dict(seed=seed,beta=beta,id=i,quantity=metric,qualified=eligible,response=scores[m],movement=err[m],regret=gap.max(),excess=max(0,(gap-e).max()),envelope=max(0,(gap+e)[rest].max()),resolved_best=bool(((gap+e)[rest]<0).all())))
 table('frame_weight_mismatch',pd.DataFrame(weights));u=pd.DataFrame(rows);table('scenario_regret',u)
 a=u[u.qualified].groupby(['quantity','id']).agg(scenarios=('seed','size'),worst=('regret','max'),excess=('excess','max'),envelope=('envelope','max'),clear_wins=('resolved_best','sum')).reset_index()
 table('regret_summary',a);print(a.to_string(index=False))
 selections=[]
 for (seed,quantity),s in p.query("beta==.06 & quantity in ['G','peak_sd']").groupby(['seed','quantity']):
  targets=['steady'] if quantity=='G' else ['primary','historical_path','bridge','fine']
  s=s.set_index('stage');found=[k for k in targets if k in s.index];names=[s.loc[k,'decision'] for k in found]
  if len(set(names))==1:decision=names[0]
  elif 'unqualified' in names:decision='unqualified'
  elif set(names)>={'positive','negative'}:decision='reversed'
  else:decision='unresolved'
  label='reserve only' if 30000<=seed<230000 else 'nominal only' if seed==-1 else 'matched'
  row=s.loc[found[-1]]
  selections.append(dict(seed=seed,quantity=quantity,domain=label,tested=' '.join(found),levels=' '.join(names),finest_gap=row.gap,finest_allowance=row.movement,finest_decision=row.decision,across_paths=decision,decision=('reversed' if 'reversed' in names or set(names)>={'positive','negative'} else 'unqualified' if 'unqualified' in names else row.decision)))
 table('robust_decisions',pd.DataFrame(selections))
if __name__=='__main__':decide()

