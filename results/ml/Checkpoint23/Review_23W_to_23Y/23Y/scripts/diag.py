"""Independent diagonal cell/GB graph, based on 23X independent.py.
Shares topology only. Eliminate ordinary and exterior walls analytically.
"""
from solver import *
from stencilw import topology
from scipy.sparse.linalg import cg,LinearOperator
class Diag:
 def __init__(self,j):
  n=j['n'];dt=j['dt'];h=1/n
  with np.load(D/'inputs'/(j['key']+'.npz')) as q:
   lab=q['labels'];R0=q['R'];slot=q['slot'] if 'slot' in q else np.zeros_like(lab,bool)
  for i in range(3):
   slot=np.repeat(slot,n//lab.shape[i],axis=i);lab=np.repeat(lab,n//lab.shape[i],axis=i)
  assert len(lab)==n and ndimage.label(lab>=0)[1]==1
  ix,g,F,coords,ax,adj,pair,gb,ext,access=topology(SimpleNamespace(labels=lab))
  H=R0@np.diag([1.,1.,.125])@R0.transpose(0,2,1)
  assert abs(H*(1-np.eye(3))).max()<1e-13
  missing=coords[ext]//2-np.eye(3,dtype=int)[ax[ext]]*(adj[ext,0]<0)[:,None]
  internal=np.pad(slot,1)[tuple((missing+1).T)]
  assert (access[ext]|~internal).all()
  if j['ex']=='sealed':access[ext]&=~internal
  self.slots=int(internal.sum());self.area=(access.sum() if dt else ((coords[ext,0]==0)|(coords[ext,0]==2*n)).sum())*h*h
  nc=len(ix);nf=len(ax);na=gb.sum();mass=h**3/dt if dt else 0.
  ca,cb=adj[gb].T
  ordinary=~(gb|ext);la,lb=adj[ordinary].T;extcell=adj[ext].max(1)
  k=np.repeat(np.diagonal(H,axis1=1,axis2=2)[g],2,axis=1)*2*h
  half=.5*j['beta']/h**2
  K0=k[adj[:,0],2*ax+1];K1=k[adj[:,1],2*ax]
  A0=K0[ordinary];A1=K1[ordinary]
  Ko=A0*A1/(A0+A1);Kg0=1/(1/K0[gb]+half);Kg1=1/(1/K1[gb]+half)
  Ke=np.where(adj[ext,0]>=0,K0[ext],K1[ext])
  lo=coords[ext,0]==0;hi=coords[ext,0]==2*n
  bi=access[ext]*(j['bi']*h*h)
  Ks=bi*Ke/(bi+Ke) if dt else Ke*(lo|hi)
  bath=np.ones_like(Ks) if dt else lo.astype(float)
  # Encode each mid-edge and join all incident sheet neighbours once.
  gu=np.flatnonzero(gb);aa=ax[gu];qc=coords[gu];edges=[]
  for i in [1,2]:
   for s in [-1,1]:
    v=qc.copy();v[np.arange(na),(aa+i)%3]+=s;edges.append(np.ravel_multi_index(v.T,(2*n+1,)*3))
  aedge=np.concatenate(edges);index=np.argsort(aedge);val=aedge[index];index%=na
  leftedge=np.r_[0,1+np.flatnonzero(np.diff(val))];num=np.diff(np.r_[leftedge,len(val)])
  sa=[];sb=[];sw=[]
  for k1 in range(1,4):
   sel=leftedge[num>k1]
   for k2 in range(k1):
    sa.append(index[sel+k2]);sb.append(index[sel+k1]);sw.append(2*j['tau']/num[num>k1])
  assert num.max(initial=0)<=4
  sa,sb,sw=map(np.concatenate,(sa,sb,sw))
  sheet_nodes=nc+np.arange(na)
  left=np.concatenate([la,ca,cb,sa+nc]);right=np.concatenate([lb,sheet_nodes,sheet_nodes,sb+nc]);wt=np.concatenate([Ko,Kg0,Kg1,sw])
  source=np.bincount(extcell,weights=Ks*bath,minlength=nc+na)
  main=np.bincount(extcell,weights=Ks,minlength=nc+na)+np.bincount(left,weights=wt,minlength=nc+na)+np.bincount(right,weights=wt,minlength=nc+na);main[:nc]+=mass
  M=sparse.coo_matrix((-wt,(left,right)),shape=(nc+na,)*2).tocsr();M=M+M.T+sparse.diags(main)
  del left,right,wt,K0,K1,Ko,Kg0,Kg1,pair,edges,index,val,aedge
  z=np.empty(nf);gmask=gb[F];tgt=np.flatnonzero(gmask.ravel())
  wallR=gmask*half;W=1/(1/k+wallR)
  self.size=nc;self.na=nc+na;self.f=None
  if n<=64 and dt:self.f=Factor(M)
  else:
   pc=1/main;pre=LinearOperator(M.shape,matvec=lambda q:pc*q)
  def mx(x):return np.max(np.abs(x),initial=0)
  def step(c):
   rhs=source.copy();rhs[:nc]+=c*mass
   if self.f:sol=self.f.solve(rhs)
   else:
    sol,info=cg(M,rhs,x0=getattr(self,'prior',None),M=pre,rtol=1.e-12,atol=1.e-15,maxiter=12000)
    if info:raise ValueError('CG residual')
    self.prior=sol
   a=sol[:nc];b=sol[nc:]
   z[gb]=b;z[ordinary]=(A0*a[la]+A1*a[lb])/(A0+A1)
   z[ext]=(Ke*a[extcell]+bi)/(Ke+bi) if dt else np.where(lo|hi,bath,a[extcell])
   trace=z[F];q=W*(a[:,None]-trace);u=trace+q*wallR
   flow=Ks*(bath-a[extcell]);bnd=np.zeros(nf);bnd[ext]=-flow
   sheet=sw*(b[sa]-b[sb]);div=np.bincount(sa,weights=sheet,minlength=na)-np.bincount(sb,weights=sheet,minlength=na)
   fb=scat(nf,F,q)-bnd;fb[gb]-=div
   scale=max(mx(q),1.e-12);law=mx(k*(a[:,None]-u)-q)/scale;halfcheck=mx((u.ravel()[tgt]-trace.ravel()[tgt])/half-q.ravel()[tgt])/scale
   ct=mass*(a-c);delta=flow.sum()
   dx=dict(law=law,jump=halfcheck,local=mx(q.sum(1)+ct)/scale,sheet=mx(fb[gb])/scale,external=mx(fb[ext])/scale,ordinary=mx(fb[ordinary])/scale,balance=abs(ct.sum()-delta)/max(abs(ct).sum(),abs(flow).sum(),1e-12),fraction=0.,corrections=0)
   J=q@N/(2*h*h)
   return dict(trace=z,c=a,q=q,J=J,norm=np.linalg.norm(J,axis=1),sheet_q=sheet,outward=bnd,G=.5*(flow[lo].sum()-flow[hi].sum()),uptake=delta),u,dx
  def export(p,f,u,t):
   record.F=F
   np.savez_compressed(p,**record(f,u,t),ix=ix,x=(ix+.5)*h,fc=coords*h/2,adj=adj,F=F,gb=gb,access=access,sheet=np.stack([gu[sa],gu[sb]],axis=1),beta=gb*j['beta'],tau=sw,rate=Ks,labels=lab,R=R0,slot=slot)
  self.step=step;self.export=export
 def close(self):
  if self.f:self.f.close()
