"""Load-by-load field checks on identical masks and matched numerical decisions."""
from batches import *
from functools import lru_cache
def matrix(j,state):return np.load(R/j['name']/(state+'.npy'))
@lru_cache(8)
def mask(key,n):
 with np.load(D/'inputs'/(key+'.npz')) as p:m=p['labels']>=0
 for k in range(3):m=m.repeat(n//m.shape[k],axis=k)
 return m
def restrict(q,key,n,m):
 if n==m:return q
 # Exact voxel intersection on fixed master mask.
 a=np.zeros((m,m,m,4));a[mask(key,m)]=q
 if m%n==0:
  k=m//n;v=a.reshape(n,k,n,k,n,k,4).mean((1,3,5))
 else:
  i=np.arange(n)[:,None];j=np.arange(m)[None,:];t=np.maximum(0,np.minimum((i+1)*m,(j+1)*n)-np.maximum(i*m,j*n))/m
  v=a
  for k in range(3):v=np.moveaxis(np.tensordot(t,v,axes=(1,k)),0,k)
 w=v[mask(key,n)];assert abs(w.mean(0)-q.mean(0)).max()<1.e-9
 return w
def compare(a,b,s):
 x=matrix(a,s);y=restrict(matrix(b,s),a['key'],a['n'],b['n'])
 out=dict(before=a['name'],after=b['name'],state=s)
 for k,idx in [('c',slice(None,1)),('J',slice(1,None))]:
  base=np.linalg.norm(y[:,idx])/np.sqrt(len(y));delta=np.linalg.norm(x[:,idx]-y[:,idx])/np.sqrt(len(y))
  out[k+'_L2']=delta/base if base>1.e-10 else np.nan
  out[k+'_rms']=base
 q1,q2=[np.linalg.norm(t[:,1:],axis=1) for t in [x,y]]
 count=max(1,len(y)//10)
 def jac(sign):
  i,j=[np.argpartition(sign*t,count)[:count] for t in [q1,q2]]
  inter=np.intersect1d(i,j,assume_unique=True).size
  return inter/(2*count-inter)
 good=q2>=np.quantile(q2,.9)
 out.update(hot=jac(-1),cold=jac(1),region=abs(q1[good].sum()/q2[good].sum()-1.) if q2[good].sum()>1e-12 else np.nan)
 out['field']=out['c_L2']<.1 and out['J_L2']<.1
 out['local_map']=out['field'] and min(out['hot'],out['cold'])>=.5 and out['region']<.1
 return out
def cuda(key,n,dt=0,beta=.06,ex='inherit_23X'):
 return job(key,n,dt,beta,ex,'cuda')
def states(r,js,changes):
 a,b,t=js
 ch=[a,b]+([t] if t is not None else [])
 if any(not path(j).exists() or read(path(j))['status']!='complete' for j in ch):return []
 u,v=row(a),row(b);w=row(t) if t else v;allsteps=all(q['passed'] for q in (u,v,w))
 states=['cap'] if t is None else ['peak','fill20','fill50','fill80']
 out=[]
 for state in states:
  vals=[]
  for label,old,new in [('mesh',a,b),('time',t,b)]:
   if old is None:continue
   change=compare(old,new,state);vals.append(change);changes.append(dict(case_id=r['case_id'],axis=label,**change))
  q='G' if state=='cap' else 'sd_'+state
  dm=v[q]-u[q];dt=v[q]-w[q]
  ok=allsteps and all(m['field'] for m in vals) and (q!='G' or abs(dm/v[q])<.05)
  # Peak comparisons are event-aligned, never inferred from 80% fill.
  at=[z.get('time_peak',0) for z in (u,v,w)];span=max(at)-min(at)
  before_after=(min(at)>0 and all(z['time_peak']<z['dt']*z['steps'] for z in [u,v,w])) if state=='peak' else True
  out.append(dict(**r,state=state,target=q,coarse=u[q],fine=v[q],time_coarse=w[q],mesh_change=dm,time_change=dt,allowance=abs(dm)+abs(dt),qualified=ok and before_after,local_map=ok and before_after and all(m['local_map'] for m in vals),all_steps=allsteps,source=b['name'],coarse_name=a['name'],time_name=t['name'] if t else '',cpu_reference=v['cpu']+(w['cpu'] if t else 0),cpu_coarse=u['cpu'],G_ratio=abs(dm/v[q]) if q=='G' else np.nan,t_star=v.get('time_'+state),t_L2=v.get('time_'+state,0)*v['L_um']**2 if t else np.nan,peak_time_span=span if state=='peak' else np.nan,peak_fill=v.get('mean_peak') if state=='peak' else np.nan,two_step_checks=len(vals),n=b['n'],dt=b['dt'],area_um2=v['area']*v['L_um']**2 if t else np.nan))
 return out
def paired(a,b):
 gap=a.fine-b.fine;space=a.coarse-b.coarse;timegap=a.time_coarse-b.time_coarse;movement=a.allowance+b.allowance
 stable=gap*space>0 and gap*timegap>0
 qualify=bool(a.qualified and b.qualified)
 d='ineligible' if not qualify else 'sign flip' if not stable else 'abstain' if abs(gap)<=movement else ('positive' if gap>0 else 'negative')
 return dict(plus=a.design_template,minus=b.design_template,positive=a.fine,negative=b.fine,gap=gap,space_gap=space,time_gap=timegap,relative_pct=100*gap/b.fine,mesh_plus=a.mesh_change,mesh_minus=b.mesh_change,time_plus=a.time_change,time_minus=b.time_change,movement=movement,stable=stable,qualified=qualify,local_both=a.local_map and b.local_map,decision=d,plus_case=a.case_id,minus_case=b.case_id,cost_s=a.cpu_reference+b.cpu_reference)
def decisions(df):
 ret=[];by=['phase','block','rn_level','box_um','internal_exchange','state']
 for tup,g in df.groupby(by,dropna=False):
  u=g.set_index('design_template',drop=False)
  plus,minus=('V9430','V9548') if tup[-1]=='cap' else ('V9548','U12')
  entry=dict(zip(by,tup))
  if plus in u.index and minus in u.index:entry.update(paired(u.loc[plus],u.loc[minus]))
  else:entry.update(decision='missing')
  ret.append(entry)
 return pd.DataFrame(ret)
def evaluate(tag):
 z=cases(tag);rows=[];cc=[];finished=[];t0=time.time();cpu=time.process_time()
 for r in z.itertuples():
  js=tuple(build(r,k) if r.load=='bath' or k!='time' else None for k in ['coarse','fine','time'])
  q=states(r._asdict(),js,cc);rows.extend(q)
  if q:finished.append(r.case_id)
 if not rows:return
 df=pd.DataFrame(rows);df.to_csv(D/(tag+'_quality.csv'),index=False)
 pd.DataFrame(cc).to_csv(D/(tag+'_changes.csv'),index=False)
 dd=decisions(df);dd.to_csv(D/(tag+'_decisions.csv'),index=False)
 print(tag,len(finished),'of',len(z));print(pd.crosstab(dd.state,dd.decision))
 save(L/(tag+'_checks.json'),dict(utc=stamp(),wall=time.time()-t0,cpu=time.process_time()-cpu,finished=finished,pending=sorted(set(z.case_id)-set(finished))))
if __name__=='__main__':evaluate(sys.argv[1])
