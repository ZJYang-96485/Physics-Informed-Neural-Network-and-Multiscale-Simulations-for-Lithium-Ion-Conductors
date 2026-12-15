"""Independent cell-centered assembly for the diagonal nominal tensor case only.
Shares the 23W face indexing and linear algebra backend, no hybrid trace matrix.
"""
from analyse import *
from stencilw import topology
from itertools import combinations
home=X/'independent';out=home/'runs';log=home/'receipts';proto=home/'lock.json'
def solve(i,n,dt,folder):
 key=f'N_{i}';p=D/'inputs'/(key+'.npz')
 with np.load(p) as a:lab=a['labels'];r=a['R']
 for j in range(3):lab=np.repeat(lab,n//8,axis=j)
 ix,g,F,coords,ax,adj,pair,gb,ext,access=topology(SimpleNamespace(labels=lab))
 H=r@np.diag([1.,1.,.125])@r.transpose(0,2,1)
 assert abs(H*(1-np.eye(3))).max()<1e-14
 assert ndimage.label(lab>=0)[1]==1
 h=1/n;nc=len(ix);nf=len(ax);na=gb.sum();mass=h**3/dt
 # Independent resistance graph. Unknowns are cell concentrations and one midpoint per GB face.
 u=np.where(gb)[0];ca,cb=adj[gb].T
 ordinary=~(gb|ext);la,lb=adj[ordinary].T;extcell=adj[ext].max(1)
 k=np.repeat(np.diagonal(H,axis1=1,axis2=2)[g],2,axis=1)*2*h
 half=.03/h**2;side=np.where(adj[:,0]>=0,0,1)
 K0=k[adj[:,0],2*ax+1];K1=k[adj[:,1],2*ax]
 A0=K0[ordinary];A1=K1[ordinary]
 Ko=A0*A1/(A0+A1);Kg0=1/(1/K0[gb]+half);Kg1=1/(1/K1[gb]+half)
 Ke=np.where(side[ext]==0,K0[ext],K1[ext]);bi=access[ext]*h*h;Ks=bi*Ke/(bi+Ke)
 # Join all incident sheet facets along each mesh edge, with no extra end term.
 edge_map={}
 for t,f in enumerate(u):
  for d in range(3):
   if d==ax[f]:continue
   for b in (-1,1):
    xyz=coords[f].copy();xyz[d]+=b
    edge_map.setdefault(tuple(xyz),[]).append(t)
 edges=[(a,b,.006/len(q)) for q in edge_map.values() for a,b in combinations(q,2)]
 sa,sb,sw=np.array(edges).T;sa=sa.astype(int);sb=sb.astype(int)
 gc.collect()
 sheet_nodes=nc+np.arange(na)
 left=np.concatenate([la,ca,cb,sa+nc]);right=np.concatenate([lb,sheet_nodes,sheet_nodes,sb+nc]);wt=np.concatenate([Ko,Kg0,Kg1,sw])
 source=np.bincount(extcell,weights=Ks,minlength=nc+na)
 diag=source+np.bincount(left,weights=wt,minlength=nc+na)+np.bincount(right,weights=wt,minlength=nc+na);diag[:nc]+=mass
 M=sparse.coo_matrix((-wt,(left,right)),shape=(nc+na,)*2).tocsr();M=M+M.T+sparse.diags(diag)
 assert np.max(M.data)>0
 del left,right,wt,edge_map,edges
 T=Factor(M);T.close() if False else None
 z=np.empty(nf);gmask=gb[F];tgt=np.flatnonzero(gmask.ravel())
 wallR=gmask*half
 W=1/(1/k+wallR);c=np.zeros(nc);hist=[];tot=0.;last=None;frames={};volume=nc*h**3
 def mx(x):return np.max(np.abs(x),initial=0)
 try:
  for step in range(1,round(2.5/dt)+1):
   if step%12==0:guard(1.75,10)
   t=step*dt;rhs=source.copy();rhs[:nc]+=c*mass
   sol=T.solve(rhs);a=sol[:nc];b=sol[nc:]
   z[gb]=b;z[ordinary]=(A0*a[la]+A1*a[lb])/(A0+A1);z[ext]=(Ke*a[extcell]+bi)/(Ke+bi)
   trace=z[F];q=W*(a[:,None]-trace);u=trace+q*wallR
   flow=Ks*(1.-a[extcell]);bnd=np.zeros(nf);bnd[ext]=-flow
   sheet=sw*(b[sa]-b[sb]);div=np.bincount(sa,weights=sheet,minlength=na)-np.bincount(sb,weights=sheet,minlength=na)
   fb=scat(nf,F,q)-bnd;fb[gb]-=div
   scale=max(mx(q),1.e-12);law=mx(k*(a[:,None]-u)-q)/scale;halfcheck=mx((u.ravel()[tgt]-trace.ravel()[tgt])/half-q.ravel()[tgt])/scale
   ct=mass*(a-c);delta=flow.sum();tot+=dt*delta;mean=a.mean()
   dx=dict(time=t,mean=mean,sd=a.std(),low=min(a.min(),z.min(),u.min()),high=max(a.max(),z.max(),u.max()),law=law,jump=halfcheck,local=mx(q.sum(1)+ct)/scale,contact=mx(fb[gb])/scale,external=mx(fb[ext])/scale,ordinary=mx(fb[ordinary])/scale,step_error=abs(ct.sum()-delta)*dt/volume,balance=abs(ct.sum()-delta)/max(abs(ct).sum(),abs(flow).sum(),1e-12),inventory_error=abs(mean-tot/volume))
   dx['passed']=bool(dx['low']>=-1e-7 and dx['high']<=1+1e-7 and max(dx[k] for k in ['step_error','balance','inventory_error'])<.001 and max(dx[k] for k in ['law','jump','local','contact','external','ordinary'])<1e-6 and np.isfinite(list(dx.values())).all())
   hist.append(dx)
   if step==round(.1/dt):frames['time']=(a.copy(),q@N/(2*h*h),t)
   if mean>=.8 and 'fill' not in frames:
    ratio=(.8-c.mean())/(mean-c.mean());frames['fill']=((1-ratio)*c+ratio*a,((1-ratio)*last+ratio*q)@N/(2*h*h),t-dt+ratio*dt)
   if step%100==0:save(folder/'progress.json',dict(utc=stamp(),step=step,mean=mean,passed=dx['passed']))
   c=a;last=q
   if mean>.92 and t>=.1:break
 finally:T.close()
 v=pd.DataFrame(hist);write(folder/'history.csv',v.to_csv(index=False))
 for state,(a,J,t) in frames.items():np.savez(folder/(state+'.npz'),c=a,J=J,time=t)
 return dict(nc=nc,unknowns=nc+na,steps=len(v),passed=bool(v.passed.all() and len(frames)==2),low=v.low.min(),high=v.high.max(),worst_law=v.law.max(),worst_local=v[['jump','local','contact','ordinary','external']].max().max(),worst_inventory=v.inventory_error.max(),peak_sd=v.sd.max(),t80=np.interp(.8,v['mean'],v.time),sd80=np.interp(.8,v['mean'],v.sd))
def go(j):
 i,n,dt=j;key=f'N_{i}_fv_{n}_{round(dt*1e7)}';p=out/key;r=log/(key+'.json')
 cfg=dict(key=key,id=i,n=n,dt=dt,input=sha(D/'inputs'/f'N_{i}.npz'),revision=sha(__file__),lock=sha(proto))
 if r.exists():
  s=read(r)
  if s['status']=='complete':
   assert all(s[k]==v for k,v in cfg.items()) and checkfiles(s,p);return 'cached',key
  save(home/f'{key}_{time.time_ns()}.json',s)
 guard(5,800);p.mkdir(exist_ok=True,parents=True)
 a=time.process_time();t=time.time();save(r,dict(**cfg,status='pending',utc=stamp()))
 try:s=solve(i,n,dt,p);status='complete'
 except Exception:s=dict(passed=False,reason=traceback.format_exc());status='failed'
 obj=dict(**cfg,status=status,utc=stamp(),result=s,cpu_s=time.process_time()-a,wall_s=time.time()-t,peak_MiB=psutil.Process().memory_info().peak_wset/2**20,outputs={k.name:sha(k) for k in p.iterdir()})
 save(r,obj);return key,s,round(obj['wall_s'],1),round(obj['peak_MiB'])
if __name__=='__main__':
 jobs=[(i,n,t) for n,t in [(32,.00125),(64,.000625),(64,.0003125)] for i in [9548,12]]
 if sys.argv[1]=='check':
  assert not proto.exists()
  save(proto,dict(utc=stamp(),script=sha(__file__),cases=jobs,aim='Post-primary check on thin nominal margin. Independent diagonal resistance graph. Match 32 to hybrid first, then 48 to 64 at .000625 and 64 time halving. Same criteria as primary. No changed data or other generalization.'))
  for j in jobs[:2]:print(go(j),flush=True)
 else:
  assert read(proto)['script']==sha(__file__)
  for i,n,t in jobs[:2]:
   a=read(log/f'N_{i}_fv_32_12500.json')['result'];b=read(A/f'N_{i}_bath_32_12500.json')['result']
   assert a['passed'] and abs(a['peak_sd']-b['peak_sd'])<1e-9 and abs(a['t80']-b['t80'])<1e-9
  with ProcessPoolExecutor(max_workers=2) as pool:
   for u in pool.map(go,jobs[2:]):print(u,flush=True)

