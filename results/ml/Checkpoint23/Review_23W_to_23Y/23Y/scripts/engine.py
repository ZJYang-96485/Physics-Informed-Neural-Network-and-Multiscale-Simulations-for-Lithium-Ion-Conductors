"""23Y paired loads. All results nondimensional unless specified."""
from solver import *
import gc,io
from concurrent.futures import ProcessPoolExecutor,as_completed
from scipy.sparse.linalg import cg
IMP=['core','solver','stencilw','referencew','engine']
def job(key,n,dt=0,beta=.06,ex='inherit_23X',method='hyb',end=0,raw=False,full=False):
 Lg=4 if key[0]!='S' else int(key.split('_')[1])
 kind='bath' if dt else 'directional'
 name=f'{key}_{n}_{int(round(dt*1e8))}_{beta:.6f}_{ex[:3]}_{method}'+(f'_e{int(round(end*1e8))}' if end else '')+('_old' if raw else '')
 return dict(name=name,key=key,n=n,dt=dt,beta=beta,tau=.003*4/Lg,bi=Lg/4,L_um=Lg,ex=ex,kind=kind,method=method,end=end,raw=raw,full=full)
def code(j):
 return {k:sha(S/(k+'.py')) for k in IMP+(['diag'] if j['method']=='fv' else [])}
class HybridSolve:
 def __init__(self,j):
  self.op=op=make(j['key'],j['n'],j['dt'] or None,j['beta'],j['tau'],j['bi'])
  self.j=j;self.size=len(op.g);self.area=geometry(op)['area'];self.na=op.nf;self.slots=0
  assert j['ex'] not in ['sealed','connected']
  self.factor=Factor(op.M) if op.dt else None
 def step(self,c):
  op=self.op
  if self.factor:return solve_step(op,c,self.factor,not self.j['raw'])
  f=op.steady();u=walls(op,f)
  return f,u,dict(fraction=0.,corrections=0,**fluxmetrics(op,f,u))
 def close(self):
  if self.factor:self.factor.close()
 def export(self,p,f,u,t):
  op=self.op;record.F=op.F
  np.savez_compressed(p,**record(f,u,t),ix=op.ix,x=op.x,fc=op.fc,adj=op.adj,F=op.F,gb=op.gb,access=op.access,sheet=op.sheet,beta=op.beta,tau=op.tau,rate=op.rate,labels=op.geo.labels,R=op.geo.R)
def metrics(f,u,diag):
 return dict(low=min(f['c'].min(),u.min(),f['trace'].min()),high=max(f['c'].max(),u.max(),f['trace'].max()),**diag)
def integrate(j,path):
 if j['method']=='fv':
  from diag import Diag
  op=Diag(j)
 else:op=HybridSolve(j)
 n=j['n'];dt=j['dt'];end=j['end'];key=j['key'];h=1/n;capacity=op.size*h**3
 res=dict(nc=op.size,unknowns=op.na,capacity=capacity,area=op.area,slot_faces=op.slots)
 hist=[];c=np.zeros(op.size);mass=0;peak=-1;snaps={};last=None
 def store(tag,b,t):
  snaps[tag]=(t,np.column_stack((b['c'],b['J'])))
 try:
  for k in range(1,2 if not dt else 1+round((end or 2.5)/dt)):
   if k%10==0:guard(1.6,10)
   t=k*dt;f,u,diag=op.step(c);a=f['c'];mean=a.mean();sd=a.std();vol=f.get('uptake',0)*dt;mass+=vol
   line=dict(step=k,time=t,mean=mean,sd=sd,uptake=vol/dt if dt else 0,integrated=mass,step_error=abs((a.mean()-c.mean())-vol/capacity) if dt else 0,inventory_error=abs(mean-mass/capacity) if dt else 0,**metrics(f,u,diag))
   line['passed']=bool(line['low']>=-1e-7 and line['high']<=1+1e-7 and max(line[i] for i in ['step_error','inventory_error','balance'])<.001 and max(line[i] for i in ['law','local','ordinary','sheet','external','jump'])<1e-6 and np.isfinite(list(line.values())).all())
   hist.append(line)
   if not dt:
    res['G']=f['G'];store('cap',f,0)
    if j['full']:op.export(path/'cap_full.npz',f,u,0)
    break
   if sd>peak:peak=sd;store('peak',f,t)
   if key.startswith(('N_','F03','R06')):
    for t0,label in [(.00125,'start'),(.0025,'early'),(.01,'ten'),(.1,'tenth')]:
     if abs(t-t0)<1.e-12:store(label,f,t)
   for m in [.2,.5,.8]:
    tag='fill'+str(round(100*m))
    if mean>=m and tag not in snaps and last is not None and c.mean()<m:
     frac=(m-c.mean())/(mean-c.mean())
     b={s:(1-frac)*last[s]+frac*f[s] for s in ['c','J']}
     store(tag,b,t-dt+frac*dt)
   if j['full'] and abs(t-.1)<1.e-12:op.export(path/'tenth_full.npz',f,u,t)
   if k%50==0:save(path/'partial.json',dict(k=k,t=t,mean=mean,utc=stamp()))
   last=dict(c=a,J=f['J']);c=a
   if not end and t>=.1 and mean>.92:break
 finally:op.close()
 for tag,(t,q) in snaps.items():
  np.save(path/(tag+'.npy'),q)
  if dt:
   res['time_'+tag]=t;res['sd_'+tag]=np.std(q[:,0]);res['mean_'+tag]=np.mean(q[:,0])
 buf=io.StringIO();cw=csv.DictWriter(buf,list(hist[0]),lineterminator='\n');cw.writeheader();cw.writerows(hist);write(path/'history.csv',buf.getvalue())
 res.update(steps=len(hist),passed=all(i['passed'] for i in hist) and (bool(end) or (mean>.92 and 'fill80' in snaps) if dt else f['G']>0),correction_steps=sum(i['corrections']>0 for i in hist),final=mean)
 for k in hist[0]:
  if k not in ['step','time','mean','sd','passed','uptake','integrated']:
   res[k]=(min if k in ['low','predictor_min'] else max)(i[k] for i in hist)
 return res
def launch(j):
 name=j['name'];prefix=R/name;prefix.mkdir(exist_ok=True,parents=True);out=A/(name+'.json')
 p=D/'inputs'/(j['key']+'.npz');src=code(j);finger=sha(p)
 if out.exists():
  old=read(out);assert old['job']==j and old['src']==src and old['input']==finger,name
  if old['status']=='complete':
   assert all(sha(prefix/k)==v for k,v in old['files'].items())
   return name,'cached'
  write(L/(name+'_attempt_'+str(time.time_ns())+'.json'),out.read_bytes())
 guard(3.2 if j['n']<64 else 6.,min(1000,5+(j['n']/32)**4*(40 if j['dt'] else 4)))
 t=time.time();cpu=time.process_time();r=dict(job=j,start=stamp(),input=finger,src=src,gpu_s=0,protocol=sha(K/'input.json'),before=state())
 try:
  r.update(result=integrate(j,prefix),status='complete')
 except Exception:
  r.update(status='failed',reason=traceback.format_exc());print(name,r['reason'][-390:],flush=True)
 r.update(utc=stamp(),wall=time.time()-t,cpu=time.process_time()-cpu,peak_MB=psutil.Process().memory_info().peak_wset/1e6,after=state(),files={p.name:sha(p) for p in prefix.iterdir() if p.is_file()})
 save(out,r);gc.collect()
 return name,r['status']
def run(tag,jobs,workers=4):
 jobs=list({j['name']:j for j in jobs}.values())
 fn=L/(tag+'.json');t=time.time();done={}
 def mark():save(fn,dict(utc=stamp(),wall=time.time()-t,jobs=jobs,finished=done,workers=workers))
 mark()
 with ProcessPoolExecutor(workers) as pool:
  tasks=[pool.submit(launch,j) for j in jobs]
  for task in as_completed(tasks):
   k,v=task.result();done[k]=v;mark()
   if len(done)%20==0:print(tag,len(done),len(jobs),round(time.time()-t),flush=True)
 print(tag,len(jobs),len([s for s in done.values() if s=='failed']),round(time.time()-t,1),flush=True)
def prior():
 for item in ['F03_9548','F03_12','R06_12','N_9548','N_12']:
  for n,dt in [(32,.00125),(32,.000625),(16,.00125)]:
   yield job(item,n,dt,full=n==32 and dt==.00125 and item.startswith('F03'))
  if not item.startswith('N'):
   for n,dt in [(32,.00125),(32,.000625),(64,.0003125)]:
    for raw in [True,False]:yield job(item,n,dt,end=.01,raw=raw)
 for key in ['N_9430','N_9548','F03_9548','F03_12']:
  yield job(key,32)
if __name__=='__main__':
 if sys.argv[1]=='prior':run('prior',[j for j in prior() if j['n']<=32],5)
