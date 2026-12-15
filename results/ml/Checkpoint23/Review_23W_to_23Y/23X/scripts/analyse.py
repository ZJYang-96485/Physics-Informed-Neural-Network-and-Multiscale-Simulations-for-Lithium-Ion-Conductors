from campaign import *
from benchmarks import table,pd
from functools import lru_cache
cases=pd.read_csv(D/'cases.csv').set_index('case')
def ledger():
 rows=[]
 for p in A.glob('*.json'):
  u=read(p)
  if 'job' not in u:continue
  j=u['job'];k=j['key'];r=cases.loc[k]
  rows.append(dict(**j,id=r.id,group=r.group,seed=r.seed,status=u['status'],cpu_s=u.get('cpu_s',0),wall_s=u.get('wall_s',0),peak_MiB=u.get('peak_MiB'),reason=u.get('reason'),**u.get('result',{})))
 z=pd.DataFrame(rows).sort_values('name')
 table('run_ledger',z)
 return z[z.status=='complete'].set_index('name')
def resname(k,n=32,t=.00125,b=.06,kind='bath'):return job(k,n,t,beta=b,kind=kind)['name']
@lru_cache(None)
def mapping(n,m):
 # exact intersection length / target width. x,y,z are normalized to [0,1].
 y=np.arange(n)[:,None];x=np.arange(m)[None,:]
 return np.maximum(0.,np.minimum((y+1)*m,(x+1)*n)-np.maximum(y*m,x*n))/m
@lru_cache(14)
def idx(k,n):
 with np.load(D/'inputs'/(k+'.npz')) as p:l=p['labels']
 for i in range(3):l=np.repeat(l,n//l.shape[i],axis=i)
 return l>=0
def restrict(u,k,n,m):
 if n==m:return u
 T=mapping(n,m);v=np.zeros((m,m,m,u.shape[1]));v[idx(k,m)]=u
 # Contract one axis at a time.
 for ax in [0,1,2]:
  v=np.moveaxis(np.tensordot(T,v,axes=(1,ax)),0,ax)
 w=v[idx(k,n)]
 assert abs(w.mean(0)-u.mean(0)).max()<1e-10
 return w
def fields(r,state):
 with np.load(R/r.name/(state+'.npz')) as p:
  J=p['J'] if 'J' in p else np.column_stack([p['J'+s] for s in 'xyz'])
  return np.column_stack((p['c'],J))
def measure(u,v):
 r={}
 for k,i in [('c',slice(0,1)),('J',slice(1,None))]:
  mag=np.linalg.norm(v[:,i])/np.sqrt(len(v));diff=np.linalg.norm(u[:,i]-v[:,i])/np.sqrt(len(v))
  r[k+'_RMS']=diff;r[k+'_L2']=diff/mag if mag>1e-10 else np.nan
  r[k+'_pass']=bool(diff/mag<.10 if mag>1e-10 else diff<=1e-9)
 r['field']=r['c_pass'] and r['J_pass']
 if mag<=1e-10:return dict(**r,hotspot=False,rank=False)
 p,q=[np.linalg.norm(t[:,1:],axis=1) for t in [u,v]]
 def jac(s):
  m=max(1,len(p)//10);a,b=[np.argsort(s*t)[:m] for t in [p,q]];com=np.intersect1d(a,b,assume_unique=True).size
  return com/(2*m-com)
 mask=q>=np.quantile(q,.90)
 h,c,reg=jac(-1),jac(1),abs(p[mask].sum()/q[mask].sum()-1)
 return dict(**r,rank=True,hot_Jaccard=h,cold_Jaccard=c,regional=reg,hotspot=bool(r['field'] and min(c,h)>=.5 and reg<.1))
def transitions(z):
 a=[];memo={}
 for key,r in z.query("kind=='bath'").iterrows():
  n=r.n;t=r['dt'];b=r.beta;k=r.key
  for m,dt in [(n,2*t)]+([(24,t),(16,t)] if n==32 else [(32,t)] if n==48 else [(16,t)] if n==24 else []):
   left=resname(k,m,dt,b)
   if left not in z.index:continue
   l=z.loc[left]
   for st in ['time','fill']:
    tag=left+'--'+key+'--'+st;cache=B/'changes'/(tag+'.json')
    pair=[sha(A/(q+'.json')) for q in [left,key]]+[sha(__file__)]
    if cache.exists() and (g:=read(cache))['sig']==pair:e=g['metrics']
    else:
     u=fields(l,st);v=restrict(fields(r,st),k,m,n)
     e=measure(u,v);save(cache,dict(sig=pair,metrics=e))
    a.append(dict(key=k,beta=b,kind='time' if n==m else 'mesh',before=left,after=key,state=st,from_n=m,to_n=n,from_t=dt,to_t=t,both=bool(l.passed and r.passed),**e))
 q=pd.DataFrame(a)
 if len(q):table('field_changes',q)
 return q
def qualification(z,ch):
 tr={}
 for (x,y),s in ch.groupby(['before','after']):tr[x,y]=[s.both.all() and s.field.all() and len(s)==2,s.hotspot.all()]
 stages={'primary':((24,.00125),(32,.0025),(32,.00125)),'fine':((32,.000625),(48,.00125),(48,.000625)),'historical_path':((24,.0025),(32,.0025),(32,.00125)),'bridge':((32,.00125),(48,.00125),(48,.000625))}
 rows=[]
 for k,r in cases.iterrows():
  for b in ([.06] if r.group not in ['nominal','fresh'] else [.02,.06,.18]):
   for stage,steps in stages.items():
    names=[resname(k,n,t,b) for n,t in steps]
    if not all(n in z.index for n in names):continue
    x,y,u=[z.loc[q] for q in names];sx,ty,end=names
    pairs=[(sx,ty if stage in ['historical_path','bridge'] else end),(ty,end)]
    tm=[];metric={'peak_sd':.1,'t80':.05}
    for pre,post in pairs:
     tm.extend([abs(z.loc[pre,v]/z.loc[post,v]-1)<tol for v,tol in metric.items()])
    passed=bool(all(q.passed for q in [x,y,u]) and all(tm));field=bool(passed and all(tr[p][0] for p in pairs))
    hotspot=field and all(tr[p][1] for p in pairs)
    rows.append(dict(key=k,seed=r.seed,id=r.id,group=r.group,beta=b,stage=stage,x=sx,y=ty,final=end,scalar=passed,field=field,hotspot=hotspot,**{m:u[m] for m in ['peak_sd','t80','sd80','capacity','closed_pores','inaccessible','t_peak']}))
 q=pd.DataFrame(rows)
 if len(q):table('qualification',q)
 return q
def pair_rows(z,q):
 out=[]
 for seed,g in cases.query("group!='control'").groupby('seed'):
  keys=dict(zip(g.id,g.index));group=g.group.iloc[0]
  for b in ([.06] if group=='reserve' else [.02,.06,.18]):
   for stage in ['primary','fine','historical_path','bridge','steady']:
    for metric,i,j in ([('G',9430,9548),('G_aux',9548,12)] if stage=='steady' else [('peak_sd',9548,12),('t80',9548,12),('sd80',9548,12)]):
     v=[];passed=[];hot=[];sources=[]
     for k in [keys[i],keys[j]]:
      if stage=='steady':
       name=resname(k,32,b=b,kind='cap')
       if name not in z.index:continue
       r=z.loc[name];v.append([r.coarse_G,r.fine_G,r.fine_G]);passed.append(r.passed);hot.append(r.passed);sources.append(name)
      else:
       a=q[(q.key==k)&(q.beta==b)&(q.stage==stage)]
       if not len(a):continue
       r=a.iloc[0];v.append([z.loc[r[t],metric] for t in ['x','y','final']]);passed.append(r.field);hot.append(r.hotspot);sources.append(r.final)
     if len(v)!=2:continue
     v=np.array(v);h0,h1,h=v[0]-v[1]
     ds=v[:,1 if stage in ['steady','historical_path','bridge'] else 2]-v[:,0];dt=v[:,2]-v[:,1]
     movement=sum(abs(ds))+sum(abs(dt));paired=abs(ds[0]-ds[1])+abs(dt[0]-dt[1])
     stable=h*h0>0 and h*h1>0
     decision='unqualified' if not all(passed) else 'reversed' if not stable else 'unresolved' if abs(h)<=movement else 'positive' if h>0 else 'negative'
     out.append(dict(group=group,seed=seed,beta=b,stage=stage,quantity=metric,plus=i,minus=j,positive=v[0,2],negative=v[1,2],gap=h,space_gap=h0,other_gap=h1,space_plus=ds[0],space_minus=ds[1],time_plus=dt[0],time_minus=dt[1],movement=movement,paired_movement=paired,qualified=all(passed),hotspots=all(hot),stable=stable,decision=decision,plus_source=sources[0],minus_source=sources[1]))
 p=pd.DataFrame(out)
 if len(p):table('paired_design',p)
 return p
def audit(z):
 a=cases.query("group=='control'").copy();a['new_G']=[z.loc[resname(k,16,kind='cap'),'fine_G'] for k in a.index];a['pass']=[z.loc[resname(k,16,kind='cap'),'passed'] for k in a.index];a['error']=a.new_G-a.old_G
 table('steady_controls',a.reset_index());print('controls',a['pass'].sum(),abs(a.error).max())
 h=pd.read_csv(D/'W_steady.csv').query('ratio==8').set_index(['rep','id']);rows=[]
 for k,r in cases.query("group=='reserve'").iterrows():
  s=h.loc[(r.seed,r.id)];u=z.loc[resname(k)] if resname(k) in z.index else None
  q=dict(key=k,old_bound=s.pulse_bound_6,prior_peak=s.peak_sd_6)
  for f in ['cap','old','bath']:
   name=resname(k,kind=f)
   if name not in z.index:continue
   b=z.loc[name];q[f+'_passed']=b.passed
   if f=='cap':q.update(G_error=b.fine_G-s.fine_G)
   if f=='old':q.update(old_bound_error=max(-b.cell_min,-b.trace_min,-b.wall_min,b.cell_max-1,b.trace_max-1,b.wall_max-1)-s.pulse_bound_6,replay_peak_error=b.peak_sd-s.peak_sd_6)
   if f=='bath':q.update(peak_change=b.peak_sd-s.peak_sd_6,t80_change=b.t80-s.t80_6,max_corrected=b.max_fraction)
  rows.append(q)
 table('replay_audit',pd.DataFrame(rows))
def main():
 z=ledger();z=z.query('bi==1 & ratio==8 & tau==.003 & beta in [.06,.02,.18]');audit(z);ch=transitions(z)
 if not len(ch):return
 q=qualification(z,ch)
 if len(q):
  print(q.groupby(['stage','beta','group'])[['scalar','field','hotspot']].sum())
  p=pair_rows(z,q);print(p.query("quantity in ['G','peak_sd'] and beta==.06").groupby(['stage','group','decision']).size().to_dict())
if __name__=='__main__':main()

