"""Independent diagonal graph assembly and double-precision GPU PCG for large crystals.
Uses only named run folders and the existing portable environment. No compiled extensions."""
from pathlib import Path
import numpy as np, os, sys, time, hashlib, json, datetime, ctypes, shutil, traceback, csv, io, gc
from scipy import ndimage,sparse
import torch
X=Path(__file__).resolve().parents[1];D=X/'data';K=X/'locks';A=X/'receipts';R=X/'runs';L=X/'logs'
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(p,v):
 t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(v,default=lambda o:o.item(),allow_nan=False,indent=2));os.replace(t,p)
def mem():
 a=(ctypes.c_ulonglong*8)();a[0]=64;ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(a))
 b=(ctypes.c_ubyte*12)();ok=ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(b))
 q=(ctypes.c_ulonglong*10)();q[0]=80
 ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(q),80)
 return a[2]/2**30,bool(ok and b[0]==1),q[1]/1e6
def guard(gb=1.8):
 end=datetime.datetime.fromisoformat(json.loads((L/'pre_history.json').read_text())['deadline']).timestamp()-4500
 while time.time()<end:
  ram,ac,_=mem()
  if ram>=gb and ac and shutil.disk_usage(X).free/2**30>12:return
  time.sleep(8)
 raise TimeoutError('reporting reserve')
def make(key,n,beta,ex):
 with np.load(D/'inputs'/(key+'.npz')) as f:
  a=f['labels'].astype('int32');r=f['R'];bx=float(f['L_um']);slot=f['slot'] if 'slot' in f else np.zeros_like(a,bool)
 assert n%len(a)==0
 for i in range(3):
  slot=slot.repeat(n//len(a[0]) if i==1 else n//a.shape[i],axis=i)
  a=a.repeat(n//a.shape[i],axis=i)
 # Each cell pair is emitted once, positive axis direction.
 solid=a>=0;assert ndimage.label(solid)[1]==1 and a.shape==slot.shape
 air=np.pad(~ndimage.binary_fill_holes(solid),1,constant_values=True);slot=np.pad(slot,1)
 ids=np.full_like(a,-1);c=solid.sum().item();ids[solid]=np.arange(c);ids=np.pad(ids,1,constant_values=-1)
 H=r@np.diag([1.,1.,.125])@r.transpose(0,2,1)
 assert abs(H*(1-np.eye(3))).max()<1e-10
 h=1./n;g=a[solid];ix=np.column_stack(np.where(solid)).astype(np.int32);iv=tuple((ix+1).T)
 dg=np.diagonal(H,axis1=1,axis2=2);jumps=[];diff=[];surf=[];gbxyz=[];count=0;slotcount=0
 for k in range(3):
  for sign in (-1,1):
   t=list(iv);t[k]=t[k]+sign;t=tuple(t)
   other=ids[t];f=(other<0)&air[t]
   mask=slot[t];slotcount+=np.sum(mask&f)
   if ex=='sealed':f&=~mask
   v=np.flatnonzero(f).astype(np.int32);K=2*h*dg[g[v],k];surf.append((v,K,k,sign,ix[v,k]))
   if sign<0:continue
   ia=np.flatnonzero(other>=0).astype(np.int32);ib=other[ia];jump=g[ia]!=g[ib]
   i=ia[~jump];j=ib[~jump];diff.append((i,j,h*dg[g[i],k],k))
   lo=ia[jump];hi=ib[jump];w=np.arange(len(lo),dtype=np.int32)+count
   coord=ix[lo]*2+1;coord[:,k]+=1;gbxyz.append((coord,k));count+=len(lo)
   for p,s in [(lo,1),(hi,-1)]:
    half=1/(2*h*dg[g[p],k]);wt=1/(half+.5*beta/h**2)
    jumps.append((p,w+c,wt,k,s,half))
 # Each Cartesian sheet edge contributes all incident pairs with 2tau/m weights.
 allE=[];allI=[];start=0
 for coords,k in gbxyz:
  for ax in range(3):
   if ax==k:continue
   for s in [-1,1]:
    u=coords.copy();u[:,ax]+=s;allE.append(np.ravel_multi_index(u.T,(2*n+1,)*3).astype('int32'))
    allI.append(np.arange(len(u),dtype=np.int32)+start+c)
  start+=len(coords)
 edges=np.concatenate(allE);order=np.argsort(edges);val=edges[order];ii=np.concatenate(allI)[order]
 edge=np.r_[0,1+np.flatnonzero(np.diff(val))];num=np.diff(np.r_[edge,len(val)]);assert num.max(initial=0)<=4
 links=[]
 for u in range(1,4):
  s=edge[num>u]
  for v in range(u):links.append((ii[s+v],ii[s+u],2*.003*4/bx/num[num>u]))
 return dict(n=n,c=c,m=c+count,slot_faces=slotcount,bx=bx,beta=beta,h=h,diff=diff,jumps=jumps,surf=surf,links=links)
def gpu(x):return torch.as_tensor(x,device='cuda')
def assembly(graph,dt):
 c,m,h,bx=(graph[k] for k in ['c','m','h','bx'])
 mass=h**3/dt if dt else 0.
 sources=np.zeros(m);diag=np.zeros(m);diag[:c]=mass;outer=[]
 for i,g,k,s,coord in graph['surf']:
  if dt:
   strength=bx*.25*h*h;w=g*strength/(g+strength);target=1.
  else:
   active=(k==0)&(coord==(0 if s<0 else graph['n']-1));w=g*active;target=float(s<0)
  diag[i]+=w;sources[i]+=target*w;outer.append((gpu(i),gpu(w),target,k,s,gpu(g)))
 r=graph['diff']+graph['jumps']+graph['links']
 i,j,w=[np.concatenate([val[k] for val in r]) for k in range(3)]
 diag+=np.bincount(i,weights=w,minlength=m)+np.bincount(j,weights=w,minlength=m)
 d=1/np.sqrt(diag)
 # M normalized by diagonal scaling. Sparse matrix is symmetric, including sheet junctions.
 T=sparse.csr_matrix((-w*d[i]*d[j],(i,j)),shape=(m,m));T=T+T.T+sparse.eye(m,format='csr');T.sort_indices()
 G=torch.sparse_csr_tensor(gpu(T.indptr),gpu(T.indices),gpu(T.data),size=T.shape,device='cuda')
 del i,j,w,T
 dif=[(gpu(i),gpu(j),gpu(w),k) for i,j,w,k in graph['diff']]
 jumps=[(gpu(i),gpu(j),gpu(w),k,s,gpu(g)) for i,j,w,k,s,g in graph['jumps']]
 links=[(gpu(i),gpu(j),gpu(w)) for i,j,w in graph['links'] if len(i)]
 return G,gpu(d),gpu(sources),outer,dif,jumps,links,mass
def iterate(G,rhs,x):
 def mul(q):return torch.mv(G,q)
 # explicit residual replacement inside restarts. Every accepted solve checked with an independent face sum.
 norm=torch.linalg.vector_norm(rhs).item();its=0
 for rep in range(4):
  r=rhs-mul(x);p=r.clone();rr=torch.dot(r,r)
  if rr.item()**.5<norm*2.e-12:return x,its
  for j in range(1600):
   q=mul(p);alpha=rr/torch.dot(p,q)
   x+=alpha*p;r-=alpha*q
   val=torch.dot(r,r);p=r+(val/rr)*p;rr=val;its+=1
   if j%12==11 and rr.item()<1.e-24*norm**2:break
 raise ArithmeticError('true residual above limit')
def flux(sol,c0,mesh,op,dt):
 G,d,sources,outer,dif,jumps,links,mass=op
 n,c,m,h,beta=(mesh[k] for k in ['n','c','m','h','beta'])
 u=sol[:c];J=torch.zeros((3,c),device='cuda',dtype=u.dtype);res=torch.zeros_like(sol)
 # Convex pressure traces on ordinary links, ghost walls on Robin faces, positive half-contact resistors.
 mx=lambda x:torch.amax(x.abs())
 peak=[];law=[];halferr=[];lows=[sol.min()];highs=[sol.max()]
 for i,j,w,k in dif:
  q=w*(u[i]-u[j]);peak.append(mx(q))
  res[i]+=q;res[j]-=q;J[k,i]+=q;J[k,j]+=q
  t=(u[i]+u[j])*.5;law.append(mx(2*w*(u[i]-t)-q));law.append(mx(2*w*(u[j]-t)+q))
 for i,j,w,k,s,g in jumps:
  if not len(i):continue
  q=w*(u[i]-sol[j]);peak.append(mx(q));res[i]+=q;res[j]-=q;J[k,i]+=s*q
  wall=u[i]-q*g;lows.append(wall.min());highs.append(wall.max())
  law.append(mx((u[i]-wall)/g-q));halferr.append(mx((wall-sol[j])*(2*h*h/beta)-q))
 for i,j,w in links:
  q=w*(sol[i]-sol[j]);res.index_add_(0,i,q);res.index_add_(0,j,-q)
 exchange=[];cap=[];flowabs=[];extlaw=[]
 for i,w,target,k,s,g in outer:
  if not len(i):continue
  q=w*(u[i]-target);peak.append(mx(q));exchange.append(q.sum());flowabs.append(q.abs().sum())
  res[i]+=q;J[k,i]+=s*q;wall=u[i]-q/g
  lows.append(wall.min());highs.append(wall.max())
  if dt:extlaw.append(mx(q-mesh['bx']*.25*h*h*(wall-1)))
  else:cap.append(q.sum()*s)
  law.append(mx(g*(u[i]-wall)-q))
 scale=torch.stack(peak).max().clamp_min(1.e-12)
 storage=(u-c0)*mass;res[:c]+=storage
 delta=-sum(exchange);net=abs(storage.sum()-delta)/torch.maximum(storage.abs().sum(),sum(flowabs)).clamp_min(1e-12)
 scalars=[u.mean(),u.std(unbiased=False),torch.stack(lows).min(),torch.stack(highs).max(),mx(res[:c])/scale,mx(res[c:])/scale,torch.stack(law).max()/scale,torch.stack(halferr).max()/scale,torch.stack(extlaw).max()/scale if dt else scale*0,net,delta,scale*0 if dt else sum(cap)*.5]
 return dict(zip(['mean','sd','low','high','local','sheet','law','jump','external','balance','uptake','G'],torch.stack(scalars).tolist())),J.T*(.5/h**2)

def solve(key,n,beta,ex,dt,end,mesh):
 name=f'{key}_{n}_{round(dt*1e8)}_{beta:.6f}_{ex[:3]}_cuda'+(f'_e{int(round(end*1e8))}' if end else '')
 d0=D/'inputs'/(key+'.npz');receipt=A/(name+'.json');folder=R/name;folder.mkdir(exist_ok=True)
 src=sha(Path(__file__));cpu=time.process_time();start=time.time()
 if receipt.exists():
  u=json.loads(receipt.read_text());assert u['src']['cuda_check']==src and u['input']==sha(d0)
  if u['status']=='complete':
   assert all(sha(folder/f)==v for f,v in u['files'].items());print(name,'cached');return
  save(L/(name+str(time.time_ns())+'.json'),u)
 job=dict(name=name,key=key,n=n,beta=beta,dt=dt,ex=ex,method='cuda',end=end,kind='bath' if dt else 'directional',L_um=mesh['bx'],tau=.003*4/mesh['bx'],bi=mesh['bx']/4)
 rec=dict(job=job,src={'cuda_check':src},input=sha(d0),start=stamp(),device=torch.cuda.get_device_name(),protocol=sha(K/'input.json'),torch=torch.__version__)
 guard(2.);torch.cuda.reset_peak_memory_stats()
 try:
  beg=torch.cuda.Event(enable_timing=True);fin=torch.cuda.Event(enable_timing=True)
  op=assembly(mesh,dt);G,d,b=op[:3];mass=op[-1];c,m=mesh['c'],mesh['m'];v=c/n**3
  print(name,'setup',round(time.time()-start,1),mem(),flush=True)
  hist=[];snaps={};peak=-1;hold=0;mean0=0;c0=torch.zeros_like(b[:c]);seed=torch.zeros_like(b);previous=None;device_s=0
  def snap(tag,t,a,J):
   snaps[tag]=[t,torch.cat([a[:,None],J],1)]
  for step in range(1,2 if not dt else 1+round((end or 2.5)/dt)):
   if step%12==0:guard(1.7)
   beg.record();rhs=b.clone();rhs[:c]+=c0*mass;rhs*=d
   seed,it=iterate(G,rhs,seed)
   sol=seed*d;a=sol[:c]
   row,J=flux(sol,c0,mesh,op,dt);t=dt*step
   delta=row['uptake']*dt;hold+=delta;mean=row['mean']
   row.update(step=step,time=t,its=it,integrated=hold,step_error=abs(mean-mean0-delta/v) if dt else 0,inventory_error=abs(mean-hold/v) if dt else 0,ordinary=0.,corrections=0,fraction=0.)
   row['passed']=bool(row['low']>=-1e-7 and row['high']<=1+1e-7 and max(row[k] for k in ['balance','inventory_error','step_error'])<.001 and max(row[k] for k in ['local','sheet','jump','external','law'])<1e-6 and np.isfinite(list(row.values())).all());hist.append(row)
   if not dt:snap('cap',0,a,J)
   elif row['sd']>peak:peak=row['sd'];snap('peak',t,a,J)
   if dt and not key.startswith('S'):
    for t0,label in [(.00125,'start'),(.0025,'early'),(.01,'ten'),(.1,'tenth')]:
     if abs(t-t0)<1.e-10:snap(label,t,a,J)
   if dt and previous is not None:
    for f in [.2,.5,.8]:
     if mean0<f<=mean:
      frac=(f-mean0)/(mean-mean0);snap(f'fill{round(f*100)}',t-dt+frac*dt,torch.lerp(c0,a,frac),torch.lerp(previous,J,frac))
   fin.record();fin.synchronize();device_s+=beg.elapsed_time(fin)/1e3
   c0=a;previous=J;mean0=mean
   if step%25==0 or step==1:save(folder/'partial.json',dict(step=step,mean=mean,elapsed=time.time()-start,row=row,utc=stamp()))
   if not dt or (not end and t>=.1 and mean>.92):break
  val=dict(nc=c,unknowns=m,capacity=v,area=sum(len(z[0]) for z in mesh['surf'])/n**2,slot_faces=mesh['slot_faces'],steps=step,passed=all(r['passed'] for r in hist) and (bool(end) or (mean>.92 and 'fill80' in snaps) if dt else row['G']>0),final=mean,correction_steps=0)
  if not dt:val['G']=row['G']
  for tag,(t,raw) in snaps.items():
   mat=raw.cpu().numpy();np.save(folder/(tag+'.npy'),mat)
   if dt:val.update({'time_'+tag:t,'mean_'+tag:mat[:,0].mean(),'sd_'+tag:mat[:,0].std()})
  for k in ['low','high','balance','local','law','sheet','external','ordinary','jump','inventory_error','step_error','fraction','its']:val[k]=(min if k=='low' else max)(r[k] for r in hist)
  with (folder/'history.csv').open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(hist[0]));w.writeheader();w.writerows(hist)
  rec.update(result=val,gpu_s=device_s,status='complete')
  print('done',name,step,round(time.time()-start,1),val['passed'],flush=True)
 except Exception:
  rec.update(status='failed',reason=traceback.format_exc());print(rec['reason'],flush=True)
 rec.update(utc=stamp(),peak_MB=mem()[2],gpu_peak_MB=torch.cuda.max_memory_allocated()/1e6,cpu=time.process_time()-cpu,wall=time.time()-start,files={k.name:sha(k) for k in folder.glob('*') if k.is_file()})
 save(receipt,rec)
 if rec['status']!='complete':raise RuntimeError('failed')
def batch(q):
 cpu=time.process_time();t=time.time()
 for key,n,beta,ex,states in q:
  guard({128:6.5,96:4.8}.get(n,3.5));s=time.time();p=time.process_time();mesh=make(key,n,beta,ex)
  save(L/('mesh_'+key+'_'+str(n)+ex+str(time.time_ns())+'.json'),dict(utc=stamp(),cpu=time.process_time()-p,wall=time.time()-s,peak_MB=mem()[2]))
  for dt,end in states:solve(key,n,beta,ex,dt,end,mesh);gc.collect();torch.cuda.empty_cache()
  del mesh;gc.collect()
 print('batch',time.time()-t,time.process_time()-cpu)
if __name__=='__main__':
 print(mem(),torch.__version__,flush=True)
 batch(json.loads(Path(sys.argv[1]).read_text()))

