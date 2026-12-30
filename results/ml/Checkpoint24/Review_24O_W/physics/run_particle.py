"""One immutable solver block. Operating points written only after passing numerical checks."""
import time,csv
from kinetics import *
from legacy import dump
def stamp():
 return {s:hashf(HERE/s)for s in ('kinetics.py','run_particle.py','features.py','legacy.py')}
def guard_write():
 if 'O24_LIVE' in os.environ:
  sys.path.insert(0,os.environ['O24_LIVE'])
  from manage import check,mutex
  with mutex():check(int(os.environ.get('O24_PENDING',96)),os.environ.get('O24_FINISH')=='1')
def packed(p,**kw):
 guard_write()
 p.parent.mkdir(exist_ok=True,parents=True);tmp=p.with_suffix('.new')
 with tmp.open('wb')as f:np.savez_compressed(f,**kw)
 assert tmp.stat().st_size<2**20
 os.replace(tmp,p)
def state(p,I,d):
 a=p.fixed(I);f=p.A*a.j*L**2
 assert abs(a.net-I*p.op.V*L**3/p.cfg.vol)<1.e-20 and np.all(f[~p.op.wet]==0.)
 return dict(event=d,I_A=I,particle_A=a.net,positive_A=f[f>0].sum(),negative_A=f[f<0].sum(),slot_A=f[p.slot].sum(),min_j=a.j.min(),max_j=a.j.max(),qfrac=p.op.q,lag=a.lag,mV=a.mV,uniform=a.uniform,bv=a.defect)
def surface(p,I,d):
 a=p.fixed(I);select=np.isclose(p.pt[:,0],.5,atol=1e-10)
 x=p.pt[select]*L*1e6
 return np.c_[x,p.A[select]*L**2,p.op.g.grain[p.a[select]],a.j[select],C*(a.c-a.xf[select])]
def trial(arm,law,n,d,sub,hist,parent=48,strict=False,save=False):
 p=Particle(arm,n,d,law,parent=parent,strict=strict)
 I=np.repeat(([1,.25,.5]if hist=='A'else [.25,1,.5])+[0],[180*sub,180*sub,120*sub,240*sub])*.001
 dt=.5/sub;results=[];img={}
 for k,i in enumerate(I,1):
  p.advance(dt,i*dt/(F*C*V));t=k*dt
  if t in (90,180,240,242,250,270,300,360):
   results.append(state(p,i,t))
   if save and t in (240,242):img['load'if t==240 else 'two']=surface(p,i,t)
   if t==240:
    u=p.op.u.copy();results.append(state(p,0.,'zero'))
    if save:img['zero']=surface(p,0.,t)
    assert np.array_equal(u,p.op.u)
    if p.law=='coupled':assert results[-1]['negative_A']<0<results[-1]['positive_A']
 assert abs(p.op.q-.1425/(F*C*V))<1.e-12
 return dict(arm=arm,law=law,n=n,d=d,sub=sub,hist=hist,parent=parent,strict=strict,events=results,geometry=p.info['geometry'],audit=p.audit),img
def synthetic(folder,arm,law,n,d,sub,hist,parent,strict):
 path=Path(folder);tag=f'{parent}_{arm}_{law}_{n}_{d}_{sub}_{hist}_{strict}'
 save=parent==48 and hist=='A' and d==0 and n in (32,48,64)and sub==1 and law=='coupled' and not strict
 a,img=trial(arm,law,n,d,sub,hist,parent,bool(strict),save)
 if img:packed(path/(tag+'.npz'),**img)
 guard_write();dump(path/(tag+'.json'),dict(**a,source=stamp()))
 print(tag,a['audit'],flush=True)
def records():
 sys.path.insert(0,str(HERE.parent/'electrode'))
 from e24 import inputs
 return inputs(Path(os.getenv('O24_RAW',Path.home()/'MIW/run_20261228_141819/cache/charge.parquet')))
def history(p,clock):
 states=[];fixed=[];effective=[]
 selected=np.zeros(len(clock.dt),bool);selected[clock.take]=True
 obs=0
 def record(I,k):
  a=p.fixed(I);states.append(a.excess);fixed.append(a.lag)
  effective.append((a.j[p.op.wet].min(),a.j[p.op.wet].max()))
 record(0.,0)
 for j,(dt,dq,ii,q)in enumerate(zip(clock.dt,clock.dq,clock.instant,clock.q)):
  p.advance(dt,dq/(p.cfg.vol*F*C))
  assert abs(p.op.q-q/(p.cfg.vol*F*C))<1.e-10
  if selected[j]:record(ii,j)
 assert len(states)==len(clock.selected)
 return np.asarray(states),np.asarray(fixed),np.array(effective)
def measured(folder,tag,arm,law,n,d,upto,offset=0):
 cfg=setting(tag);p=Particle(arm,n,d,law,cfg);path=Path(folder)
 case=f'{tag}_{law}_{arm}';out=path/(case+'.npz')
 events=records();data=[];scalar=[];peaks=[]
 resume=path/(case+'.checkpoint')
 if resume.is_file():
  with np.load(resume,allow_pickle=False)as z:
   assert str(z['id'])==str([tag,arm,law,n,d,upto,p.info['geometry'],trajectory_sha(events),stamp()])
   p.op.u=z['u'];p.oldj=z['j'];p.op.q=float(z['q']);p.op.t=float(z['t']);p.audit=json.loads(str(z['audit']))
   scalar=json.loads(str(z['scalar']));data=list(np.split(z['data'],z['off'][:-1]));peaks=list(z['peaks'])
 for r in events[len(data):upto]:
  c=make_clock(r,cfg.sub);v,l,j=history(p,c)
  data.append(v);pulse=r['pulse'];idx=np.flatnonzero(np.isin(c.selected,[0,1,2,c.z,c.z+1,c.z+9,c.z+17,c.z+37,c.z+67,c.z+127]))
  assert c.selected[-1]==c.z+len(r['r'])
  for ix in idx:
   kk=c.selected[ix]
   scalar.append([pulse,int(kk),float(c.t[kk]-r['zero']),float(v[ix]),float(l[ix]),float(j[ix,0]),float(j[ix,1])])
  peaks.append([np.min(j),np.max(j)])
  if pulse%6==0 or pulse==2:
   print(case,pulse,round(time.process_time(),1),flush=True)
   if pulse<upto:
    packed(resume,id=str([tag,arm,law,n,d,upto,p.info['geometry'],trajectory_sha(events),stamp()]),u=p.op.u,j=p.oldj,t=p.op.t,q=p.op.q,audit=json.dumps(p.audit,default=float),scalar=json.dumps(scalar),data=np.concatenate(data),off=np.cumsum(list(map(len,data))),peaks=peaks)
 packed(out,excess=np.concatenate(data),offsets=np.cumsum(list(map(len,data))),events=np.asarray(scalar),peaks=peaks,arm=arm,law=law,tag=tag,count=upto,forcing=trajectory_sha(events))
 guard_write();dump(out.with_suffix('.json'),dict(arm=arm,law=law,tag=tag,count=upto,forcing=trajectory_sha(events),n=n,d=d,geometry=p.info['geometry'],sha=hashf(out),source=stamp(),audit=p.audit))
 print(case,p.audit,flush=True)
if __name__=='__main__':
 mode,f,*args=sys.argv[1:]
 if mode=='synthetic':
  a,l,n,d,s,h,b,t=args;synthetic(f,a,l,int(n),int(d),int(s),h,int(b),int(t))
 if mode=='measured':
  tag,a,l,n,d,p=args;measured(f,tag,a,l,int(n),int(d),int(p))
