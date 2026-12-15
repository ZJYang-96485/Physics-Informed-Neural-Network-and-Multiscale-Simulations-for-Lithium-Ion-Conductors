from analyse import *
def fieldcheck(p):
 out=[]
 if not (p/'mesh.npz').is_file():return out
 with np.load(p/'mesh.npz') as g:
  n=len(g['labels']);F=g['F'];sh=g['sheet'];ids=g['ix'];gb=g['gb'];active=g['access'];beta=g['beta']
  assert np.array_equal(np.argwhere(g['labels']>=0),ids)
  for state in ['time','fill']:
   with np.load(p/(state+'.npz')) as f:
    q=f['face_flow'];z=f['trace'];j=f['half_jump'];w=f['wall'];outward=f['surface_exchange'];c=f['c'];sheet=f['sheet_current'];vec=np.column_stack([f['J'+a] for a in 'xyz'])
    s=max(abs(q).max(),1.e-12)
    absmax=lambda u:abs(u).max(initial=0.)
    net=scat(len(z),F,q)-outward
    net-=scat(len(z),sh,np.column_stack([sheet,-sheet]))
    e=dict(vector=absmax(vec-q@N*n*n/2),norm=absmax(np.linalg.norm(vec,axis=1)-f['Jmag']),half_jump=absmax(j-beta[F]*q*n*n/2),wall=absmax(w-z[F]-j),contact=absmax(net[gb])/s,ordinary=absmax(net[~gb&~active])/s,exchange=absmax(outward-g['rate']*(z-1))/s,external=absmax(net[active])/s,sheet=absmax(sheet-g['tau']*(z[sh[:,0]]-z[sh[:,1]]))/s)
    assert max(e.values())<1e-6 and np.isfinite(list(e.values())).all()
    if state=='fill':assert abs(c.mean()-.8)<1e-10
    else:assert abs(float(f['time'])-.10)<1e-10
    out.append(dict(name=p.name,state=state,mean=c.mean(),t=float(f['time']),**e))
 return out
def verify():
 a=time.process_time();t=time.time();rows=[];steps=[];files=0;cases_done=0;bad=[];pending=[];expected=set()
 for home in [X,X/'alignment']:
  code=sha(home/'logs/Numerical_lock.json')
  assert read(home/'logs/Numerical_lock.json')['code']==codes()
  for q in (home/'logs').glob('*_queue.json'):
   v=read(q);expected.update(j['name'] for j in v['jobs'])
   pending.extend(j['name'] for j in v['jobs'] if not (home/'receipts'/(j['name']+'.json')).exists())
  for f in sorted((home/'receipts').glob('*.json')):
   u=read(f)
   if 'job' not in u:continue
   j=u['job'];p=home/'runs'/j['name']
   if u['status']!='complete':pending.append(j['name']);continue
   cases_done+=1;files+=len(u['outputs'])
   assert u['input']==sha(home/'data/inputs'/(j['key']+'.npz')) and code==u['lock']
   if not checkfiles(u,p):bad.append(p.name)
   if j['kind']=='cap':continue
   hist=pd.read_csv(p/'history.csv');q=u['result'];b=hist[['wall_min','trace_min','cell_min']].min(axis=1);high=hist[['wall_max','trace_max','cell_max']].max(axis=1)
   balance=abs(j['dt']*hist.net_in.cumsum()-hist.inventory)/q['capacity'];step=abs(j['dt']*hist.net_in-hist.inventory.diff().fillna(hist.inventory.iloc[0]))/q['capacity']
   assert abs(balance.max()-q['inventory_error'])<1e-10
   ok=(b>=-1e-7)&(high<=1+1e-7)&(balance<.001)&(step<.001)&(hist.balance<.001)&(hist[['local','ordinary','sheet','law','external','jump']].max(axis=1)<1e-6)
   assert np.array_equal(ok,hist.passed) and ok.all()==q['passed']
   rows.extend(fieldcheck(p))
   steps.append(dict(name=j['name'],key=j['key'],kind=j['kind'],n=j['n'],dt=j['dt'],low=b.min(),high=high.max(),first_bad=int(hist.loc[~ok,'k'].min()) if not ok.all() else 0,steps=len(ok),failed=(~ok).sum(),inventory=balance.max(),step=step.max(),passed=ok.all(),modified_fraction=hist.fraction.mean(),old_defect=hist.original_law.max(),old_defect_t10=hist.iloc[round(.1/j['dt'])-1].original_law))
 table('snapshot_reconstruction',pd.DataFrame(rows));table('every_step_audit',pd.DataFrame(steps))
 v=read(B/'locked.lock.json')
 assert sha(B/'locked.lock.json')==read(A/'score.json')['lock']
 assert all(sha(B/'locked'/k)==h for k,h in v['files'].items())
 for k,h in read(A/'score.json')['outputs'].items():assert sha((D if k in ('observed_predictions.csv','experimental_scores.csv') else B/'cell2_pilot')/k)==h
 s=dict(utc=stamp(),expected=len(expected),complete=cases_done,outputs=files,full_snapshots=len(rows),unmatched=bad,pending=sorted(set(pending)),lock_files=len(v['files']),pulse_scores='hash matched',step_total=sum(q['steps'] for q in steps),wall_s=time.time()-t,cpu_s=time.process_time()-a)
 print(s);save(A/'inspection.json',s)
 assert not bad and not pending and len(expected)==cases_done
if __name__=='__main__':verify()

