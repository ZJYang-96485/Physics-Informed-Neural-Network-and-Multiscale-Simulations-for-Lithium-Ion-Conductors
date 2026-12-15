"""Prespecified extension after the early mesh failure.
Use iterative solves to avoid allocating a large sparse direct factor.
"""
from quality import *
from engine import *
import gc
def finejob(key,n,dt,raw=False):
 return job(key,n,dt,end=.0025,raw=raw,method='cg')
def go(key,n,dt,raw=False):
 j=finejob(key,n,dt,raw);p=R/j['name'];p.mkdir(parents=True,exist_ok=True);out=path(j)
 if out.exists() and read(out)['status']=='complete':
  u=read(out);assert u['src']['late_start']==sha(Path(__file__)) and all(sha(p/k)==v for k,v in u['files'].items())
  return
 guard({64:5.,96:8.,128:10.3}[n],600)
 cpu=time.process_time();t=time.time()
 rec=dict(job=j,src={**code(j),'late_start':sha(Path(__file__))},input=sha(D/'inputs'/(key+'.npz')),start=stamp(),before=state(),gpu_s=0)
 try:
  op=make(key,n,dt);old=np.zeros(len(op.g));cap=len(old)*op.h**3;hist=[];tot=0.
  print(j['name'],'assembly',state()['GiB'],flush=True)
  for i in range(1,round(.0025/dt)+1):
   guard(2.,100)
   f,u,d=solve_step(op,old,None,not raw)
   a=f['c'];mean=a.mean();tot+=dt*f['uptake']
   line=dict(k=i,time=i*dt,mean=mean,sd=a.std(),integrated=tot,step_error=abs(mean-old.mean()-dt*f['uptake']/cap),inventory_error=abs(mean-tot/cap),**extremes(f,u),**d)
   line['passed']=checkstep(line);hist.append(line)
   for when,tag in [(.00125,'start'),(.0025,'early')]:
    if abs(when-i*dt)<1.e-12:np.save(p/f'{tag}.npy',np.column_stack((a,f['J'])))
   old=a;del f,u
   print(i,round(time.time()-t),line['passed'],round(line['fraction'],4),state()['GiB'],flush=True)
  b=pd.DataFrame(hist);b.to_csv(p/'history.csv',index=False)
  rec.update(result=dict(steps=i,passed=bool(b.passed.all()),low=b[['cell_min','wall_min','trace_min']].min().min(),high=b[['cell_max','wall_max','trace_max']].max().max(),fraction=b.fraction.max(),law=b.law.max(),local=b.local.max(),balance=b.balance.max(),inventory_error=b.inventory_error.max()),status='complete')
 except Exception:
  rec.update(status='failed',reason=traceback.format_exc());print(rec['reason'],flush=True)
 rec.update(utc=stamp(),wall=time.time()-t,cpu=time.process_time()-cpu,peak_MB=psutil.Process().memory_info().peak_wset/1e6,after=state(),files={k.name:sha(k) for k in p.iterdir() if k.is_file()})
 save(out,rec)
 assert rec['status']=='complete'
if __name__=='__main__':
 go(sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),bool(int(sys.argv[4])))
