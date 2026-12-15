from core import *
for en in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[en]='1'
from solver import *
from concurrent.futures import ProcessPoolExecutor,as_completed
import gc
def codes():return {k:sha(S/k) for k in ['core.py','solver.py','stencilw.py','referencew.py','campaign.py','tests.py','controls.py']}
def freeze():
 assert not (L/'Numerical_lock.json').exists()
 assert read(A/'controls.json')['solver']==sha(S/'solver.py')
 assert sha(D/'cases.csv')==read(L/'Draw_lock.json')['cases']
 save(L/'Numerical_lock.json',dict(utc=stamp(),code=codes(),evidence={k:sha(L/k) for k in ['Draw_lock.json','locality.json']},controls=sha(A/'controls.json'),case_csv=sha(D/'cases.csv'),
 protocol="""Original 23W spectral discretization, backward Euler, direct factor or PCG. Correct only a violating predictor beyond 1e-9 in cells, wall or trace. On affected cells add PSD graph diffusion to H with increasing local rings until admissible. Same reservoir Bi=1, joined sheet .003, beta .06, contrast 8. No clipping. Track both original defect and modified law, jumps, cell and all faces. Admission every step bound 1e-7, cumulative and step inventory and global balance <.001, local and law <1e-6. Report correction extent. Snapshot t=.10 and interpolated mean=.80. Field changes compare components after conservative volume restriction, relative L2 each <.10, reference RMS <=1e-10 uses absolute RMS <=1e-9, no ranks then. Hot/cold top and bottom tenth Jaccard >=.5 and regional relative magnitude <.10 on fine hottest decile. Steady G change <.05 and both strict. Retain W t80<.05 and peak<.10 relative change. Separate numerical scatter budget on each contrast, strict sign stability and |gap| above sum absolute individual last mesh and time movements, even for clear gap-only cancellations. No decision on failed or pending pairs. Reserve 36 rebaths and controls C00..79. Four fresh trios as locked. Separate nominal checks. 32/.00125 primary, 24/.00125 spatial, 32/.0025 time. At least first trio 16/.00125 and 32/.000625 for three levels. Finer tests 48/.00125 and 48/.000625 as resources allow. Steady controls 16->32, decisions 32->64. Fields at first fresh trio regardless of outcome. Other beta values .02 and .18 for sensitivity, no empirical interpretation. Never tune on fresh."""))
def job(key,n=32,dt=.00125,beta=.06,tau=.003,bi=1.,ratio=8.,kind='bath',full=False,movie=False):
 if kind=='cap':dt=0
 name=f'{key}_{kind}_{n}_{round(dt*1e7)}'+''.join(f'_{s}{v:g}' for v,s,r in [(beta,'b',.06),(tau,'s',.003),(bi,'a',1.),(ratio,'r',8.)] if v!=r)
 return dict(name=name,key=key,n=n,dt=dt,beta=beta,tau=tau,bi=bi,ratio=ratio,kind=kind,full=full,movie=movie)
def steady(j,path):
 a=[];extra={}
 for k in [1,2]:
  guard(2.,10);op=make(j['key'],j['n']*k,None,j['beta'],j['tau'],j['bi'],j['ratio'])
  f=op.steady();a.append(rw.reduced(op,f,k))
  for p,v in fluxmetrics(op,f,walls(op,f)).items():extra[p]=max(extra.get(p,0),v)
  if j['full'] and k==2:
   record.F=op.F
   np.savez_compressed(path/'cap.npz',**record(f,walls(op,f),-1),ix=op.ix,labels=op.geo.labels,R=op.geo.R,fc=op.fc,F=op.F,gb=op.gb,sheet=op.sheet,access=op.access,beta=op.beta,tau=op.tau)
  del op,f
 data=rw.assess(*a)
 bal=extra['balance']<.001 and all(v<1e-6 for k,v in extra.items() if k!='balance')
 return dict(**data,passed=bool(data['field'] and bal),**{'both_'+k:v for k,v in extra.items()})
def checkfiles(receipt,folder):return all((folder/k).is_file() and sha(folder/k)==v for k,v in receipt['outputs'].items())
def execute(j):
 key=j['key'];name=j['name'];path=R/name;rec=A/(name+'.json');guard(3,20)
 sig=sha(D/'inputs'/(key+'.npz'));code=sha(L/'Numerical_lock.json')
 assert codes()==read(L/'Numerical_lock.json')['code']
 if rec.exists():
  old=read(rec)
  if old['job']==j and old['input']==sig and old['lock']==code and old['status']=='complete' and checkfiles(old,path):return name,'cached',old['result']['passed'],0.,0.
  if old['status']=='complete':raise ValueError('stale completed record, use separate run '+name)
  save(L/(name+'_prior_'+str(time.time_ns())+'.json'),old)
 path.mkdir(parents=True,exist_ok=True);t=time.time();a=time.process_time()
 r=dict(job=j,lock=code,input=sig,start=stamp(),status='pending')
 save(rec,r)
 try:
  if j['kind']=='cap':s=steady(j,path)
  else:
   op=make(key,j['n'],j['dt'],j['beta'],j['tau'],j['bi'],j['ratio'])
   s,h=bath(op,path,j['kind']!='old',j['movie'],j['full'])
  r.update(status='complete',result=s,reason='passed applicable within-run checks' if s['passed'] else ('uncorrected bound diagnostic' if j['kind']=='old' else 'failed applicable numerical gates'))
 except Exception:
  r.update(status='failed',reason=traceback.format_exc())
 r.update(outputs={p.name:sha(p) for p in path.iterdir() if p.is_file() and not p.name.endswith('.pending')},cpu_s=time.process_time()-a,wall_s=time.time()-t,peak_MiB=psutil.Process().memory_info().peak_wset/2**20,end=stamp())
 save(rec,r);gc.collect()
 return name,r['status'],r.get('result',{}).get('passed',False),round(r['wall_s'],2),round(r['peak_MiB'])
def run(tag,jobs,workers,estimate):
 t=time.time();lock=read(L/'Numerical_lock.json')
 assert lock['code']==codes() and lock['case_csv']==sha(D/'cases.csv')
 cases={r['case']:r for r in csv.DictReader((D/'cases.csv').open())}
 assert all(sha(D/'inputs'/(j['key']+'.npz'))==cases[j['key']]['sha'] for j in jobs)
 todo=list(jobs);complete=[];out=L/(tag+'_queue.json')
 def update():save(out,dict(tag=tag,start=t,jobs=jobs,workers=workers,wall=time.time()-t,completed=complete,remaining=[j['name'] for j in todo],system=state()))
 update()
 with ProcessPoolExecutor(max_workers=workers) as pool:
  fs={}
  while todo or fs:
   st=state()
   while todo and len(fs)<workers and (os.getenv('REPRO_23X') or (time.time()+estimate<STOP and st['AC'] and st['GiB']>4 and st['disk']>12)):
    j=todo.pop(0);fs[pool.submit(execute,j)]=j
   if not fs:
    if time.time()+estimate>=STOP:break
    time.sleep(12);continue
   u=next(as_completed(fs));j=fs.pop(u)
   try:r=u.result()
   except Exception:r=(j['name'],' exception '+traceback.format_exc(),False,0,0)
   print(stamp(),*r,flush=True);complete.append(r);update()
 update()
def groups(tag):
 keys=[r['case'] for r in csv.DictReader((D/'cases.csv').open())];pick=lambda s:[k for k in keys if k[0] in s]
 if tag=='steady':return [job(k,16,kind='cap') for k in pick('C')]
 if tag=='drive':return [job(k,32,kind='cap',full=k.startswith('F00_')) for k in pick('RFN')]
 if tag=='stress':return [job(k,n,dt,kind=m) for k in pick('R')[:3] for n,dt,m in [(32,.00125,'old'),(32,.000625,'bath'),(16,.00125,'bath')]]
 if tag=='original':return [job(k,kind='old') for k in pick('R')[3:]]
 if tag=='pilot':return [job(k,full=True) for k in pick('R')[:3]]
 if tag=='primary':return [job(k,full=True,movie=k.startswith('F00_')) for k in pick('RFN')]
 if tag=='space':return [job(k,24) for k in pick('RFN')]
 if tag=='time':return [job(k,32,.0025) for k in pick('RFN')]
 raise ValueError(tag)
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 else:run(sys.argv[1],groups(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))

