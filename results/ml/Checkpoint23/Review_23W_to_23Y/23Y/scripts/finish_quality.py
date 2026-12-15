"""Verify first, then merge the locked reference tables. Nothing in this file selects cases."""
from quality import *
import screen,matched,rescheck
from late_start import finejob
from itertools import chain
def startup():
 rows=[]
 for t in ['start','early']:
  a=job('R06_12',64,.0003125,end=.01);u=finejob('R06_12',96,.0003125)
  b=finejob('R06_12',128,.0003125);c=finejob('R06_12',128,.000625)
  for h,g,v in [('intermediate',a,u),('doubling',a,b),('time',c,b)]:
   if path(v).exists() and path(g).exists():
    q=compare(g,v,t)
    vals=[]
    for k in [g,v]:
     f=pd.read_csv(R/k['name']/'history.csv')
     vals.append(f.loc[f.time==(.00125 if t=='start' else .0025),'integrated'].iloc[0])
    rows.append(dict(axis=h,source=g['n'],grid=v['n'],passed=row(g)['passed'] and row(v)['passed'],intake=vals[1],intake_rel=vals[0]/vals[1]-1,**q))
 if rows:pd.DataFrame(rows).to_csv(D/'large_startup.csv',index=False)
def audit():
 t=time.time();cpu=time.process_time();collection=[];failed=[]
 for p in sorted(A.glob('*.json')):
  a=read(p)
  if 'job' not in a:continue
  j=a['job'];r=a.get('result',{});src=j['name']
  for key,h in a['src'].items():assert sha(S/(key+'.py'))==h,(key,src)
  assert sha(D/'inputs'/(j['key']+'.npz'))==a['input']
  assert all(sha(R/src/q)==v for q,v in a['files'].items()),src
  if a['status']!='complete':failed.append(src)
  collection.append(dict(**j,status=a['status'],before=a['start'],ended=a['utc'],cpu_s=a['cpu'],gpu_s=a.get('gpu_s',0),elapsed=a['wall'],peak_MB=a['peak_MB'],gpu_peak_MB=a.get('gpu_peak_MB',0),input_hash=a['input'],receipt=sha(p),**r))
 q=pd.DataFrame(collection);q.to_csv(D/'solver_receipts.csv',index=False)
 z=q.groupby(['method','kind','n','dt','raw'],dropna=False).agg(jobs=('name','size'),passes=('passed','sum'),steps=('steps','sum'),CPU_seconds=('cpu_s','sum'),GPU_seconds=('gpu_s','sum'),wall_sum=('elapsed','sum'),peak_MB=('peak_MB','max'),gpu_peak_MB=('gpu_peak_MB','max'))
 z.to_csv(D/'solver_cost.csv')
 files=read(K/'input.json')['hashes']
 assert all(sha(X/k)==v for k,v in files.items())
 assert all(sha(X/k)==v for k,v in read(K/'optical.json')['files'].items())
 for tag in ['bench','pilot','size','hold','option']:
  if not (K/(tag+'_predictions.json')).exists():continue
  validate(tag)
  cutoff=read(K/(tag+'_predictions.json'))['utc']
  g=pd.read_csv(D/(tag+'_forecasts.csv'))
  src=pd.read_csv(D/'states.csv')
  for r in g.itertuples():
   info=src[src.case_id==r.case_id].iloc[0]
   assert sha(A/(info.coarse_name+'.json'))==r.coarse_receipt
   for member in [info.source,info.time_name]:
    if pd.notna(member):assert read(A/(member+'.json'))['start']>cutoff,member
 roles=pd.read_csv(D/'load_status.csv')
 v=read(L/'pre_history.json');z=pd.read_json(L/'progress.jsonl',lines=True)
 save(L/'audit.json',dict(utc=stamp(),wall=time.time()-t,cpu=time.process_time()-cpu,receipts=len(q),invalid=failed,hashed=sum(len(read(p).get('files',{})) for p in A.glob('*.json')),CPU_h=q.cpu_s.sum()/3600,GPU_event_h=q.gpu_s.sum()/3600,maxpeakMB=q.peak_MB.max(),maxgpuMB=q.gpu_peak_MB.max(),steps=q.steps.sum(),AC_all=z.AC.all(),ram_min=z.GiB.min(),protected=v['files']+v['extra'],plans=len(roles),completed=roles.source.notna().sum(),unsupported=(roles.status!='supported screen').sum()))
if __name__=='__main__':
 if 'hold' in sys.argv:evaluate('hold')
 if 'tables' in sys.argv:screen.tables();screen.scale();matched.analyze()
 if 'resolve' in sys.argv:rescheck.oldcheck();rescheck.early();rescheck.compute();startup()
 if 'audit' in sys.argv:audit()
